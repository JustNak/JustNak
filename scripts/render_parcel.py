"""Render the Parcel Label profile assets (stdlib only).

Self-hosted SVG, CSS keyframes, light and dark variants. Icons are Simple Icons
(CC0) from scripts/simple-icons/, one set for every glyph.
Run by hand: python3 scripts/render_parcel.py
"""
from __future__ import annotations

import re
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ICONS = Path(__file__).resolve().parent / "simple-icons"

SANS = "system-ui, 'Segoe UI', -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, 'Cascadia Code', SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
HEAVY = "'Arial Black', 'Helvetica Neue', Arial, system-ui, sans-serif"
REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"

W = 860
# Light: black label, highlighter yellow. Dark: the label inverts to yellow.
LIGHT = dict(ink="#101010", card="#ffffff", edge="#101010", shadow="#101010", acc="#ffd60a", on_acc="#101010",
             muted="#474747", hbg="#101010", htxt="#ffffff", hsub="#cfcfc8", hacc="#ffd60a", bars="#f4f4ee",
             scan="#ffd60a", tab="#101010", tabtxt="#ffd60a", stripe="#101010", stripe_bg="#ffd60a",
             segs=["#ffd60a", "#101010", "#3d3d3d", "#6f6f6f"])
DARK = dict(ink="#f2f2ee", card="#17171b", edge="#f2f2ee", shadow="#ffd60a", acc="#ffd60a", on_acc="#101010",
            muted="#b9b9b2", hbg="#ffd60a", htxt="#101010", hsub="#2b2b28", hacc="#101010", bars="#101010",
            scan="#ffffff", tab="#ffd60a", tabtxt="#101010", stripe="#ffd60a", stripe_bg=None,
            segs=["#ffd60a", "#f2f2ee", "#c4c4be", "#8f8f8a"])

# Real facts only: original README, public GitHub profile, public repo list.
TAGLINE = "Local-first tools, built in Rust."
LOCATION = "PHNOM PENH, CAMBODIA"
EMAIL = "socheatrotanak@gmail.com"
TRACKING = "JUSTNAK · RUSTICDL · RUSTICGU · DNSBENCHPRO"  # real repo names
PROJECTS = [
    dict(key="rusticdl", name="RusticDL", repo="JustNak/RusticDL", kind="DOWNLOAD MANAGER", featured=True,
         desc="A local-first HTTP(S) download manager with segmented transfers, resume, and a browser handoff.",
         stack="RUST · GPUI", stack_icon="rust", plat=["windows", "linux"], plat_txt="WINDOWS · LINUX"),
    dict(key="rusticgu", name="RusticGU", repo="JustNak/RusticGU", kind="STEAM LIBRARY TOOL", featured=False,
         desc="Shrinks Steam libraries with transparent WOF compression, so games stay playable.",
         stack="RUST · GPUI", stack_icon="rust", plat=["windows"], plat_txt="WINDOWS"),
    dict(key="dns", name="DNS Bench Pro", repo="JustNak/DNSBenchPro", kind="DNS BENCHMARK", featured=False,
         desc="A DNS-over-HTTPS latency benchmark that runs entirely in your browser.",
         stack="JAVASCRIPT · DNS", stack_icon="javascript", plat=[], plat_txt="IN YOUR BROWSER"),
]
LANGS = [("Rust", "rust", 69.6), ("TypeScript", "typescript", 11.1), ("JavaScript", "javascript", 7.8),
         ("Svelte", "svelte", 4.2), ("Other", None, 7.3)]
MONTH = "NOVEMBER 2026"


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg(w, h, title, body, css="") -> str:
    st = f"  <style>\n{css}\n    {REDUCED}\n  </style>\n" if css else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">\n'
            f"  <title>{esc(title)}</title>\n{st}{body}\n</svg>\n")


def text(x, y, s, size, fill, *, fam=SANS, weight=400, anchor="start", ls=None, tl=None, extra="") -> str:
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    a += f' letter-spacing="{ls}"' if ls is not None else ""
    a += f' textLength="{tl}" lengthAdjust="spacingAndGlyphs"' if tl else ""
    return (f'  <text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}"{a}{extra}>{s}</text>')


def icon(name, x, y, size, fill) -> str:
    m = re.search(r'<path d="([^"]+)"', (ICONS / f"{name}.svg").read_text())
    assert m, name
    return f'  <path transform="translate({x} {y}) scale({size / 24:.4f})" d="{m.group(1)}" fill="{fill}"/>'


