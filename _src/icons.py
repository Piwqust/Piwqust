"""The icons of the six big tools, redrawn as vectors in a field of 100 x 100."""

TELEGRAM = (
    '<rect width="100" height="100" rx="22.5" fill="#2AABEE"/><path d="M22 49L78 26L69 77L51 64L42 73L40 57Z" fill="#fff"/>'
    '<path d="M40 57L70 34L48 61L42 73Z" fill="#2AABEE" opacity=".55"/>')

ICONS = {
    "BoltTorrent": (
        '<rect x="0" y="0" width="100" height="100" rx="22.5" fill="#E4F21A"/><path fill="#0A0A0B" d="M30.016 18.834A1.756 1.756 0 0 1 31.2'
        '57 18.32L68.743 18.32A1.756 1.756 0 0 1 69.984 18.834L74.566 23.416A1.756 1.756 0 0 1 75.08 24.657L75.08 29.936A1.254 1.254 0 0 1 '
        '73.826 31.19L26.174 31.19A1.254 1.254 0 0 1 24.92 29.936L24.92 24.657A1.756 1.756 0 0 1 25.434 23.416ZM40.19 36.94A1.122 1.122 0 0'
        ' 1 41.265 36.14L63.012 36.14A1.122 1.122 0 0 1 64.087 37.584L59.731 52.103A0.673 0.673 0 0 0 60.376 52.97L66.392 52.97A1.122 1.122'
        ' 0 0 1 67.133 54.935L39.313 79.358A1.01 1.01 0 0 1 37.679 78.309L42.447 62.417A0.673 0.673 0 0 0 41.802 61.55L34.315 61.55A1.122 1'
        '.122 0 0 1 33.24 60.106Z"/>'
    ),
    "V2pn": (
        '<rect x="0" y="0" width="100" height="100" rx="22.5" fill="#FF3D1F"/><path transform="translate(24.5 23) scale(.49)" fill="#fff" d'
        '="M0 0H32V40L72 0H104V32H85.255L64 53.255V112H32V72L0 40Z"/>'
    ),
    "claude-switcher": (
        '<rect x="0" y="0" width="100" height="100" rx="22.5" fill="#F0E9E2"/><clipPath id="i-claa"><circle cx="39" cy="38" r="24"/></clipP'
        'ath><circle cx="39" cy="38" r="24" fill="#66718A"/><g clip-path="url(#i-claa)" fill="#E4E7EE"><circle cx="39" cy="32.48" r="7.92"/'
        '><ellipse cx="39" cy="57.68" rx="15.84" ry="12.96"/></g><circle cx="59" cy="59" r="31.5" fill="#F0E9E2"/><clipPath id="i-clab"><ci'
        'rcle cx="59" cy="59" r="28"/></clipPath><circle cx="59" cy="59" r="28" fill="#D37251"/><g clip-path="url(#i-clab)" fill="#fff"><ci'
        'rcle cx="59" cy="52.56" r="9.24"/><ellipse cx="59" cy="81.96" rx="18.48" ry="15.12"/></g>'
    ),
    "tempro": (
        '<rect x="0" y="0" width="100" height="100" rx="22.5" fill="#14151C"/><rect x="12" y="12" width="21" height="21" rx="6" fill="#fff"'
        ' opacity="0.24"/><rect x="39.5" y="12" width="21" height="21" rx="6" fill="#fff" opacity="0.55"/><rect x="67" y="12" width="21" he'
        'ight="21" rx="6" fill="#fff" opacity="1"/><rect x="12" y="39.5" width="21" height="21" rx="6" fill="#fff" opacity="0.55"/><rect x='
        '"39.5" y="39.5" width="21" height="21" rx="6" fill="#fff" opacity="1"/><rect x="67" y="39.5" width="21" height="21" rx="6" fill="#'
        'fff" opacity="0.32"/><rect x="12" y="67" width="21" height="21" rx="6" fill="#fff" opacity="1"/><rect x="39.5" y="67" width="21" h'
        'eight="21" rx="6" fill="#fff" opacity="0.47"/><rect x="67" y="67" width="21" height="21" rx="6" fill="#FF5A1F"/>'
    ),
    "moonbow": (
        '<rect x="0" y="0" width="100" height="100" rx="22.5" fill="#12141C"/><circle cx="23" cy="21" r="0.9" fill="#fff" opacity=".8"/><ci'
        'rcle cx="74" cy="16" r="0.7" fill="#fff" opacity=".8"/><circle cx="83" cy="35" r="0.9" fill="#fff" opacity=".8"/><circle cx="59" c'
        'y="26" r="0.6" fill="#fff" opacity=".8"/><path d="M15 71A35 35 0 0 1 85 71" fill="none" stroke="#F6D3C6" stroke-width="6.6"/><path'
        ' d="M26 71A24 24 0 0 1 74 71" fill="none" stroke="#EFEFE4" stroke-width="6.6"/><path d="M37 71A13 13 0 0 1 63 71" fill="none" stro'
        'ke="#C9D8F4" stroke-width="6.6"/>'
    ),
    "font-grabber": (
        '<rect x="0" y="0" width="100" height="100" rx="22.5" fill="#F4F4F2"/><g transform="translate(15 14.5) scale(.147)"><path d="M48 32'
        'H268C285.7 32 300 46.3 300 64V70C288 64 277 62 260 62H252C216 62 196 84 196 120V192C196 228 216 248 252 248H300V284H252C216 284 19'
        '6 306 196 342V376C196 420 218 440 262 446V452H48V446C88 442 104 420 104 376V112C104 68 88 44 48 38Z" fill="#202020"/><path d="M268'
        ' 32C285.7 32 300 46.3 300 64V118C300 140.1 317.9 158 340 158H404C402 144 394 134 384 124L302 42C293 35 281 32 268 32Z" fill="#548f'
        'e7"/><path d="M338 180C338 176 342 174 345 177L430 240C434 243 433 248 428 249L398 256L418 295C420 299 418 303 414 305L402 311C398'
        ' 313 394 311 392 307L374 270L348 292C344 295 340 293 340 288Z" fill="#202020"/></g>'
    ),
}
