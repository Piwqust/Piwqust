"""Preview README.md the way GitHub shows it, without pushing.

    python _src/preview.py          # writes .readme-preview/preview-{light,dark}.html
    python _src/preview.py --shots  # also screenshots them, wide and on a phone (needs Playwright)

The HTML comes from GitHub's own Markdown API (through `gh`), wrapped in GitHub's
stylesheet, so spacing and <picture> match the real page. The two files open from disk.
"""
import pathlib
import re
import subprocess
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / ".readme-preview"
CACHE = ROOT / "_src" / "cache" / "preview"
PAGE = {"light": ("#ffffff", "#d1d9e0", "#59636e"), "dark": ("#0d1117", "#3d444d", "#9198a1")}


def css(theme: str) -> str:
    f = CACHE / f"gh-{theme}.css"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        url = f"https://cdnjs.cloudflare.com/ajax/libs/github-markdown-css/5.8.1/github-markdown-{theme}.min.css"
        f.write_bytes(urllib.request.urlopen(url, timeout=60).read())
    return f.read_text(encoding="utf-8")


def render() -> str:
    out = subprocess.run(["gh", "api", "markdown", "-f", "mode=gfm", "-F", f"text=@{ROOT / 'README.md'}"], capture_output=True, check=True)
    return out.stdout.decode("utf-8")


def page(body: str, theme: str) -> str:
    bg, border, muted = PAGE[theme]
    # <picture> follows the system theme; pin it to the theme of this file and keep the question of the width.
    if theme == "dark":
        body = body.replace(" and (prefers-color-scheme: dark)", "").replace('media="(prefers-color-scheme: dark)"', 'media="all"')
    else:
        body = re.sub(r'<source media="[^"]*prefers-color-scheme: dark\)"[^>]*>', "", body)
    body = body.replace('src="assets/', 'src="../assets/').replace('srcset="assets/', 'srcset="../assets/')
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Profile preview ({theme})</title>
<style>{css(theme)}
html,body{{margin:0;background:{bg}}}
.wrap{{max-width:896px;margin:24px auto;padding:0 16px;box-sizing:border-box}}
.box{{border:1px solid {border};border-radius:6px;padding:24px}}
.file{{font:12px/1.5 ui-monospace,SFMono-Regular,Consolas,monospace;color:{muted};margin:0 0 16px}}
@media (max-width:600px){{.wrap{{margin:0;padding:0}}.box{{padding:16px;border:0}}}}
</style></head><body><div class="wrap"><div class="box">
<p class="file">Piwqust / README.md</p>
<article class="markdown-body">{body}</article>
</div></div></body></html>"""


def shots() -> None:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        for theme in PAGE:
            for name, width, scale in (("desktop", 928, 1.5), ("mobile", 390, 2)):
                pg = b.new_context(viewport={"width": width, "height": 1900}, device_scale_factor=scale, color_scheme=theme).new_page()
                pg.goto((OUT / f"preview-{theme}.html").as_uri())
                pg.wait_for_timeout(5500)   # the last stroke is made
                pg.screenshot(path=str(OUT / f"{theme}-{name}.png"), full_page=True)
        b.close()


def main() -> None:
    OUT.mkdir(exist_ok=True)
    body = render()
    for theme in PAGE:
        (OUT / f"preview-{theme}.html").write_text(page(body, theme), encoding="utf-8", newline="\n")
    print("wrote", OUT / "preview-light.html", "and preview-dark.html")
    if "--shots" in sys.argv:
        shots()
        print("screenshots in", OUT)


if __name__ == "__main__":
    main()
