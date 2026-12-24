"""Build the profile page: a list of things that annoyed me, each crossed out by hand.

Everything on the page comes from `_src/projects.json`. To add, remove or reorder a
project, or to change a sentence, edit that file and run from the repo root:

    python _src/build.py

Needs fontTools, brotli and uharfbuzz. Inter is downloaded into `_src/cache/`
(ignored by git) from Google Fonts.

How it works:
- Every line is a picture of its own inside a link, so every line can be clicked.
- A README cannot run scripts or CSS, but an SVG shown through <img> plays its own CSS
  animations. They play once and end in the finished picture; a reader who asked for no
  motion sees that picture at once.
- Each picture is drawn four times: light and dark, wide and for a phone.
- A stroke is a shape with a pressure of its own, uncovered by a mask that follows the pen.
"""
import base64
import functools
import io
import json
import math
import pathlib
import random
import re
import shutil
import urllib.request

import uharfbuzz as hb
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

from icons import ICONS

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC, OUT = ROOT / "_src", ROOT / "assets"
DATA = json.loads((SRC / "projects.json").read_text(encoding="utf-8"))
BIG = [p for p in DATA["projects"] if not p.get("small")]
SMALL = [p for p in DATA["projects"] if p.get("small")]

INTER = "https://raw.githubusercontent.com/google/fonts/main/ofl/inter/Inter%5Bopsz%2Cwght%5D.ttf"
FONTS = {"title": (32, 700), "head": (32, 600), "name": (14, 600), "text": (14, 500)}      # role: optical size, weight
TRACK = {"title": -.035, "head": -.02, "name": -.01, "text": 0}
THEMES = {
    "light": dict(fg="#1f2328", mute="#59636e", hair="#d1d9e0", ring=""),
    "dark": dict(fg="#f0f6fc", mute="#9198a1", hair="#2a313a", ring='stroke="#fff" stroke-opacity=".14"'),
}
PHONE = "(max-width: 600px)"


# -------------------------------------------------------------------- letters

@functools.lru_cache(None)
def font_bytes(role):
    path = SRC / "cache" / "Inter.ttf"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(urllib.request.Request(INTER, headers={"User-Agent": "profile-build"}), timeout=60) as r:
            path.write_bytes(r.read())
    opsz, wght = FONTS[role]
    buf = io.BytesIO()
    instancer.instantiateVariableFont(TTFont(path), {"opsz": opsz, "wght": wght}).save(buf)
    return buf.getvalue()


@functools.lru_cache(None)
def shaper(role):
    face = hb.Face(font_bytes(role))
    return hb.Font(face), face.upem


def width(text, role, size):
    font, upem = shaper(role)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    return sum(p.x_advance for p in buf.glyph_positions) / upem * size + TRACK[role] * size * len(text)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Picture:
    def __init__(self, w, h, title):
        self.w, self.h, self.title, self.body, self.css, self.used = w, h, title, [], [], {}

    def add(self, *parts):
        self.body += parts

    def text(self, x, y, s, role, size, fill, css=""):
        self.used.setdefault(role, set()).update(s)
        more = (f' letter-spacing="{TRACK[role] * size:.2f}"' if TRACK[role] else "") + (f' style="{css}"' if css else "")
        self.add(f'<text x="{x:g}" y="{y:g}" class="{role}" font-size="{size}" fill="{fill}"{more}>{esc(s)}</text>')

    def fonts(self):
        """Only the letters this picture needs, inside the picture."""
        for role, chars in self.used.items():
            font = TTFont(io.BytesIO(font_bytes(role)))
            opts = subset.Options()
            opts.layout_features = ["kern", "liga", "calt", "ccmp", "locl", "mark"]
            opts.name_IDs, opts.notdef_outline, opts.desubroutinize = [1, 2], True, True
            sub = subset.Subsetter(opts)
            sub.populate(text="".join(sorted(chars)) + " ")
            sub.subset(font)
            font.flavor = "woff2"
            buf = io.BytesIO()
            font.save(buf)
            yield (f"@font-face{{font-family:af-{role};font-weight:{FONTS[role][1]};src:url(data:font/woff2;base64,{base64.b64encode(buf.getvalue()).decode()}) format('woff2')}}"
                   f".{role}{{font-family:af-{role},Inter,'Segoe UI',Helvetica,Arial,sans-serif;font-weight:{FONTS[role][1]}}}")

    def save(self, name):
        calm = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        (OUT / name).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img"><title>{esc(self.title)}</title>'
            f'<style>{"".join(self.fonts())}{"".join(self.css)}{calm}</style>{"".join(self.body)}</svg>\n', encoding="utf-8", newline="\n")