def barcode(t, text_value, x0, x1, y0, y1) -> str:
    """Bars derived from the characters of the tracking string (five bars per character)."""
    units = []
    for ch in text_value.replace(" ", ""):
        bits = format(ord(ch) & 0x7F, "07b")
        for i in range(5):
            units.append((1 + int(bits[i]) , 1 + int(bits[(i + 2) % 7])))  # (bar, gap)
    total = sum(b + g for b, g in units)
    k = (x1 - x0) / total
    out, x = [], float(x0)
    for b, g in units:
        out.append(f'<rect x="{x:.1f}" y="{y0}" width="{max(b * k, 0.9):.1f}" height="{y1 - y0}"/>')
        x += (b + g) * k
    return f'  <g fill="{t["bars"]}">\n    ' + "\n    ".join(out) + "\n  </g>"


def tape(t, x, y, w, h, anim=True) -> str:
    """Hazard tape. Stripes live in a nested <svg> so the marching group is clipped to the tape."""
    period = 22
    polys = []
    for k in range(-2, int(w // period) + 3):
        a = k * period
        polys.append(f"M{a},{h} h11 l{h},-{h} h-11 z")
    bg = f'<rect width="{w}" height="{h}" fill="{t["stripe_bg"]}"/>' if t["stripe_bg"] else ""
    cls = ' class="tape"' if anim else ""
    return (f'  <svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{bg}'
            f'<g{cls}><path d="{" ".join(polys)}" fill="{t["stripe"]}"/></g></svg>')


TAPE_CSS = "\n".join(["    .tape{animation:march 2.2s linear infinite}",
                      "    @keyframes march{from{transform:translateX(0)}to{transform:translateX(22px)}}"])


def header(t) -> str:
    H = 300
    css = "\n".join([
        "    .scan{animation:sweep 3.2s ease-in-out infinite alternate}",
        "    @keyframes sweep{from{transform:translateX(0)}to{transform:translateX(752px)}}",
        "    .slam{transform-box:fill-box;transform-origin:50% 50%;animation:slam 1.1s cubic-bezier(.2,.9,.3,1) .5s both}",
        "    @keyframes slam{0%{opacity:0;transform:scale(2.8) rotate(-12deg)}14%{opacity:1}"
        "34%{transform:scale(.9) rotate(2deg)}50%{transform:scale(1.04) rotate(-1deg)}70%,100%{opacity:1;transform:scale(1) rotate(0)}}",
        "    .shock{transform-box:fill-box;transform-origin:50% 50%;opacity:0;animation:shock .9s ease-out .83s both}",
        "    @keyframes shock{0%{opacity:.75;transform:scale(1)}100%{opacity:0;transform:scale(1.55)}}",
    ])
    body = "\n".join([
        f'  <rect width="{W}" height="{H}" fill="{t["hbg"]}"/>',
        text(36, 40, f"FROM  {LOCATION}", 12, t["hsub"], fam=MONO, weight=700, ls=2.4),
        f'  <g transform="rotate(-5 748 34)">',
        f'    <rect class="shock" x="654" y="14" width="190" height="38" fill="none" stroke="{t["hacc"]}" stroke-width="2"/>',
        f'    <g class="slam"><rect x="654" y="14" width="190" height="38" fill="none" stroke="{t["hacc"]}" stroke-width="3"/>',
        "  " + text(749, 40, "LOCAL-FIRST", 15, t["hacc"], fam=HEAVY, weight=900, ls=3, anchor="middle").strip(),
        "    </g>", "  </g>",
        f'  <text x="36" y="132" font-family="{HEAVY}" font-size="92" font-weight="900" letter-spacing="-2" '
        f'textLength="788" lengthAdjust="spacingAndGlyphs" fill="{t["htxt"]}">SOCHEAT <tspan fill="{t["hacc"]}">ROTANAK</tspan></text>',
        text(38, 170, TAGLINE, 21, t["htxt"], weight=700),
        barcode(t, TRACKING, 36, 824, 190, 248),
        f'  <g class="scan"><rect x="36" y="184" width="36" height="70" fill="{t["scan"]}" fill-opacity=".38"/>'
        f'<rect x="36" y="184" width="4" height="70" fill="{t["scan"]}"/></g>',
        text(36, 276, f"TRK  {TRACKING}", 12, t["htxt"], fam=MONO, weight=700, ls=2.2, tl=788),
    ])
    return svg(W, H, "Socheat Rotanak: local-first tools, built in Rust. A LOCAL-FIRST stamp slams onto a shipping "
               "label and a scanner sweeps the barcode.", body, css)


def section(t, label) -> str:
    tl = round(len(label) * 14.2, 1)
    tw = round(tl + 44)
    body = "\n".join([tape(t, tw, 16, W - tw, 14),
                      f'  <rect x="0" y="2" width="{tw}" height="42" fill="{t["tab"]}"/>',
                      text(22, 31, esc(label.upper()), 22, t["tabtxt"], fam=HEAVY, weight=900, ls=1.5, tl=tl)])
    return svg(W, 46, label, body, TAPE_CSS)


def card(t, p, rot, delay) -> str:
    cw, ch = 700, 246
    x, y, w, h = 28, 26, 628, 190
    ds = textwrap.wrap(p["desc"], 58)
    tags = ([("FEATURED", t["acc"])] if p["featured"] else []) + [(p["kind"], t["acc"])]
    tag_svg, tx = [], x + 24
    for label, col in tags:
        tgw = round(len(label) * 9.6 + 26)
        tag_svg.append(f'  <rect x="{tx}" y="{y-15}" width="{tgw}" height="30" fill="{col}" stroke="{t["edge"]}" stroke-width="3"/>')
        tag_svg.append(text(tx + tgw / 2, y + 6, label, 12.5, t["on_acc"], fam=HEAVY, weight=900, ls=1.8, anchor="middle"))
        tx += tgw + 10
    by = y + h - 22
    foot, ix = [], x + 25
    foot.append(icon(p["stack_icon"], ix, by - 14, 17, t["ink"])); ix += 24
    foot.append(text(ix, by, p["stack"], 12, t["ink"], fam=MONO, weight=700, ls=1.5)); ix += len(p["stack"]) * 8.6 + 18
    for pl in p["plat"]:
        foot.append(icon(pl, ix, by - 14, 17, t["ink"])); ix += 24
    foot.append(text(ix, by, p["plat_txt"], 12, t["ink"], fam=MONO, weight=700, ls=1.5))
    foot.append(text(x + w - 24, by, "REF  " + p["repo"].upper(), 11, t["muted"], fam=MONO, weight=700, ls=1.4, anchor="end"))
    css = "\n".join([
        f"    .lift{{animation:lift 4.4s ease-in-out {delay}s infinite}}",
        "    @keyframes lift{0%,62%,100%{transform:translate(0,0)}74%{transform:translate(-4px,-4px)}86%{transform:translate(0,0)}}",
        f"    .nudge{{animation:nudge 4.4s ease-in-out {delay}s infinite}}",
        "    @keyframes nudge{0%,62%,100%{transform:translate(0,0)}74%{transform:translate(4px,-4px)}86%{transform:translate(0,0)}}",
    ])
    body = "\n".join([
        f'  <g transform="rotate({rot} {cw/2} {ch/2})">',
        f'  <rect x="{x+9}" y="{y+9}" width="{w}" height="{h}" fill="{t["shadow"]}"/>',
        '  <g class="lift">',
        f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{t["card"]}" stroke="{t["edge"]}" stroke-width="3"/>',
        *tag_svg,
        '  <g class="nudge">',
        f'  <rect x="{x+w-64}" y="{y+22}" width="40" height="40" fill="{t["acc"]}" stroke="{t["edge"]}" stroke-width="3"/>',
        text(x + w - 44, y + 52, "↗", 26, t["on_acc"], fam=HEAVY, weight=900, anchor="middle"),
        '  </g>',
        text(x + 24, y + 78, esc(p["name"]), 46, t["ink"], fam=HEAVY, weight=900, ls=-1.5),
        *[text(x + 25, y + 110 + i * 22, esc(s), 17, t["muted"], weight=500) for i, s in enumerate(ds)],
        f'  <line x1="{x+24}" y1="{by-24}" x2="{x+w-24}" y2="{by-24}" stroke="{t["edge"]}" stroke-width="2" stroke-dasharray="4 5"/>',
        *foot,
        "  </g>", "  </g>",
    ])
    return svg(cw, ch, f'{p["name"]}: {p["desc"]}', body, css)


def langs(t) -> str:
    h = 160
    bx, bw, by, bh, gap = 36, 788, 40, 58, 6
    inner = bw - gap * 4
    total = sum(p for *_, p in LANGS)
    defs = (f'  <defs><pattern id="ot" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<rect width="4" height="10" fill="{t["ink"]}"/></pattern></defs>')
    segs, leg, cur = [], [], bx
    for i, (n, key, pct) in enumerate(LANGS):
        w = max(26, inner * pct / total)
        fill = "url(#ot)" if key is None else t["segs"][i]
        segs.append(f'  <rect x="{cur:.1f}" y="{by}" width="{w:.1f}" height="{bh}" fill="{fill}" stroke="{t["edge"]}" stroke-width="3"/>')
        if i == 0:
            segs.append(text(cur + 16, by + 40, f"{pct:.1f}%", 32, t["on_acc"], fam=HEAVY, weight=900, ls=-1))
        cur += w + gap
        lx = [36, 160, 340, 520, 676][i]
        if key: leg.append(icon(key, lx, 116, 18, t["ink"]))
        else: leg.append(f'  <rect x="{lx}" y="117" width="16" height="16" fill="{fill}" stroke="{t["edge"]}" stroke-width="2"/>')
        leg.append(text(lx + 26, 131, f'{n}<tspan dx="7" font-family="{MONO}" font-size="12" font-weight="700" fill="{t["muted"]}">{pct:.1f}%</tspan>',
                        15, t["ink"], weight=800))
    body = "\n".join([defs,
                      text(W - 36, 26, f"PUBLIC REPOS  /  BY BYTES  /  AS OF {MONTH}", 11, t["muted"], fam=MONO, weight=700, ls=1.4, anchor="end"),
                      *segs, *leg])
    return svg(W, h, "Language mix across public repositories, as of November 2026: "
               + ", ".join(f"{n} {p}%" for n, _, p in LANGS), body)


def pill(t, w=300) -> str:
    h = 70
    tgw = 98
    body = "\n".join([
        f'  <rect x="6" y="20" width="{w-8}" height="44" fill="{t["shadow"]}"/>',
        f'  <rect x="1.5" y="15" width="{w-9}" height="44" fill="{t["card"]}" stroke="{t["edge"]}" stroke-width="3"/>',
        f'  <rect x="1.5" y="15" width="46" height="44" fill="{t["acc"]}" stroke="{t["edge"]}" stroke-width="3"/>',
        icon("gmail", 13, 26, 22, t["on_acc"]),
        text(60, 44, esc(EMAIL), 15, t["ink"], fam=MONO, weight=700),
        f'  <rect x="{w-tgw-18}" y="1.5" width="{tgw}" height="24" fill="{t["acc"]}" stroke="{t["edge"]}" stroke-width="3"/>',
        text(w - 18 - tgw / 2, 18, "REPLY TO", 11.5, t["on_acc"], fam=HEAVY, weight=900, ls=2, anchor="middle"),
    ])
    return svg(w, h, "Email " + EMAIL, body)


def footer(t) -> str:
    cw, ch = 700, 130
    x, y, w, h = 24, 20, 652, 84
    css = "\n".join(["    .sway{transform-box:fill-box;transform-origin:50% 50%;animation:sway 2.6s ease-in-out infinite alternate}",
                     "    @keyframes sway{from{transform:rotate(-1.8deg)}to{transform:rotate(1.2deg)}}"])
    body = "\n".join([
        '  <g class="sway">',
        f'  <rect x="{x+8}" y="{y+8}" width="{w}" height="{h}" fill="{t["shadow"]}"/>',
        f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{t["card"]}" stroke="{t["edge"]}" stroke-width="3"/>',
        f'  <rect x="{x}" y="{y}" width="132" height="{h}" fill="{t["acc"]}" stroke="{t["edge"]}" stroke-width="3"/>',
        text(x + 66, y + 48, "↑ ↑", 38, t["on_acc"], fam=HEAVY, weight=900, anchor="middle"),
        text(x + 66, y + 68, "THIS SIDE UP", 11, t["on_acc"], fam=HEAVY, weight=900, ls=1.6, anchor="middle"),
        text(x + 156, y + 46, "HANDLE WITH CARE", 36, t["ink"], fam=HEAVY, weight=900, ls=-0.5, tl=470),
        text(x + 157, y + 70, "CONTENTS: LOCAL-FIRST TOOLS", 12, t["muted"], fam=MONO, weight=700, ls=2.2),
        "  </g>",
    ])
    return svg(cw, ch, "Handle with care. This side up. Contents: local-first tools.", body, css)


def write(name: str, content: str) -> None:
    (ASSETS / name).write_text(content)
    print("wrote", name, len(content))


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    rots, delays = [-0.8, 0.7, -0.5], [0, 1.1, 2.2]
    for tag, t in (("light", LIGHT), ("dark", DARK)):
        write(f"header-parcel-{tag}.svg", header(t))
        for key, label in (("work", "Selected work"), ("lang", "Languages"), ("hi", "Say hi")):
            write(f"sec-{key}-{tag}.svg", section(t, label))
        for p, r, d in zip(PROJECTS, rots, delays):
            write(f"card-{p['key']}-{tag}.svg", card(t, p, r, d))
        write(f"langs-{tag}.svg", langs(t))
        write(f"pill-email-{tag}.svg", pill(t))
        write(f"footer-{tag}.svg", footer(t))


if __name__ == "__main__":
    main()