# -------------------------------------------------------------------- the pen

def smooth(knots, step=3.0):
    """A soft curve through the points, as a dense line."""
    out = [knots[0]]
    for i in range(len(knots) - 1):
        p0, p1, p2, p3 = knots[max(0, i - 1)], knots[i], knots[i + 1], knots[min(len(knots) - 1, i + 2)]
        n = max(2, round(math.dist(p1, p2) / step))
        for k in range(1, n + 1):
            t = k / n
            out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
    return out


def straight(knots, step=3.0):
    out = [knots[0]]
    for a, b in zip(knots, knots[1:]):
        n = max(2, round(math.dist(a, b) / step))
        out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n + 1)]
    return out


def gesture(kind, w, y, s, rnd):
    """The way of the pen over a line of text `w` wide whose middle is at `y`; `s` is the size of the letters."""
    a, b = .08 * s, w + .22 * s

    def j(v):
        return rnd.uniform(-v, v) * s

    if kind == "bolt":        # one flash, with the kink of a lightning
        m = a + (b - a) * (.55 + rnd.uniform(-.05, .05))
        return straight([(a, y + .02 * s), (m, y - .2 * s), (m - .8 * s, y + .24 * s), (b, y)])
    if kind == "slash":
        return smooth([(a, y + .13 * s), (w * .3, y + .01 * s + j(.03)), (w * .68, y - .02 * s + j(.03)), (b, y - .15 * s)])
    if kind == "back":        # there and back without lifting the pen
        x, m, r = b - .2 * s, y - .03 * s, .2 * s
        turn = [(x + r * 1.15 * math.sin(v), m - r * math.cos(v)) for v in (math.pi * k / 12 for k in range(1, 12))]
        return [*smooth([(a, y - .1 * s), (w * .45, y - .2 * s), (x, m - r)]), *turn, *smooth([(x, m + r), (w * .5, y + .2 * s), (w * .05, y + .26 * s)])]
    if kind == "arc":
        return smooth([(a, y + .24 * s), (w * .25, y - .1 * s), (w * .55, y - .2 * s), (w * .82, y - .07 * s), (b, y + .2 * s)])
    if kind == "wave":
        n = max(4, round(w / (1.35 * s)))
        return smooth([(a + (b - a) * i / n, y + (.15 if i % 2 else -.15) * s + j(.05)) for i in range(n + 1)])
    if kind == "coil":        # the scribble of somebody who is really tired of it: up and down, leaning, no two alike
        knots, x, up = [(a, y + .1 * s)], a + .3 * s, True
        while x < b - .1 * s:
            tall = rnd.uniform(.26, .44) * s
            knots.append((x + (.2 * s if up else -.16 * s), y + (-tall if up else tall * .9) + j(.03)))
            x += rnd.uniform(.34, .56) * s
            up = not up
        return smooth([*knots, (b + .1 * s, y - .02 * s)], 2)
    raise KeyError(kind)


def ink(path, thick, rnd):
    """The line as a marker leaves it: a firm start, a lighter end, never of one thickness."""
    n = len(path)
    wob = [rnd.uniform(-1, 1) for _ in range(n // 7 + 3)]
    left, right = [], []
    for i, (x, y) in enumerate(path):
        (x0, y0), (x1, y1) = path[max(0, i - 1)], path[min(n - 1, i + 1)]
        d = math.hypot(x1 - x0, y1 - y0) or 1
        t, q, f = i / (n - 1), i // 7, i % 7 / 7
        press = (.74 + .26 * min(1, t / .06)) * (1 - .5 * max(0, (t - .72) / .28) ** 1.6) * (1 + .13 * (wob[q] + (wob[q + 1] - wob[q]) * f))
        nx, ny = -(y1 - y0) / d * thick / 2 * press, (x1 - x0) / d * thick / 2 * press
        left.append((x + nx, y + ny))
        right.append((x - nx, y - ny))
    r0, r1 = (math.dist(left[k], right[k]) / 2 for k in (0, -1))

    def say(pts):
        return "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)

    return f"M{say(left)}A{r1:.1f} {r1:.1f} 0 0 0 {right[-1][0]:.1f} {right[-1][1]:.1f}L{say(right[::-1])}A{r0:.1f} {r0:.1f} 0 0 0 {left[0][0]:.1f} {left[0][1]:.1f}Z"


def cross_out(pic, p, y, size, theme, start):
    """The complaint and the stroke through it. Returns the moment the pen is lifted."""
    c, line, rnd = THEMES[theme], p["annoyance"], random.Random(p["repo"])
    thick, long = size * {"coil": .085, "back": .088}.get(p["stroke"], .115), {"coil": .75, "back": .5}.get(p["stroke"], .32)
    path = gesture(p["stroke"], width(line, "head", size), y - size * .33, size, rnd)
    way = "M" + "L".join(f"{px:.1f} {py:.1f}" for px, py in path[::2] + path[-1:])
    pic.css.append(f"@keyframes w{{from{{stroke-dashoffset:1}}}}@keyframes q{{from{{fill:{c['fg']}}}}}@keyframes a{{from{{opacity:0;transform:translateX(-6px)}}}}")
    pic.text(0, y, line, "head", size, c["mute"], f"animation:q .3s {start + long * .5:.2f}s both")
    pic.add(f'<mask id="m" maskUnits="userSpaceOnUse" x="-20" y="-20" width="{pic.w + 40}" height="{pic.h + 40}"><path d="{way}" pathLength="1" fill="none" stroke="#fff" '
            f'stroke-width="{thick * 1.9:.1f}" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1 2" style="animation:w {long:.2f}s cubic-bezier(.45,.1,.35,1) {start:.2f}s both"/></mask>'
            f'<path d="{ink(path, thick, rnd)}" fill="{p["pen"][theme == "dark"]}" mask="url(#m)"/>')
    return start + long


# -------------------------------------------------------------------- the pictures

def hairline(pic, c, x0=0, x1=None):
    pic.add(f'<path d="M{x0} .5H{pic.w if x1 is None else x1}" stroke="{c["hair"]}"/>')


def chevron(c, x, y):
    return f'<path d="M{x} {y - 6}l6 6l-6 6" fill="none" stroke="{c["mute"]}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'


def icon(svg, x, y, size, ring=""):
    edge = f'<rect x=".7" y=".7" width="98.6" height="98.6" rx="21.8" fill="none" stroke-width="1.6" {ring}/>' if ring else ""
    return f'<g transform="translate({x} {y}) scale({size / 100:g})">{svg}{edge}</g>'


def said(p):
    end = "" if p["annoyance"][-1] in "?”" else "."
    return f"{p['annoyance']}{end} Crossed out."


def head(theme, phone):
    c = THEMES[theme]
    pic = Picture(358, 206, "Things that annoyed me") if phone else Picture(846, 192, "Things that annoyed me")
    pic.text(0, 24, "Angleford", "name", 16, c["fg"])
    pic.text(round(width("Angleford", "name", 16)) + 9, 24, "designer who codes", "text", 16, c["mute"])
    for i, line in enumerate(["Things that", "annoyed me"] if phone else ["Things that annoyed me"]):
        pic.text(-1 if i else -3, (88 if phone else 108) + i * 58, line, "title", 58 if phone else 70, c["fg"])
    pic.text(0, 180 if phone else 150, "So I made something for each.", "text", 16 if phone else 18, c["mute"])
    return pic


def row(p, i, theme, phone):
    c = THEMES[theme]
    ring = c["ring"] if p["repo"] in ("tempro", "moonbow") else ""      # dark icons would melt into a dark page
    pic = Picture(*((358, 124) if phone else (846, 92)), f"{said(p)} {p['name']}")
    size, y, ic, ix, iy = (22, 40, 38, 0, 64) if phone else (31, 57, 44, 548, 24)
    hairline(pic, c)
    end = cross_out(pic, p, y, size, theme, .5 + i * .5)
    pic.add(f'<g style="animation:a .35s cubic-bezier(.2,.8,.2,1) {end + .04:.2f}s both">', icon(ICONS[p["repo"]], ix, iy, ic, ring))
    x = ix + ic + (12 if phone else 14)
    pic.text(x, iy + (17 if phone else 19), p["name"], "name", 16 if phone else 18, c["fg"])
    pic.text(x, iy + (35 if phone else 40), p["tag"], "text", 13 if phone else 13.5, c["mute"])
    pic.add("</g>", chevron(c, pic.w - 14, iy + ic / 2))
    return pic


def rule(theme, phone):
    """The line under the big tools and a little air before the small ones."""
    pic = Picture(358 if phone else 846, 18, "")
    hairline(pic, THEMES[theme])
    return pic


def small(p, i, theme, phone):
    """One line for a small tool: the name, then the complaint with a thin stroke behind its letters, so both can be read."""
    c, size, x, start = THEMES[theme], 14.5, 126, .3 + i * .12
    pic = Picture(358 if phone else 423, 32, f"{said(p)} {p['name']}")
    rnd = random.Random(p["repo"])
    w = width(p["annoyance"], "text", size)
    tilt, bend = rnd.uniform(.4, 1.3), rnd.uniform(-1.2, 1.2)
    path = smooth([(x - 3, 16.6 + tilt), (x + w * .5, 16.6 + bend), (x + w + 5, 16.6 - tilt)])
    pic.css.append("@keyframes w{from{stroke-dashoffset:1}}")
    pic.text(0, 21, p["name"], "name", size, c["fg"])
    pic.add(f'<path d="M{"L".join(f"{px:.1f} {py:.1f}" for px, py in path)}" pathLength="1" fill="none" stroke="{p["pen"][theme == "dark"]}" stroke-width="1.7" stroke-linecap="round" '
            f'stroke-dasharray="1 2" style="animation:w .3s cubic-bezier(.45,.1,.35,1) {start:.2f}s both"/>')
    pic.text(x, 21, p["annoyance"], "text", size, c["mute"])
    return pic


# -------------------------------------------------------------------- README

def picture(name, alt, link="", part="100%"):
    """`part` is the share of the row on a wide screen; on a phone every picture has a row of its own."""
    dark = "(prefers-color-scheme: dark)"
    img = (f'<picture><source media="{PHONE} and {dark}" srcset="assets/{name}-s-dark.svg" width="100%"><source media="{PHONE}" srcset="assets/{name}-s-light.svg" width="100%">'
           f'<source media="{dark}" srcset="assets/{name}-dark.svg"><img src="assets/{name}-light.svg" width="{part}" align="top" alt="{esc(alt)}"></picture>')
    return f'<a href="{link}">{img}</a>' if link else img


def readme():
    """The pictures stand without a space between them: a space would become a gap."""
    rows = [(p, "50%" if p.get("small") else "100%") for p in BIG + SMALL]
    lines = [picture(p["repo"].lower(), f"{said(p)} {p['name']}: {p['line']}", p.get("link") or f"https://github.com/{DATA['owner']}/{p['repo']}", part) for p, part in rows]
    page = [picture("head", "Angleford, designer who codes. Things that annoyed me. So I made something for each.", DATA["site"]), *lines[:len(BIG)], picture("rule", ""), *lines[len(BIG):]]
    path = ROOT / "README.md"
    shipped = re.search(r"<!-- shipped:start -->.*?<!-- shipped:end -->", path.read_text(encoding="utf-8"), re.S)[0]
    path.write_text(f"{''.join(page)}\n\n[{DATA['site'].split('//')[1]}]({DATA['site']})\n\n{shipped}\n", encoding="utf-8", newline="\n")


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    for theme in THEMES:
        for phone in (False, True):
            end = f"{'-s' if phone else ''}-{theme}.svg"
            for name, draw in (("head", head), ("rule", rule)):
                draw(theme, phone).save(name + end)
            for draw, group in ((row, BIG), (small, SMALL)):
                for i, p in enumerate(group):
                    draw(p, i, theme, phone).save(p["repo"].lower() + end)
    readme()
    files = list(OUT.glob("*.svg"))
    print(len(files), "pictures,", sum(f.stat().st_size for f in files) // 1024, "KB")


if __name__ == "__main__":
    main()
