"""Render the animated header, icon language card and contact pills.

Pure standard library plus the shared palette in render_profile.py. Icons are
Simple Icons (CC0), vendored in scripts/simple-icons/, one set for every glyph.
Run by hand: python3 scripts/render_refresh.py
"""
from __future__ import annotations

import re
from html import escape
from pathlib import Path

from render_profile import ASSETS, FONT, FULL, MONO, card, svg, text
from render_profile import DARK as DARK_BASE
from render_profile import LIGHT as LIGHT_BASE

ICONS = Path(__file__).resolve().parent / "simple-icons"

DARK = {**DARK_BASE, "track": "#2d2721", "ramp": ["#e07a5f", "#d98e72", "#c9a08b", "#b8a18f", "#99897a", "#776b60"]}
LIGHT = {**LIGHT_BASE, "track": "#e2d9cc", "ramp": ["#b4441f", "#cc6a44", "#dc8e6d", "#e4b29a", "#cdb8a4", "#a99a88"]}

LOOP = 12.0  # seconds, one full transfer cycle

REDUCED = "@media (prefers-reduced-motion: reduce){.f,.g,.l{animation:none!important}}"


def icon_path(name: str) -> str:
    m = re.search(r'<path d="([^"]+)"', (ICONS / f"{name}.svg").read_text())
    assert m, name
    return m.group(1)


def icon(name: str, x: float, y: float, size: float, fill: str) -> str:
    s = size / 24
    return f'  <path transform="translate({x} {y}) scale({s:.4f})" d="{icon_path(name)}" fill="{fill}"/>'


# ---------------------------------------------------------------- header
# Eight segments of one transfer, filling at their own pace. Segment 5 stalls
# mid-way and then resumes, which is the whole joke: RusticDL resumes.
SEGS = [150, 90, 130, 70, 120, 100, 110, 48]
GAP = 6
# (start %, end %) of the loop for each segment; index 4 stalls.
TIMING = [(3, 30), (5, 22), (8, 40), (4, 26), (10, 62), (12, 48), (6, 36), (14, 34)]
STALL = {4: (30, 44, 0.42)}  # (stall starts %, resumes %, fill level while stalled)


def header(theme: dict) -> str:
    css = ["  <style>",
           "    .f{transform-box:fill-box;transform-origin:0 50%}",
           f"    .g{{animation:fade {LOOP}s linear infinite}}",
           "    @keyframes fade{0%{opacity:0}3%{opacity:1}92%{opacity:1}96%{opacity:0}100%{opacity:0}}"]
    parts, x = [], 0
    for i, w in enumerate(SEGS):
        s, e = TIMING[i]
        kf = [f"0%{{transform:scaleX(0)}}", f"{s}%{{transform:scaleX(0)}}"]
        if i in STALL:
            a, b, lvl = STALL[i]
            kf += [f"{a}%{{transform:scaleX({lvl})}}", f"{b}%{{transform:scaleX({lvl})}}"]
        kf += [f"{e}%{{transform:scaleX(1)}}", "96%{transform:scaleX(1)}",
               "96.1%{transform:scaleX(0)}", "100%{transform:scaleX(0)}"]
        css.append(f"    @keyframes s{i}{{{''.join(kf)}}}")
        css.append(f"    .s{i}{{animation:s{i} {LOOP}s ease-in-out infinite}}")
        parts.append(f'    <rect x="{x}" y="150" width="{w}" height="8" rx="2" fill="{theme["track"]}"/>')
        parts.append(f'    <rect class="f s{i}" x="{x}" y="150" width="{w}" height="8" rx="2" fill="{theme["accent"]}"/>')
        x += w + GAP
    css.append("    " + REDUCED)
    css.append("  </style>")
    body = "\n".join([
        *css,
        f'  <text x="0" y="84" font-family="{escape(FONT)}" font-size="76" font-weight="800" '
        f'letter-spacing="-2.6" fill="{theme["text"]}">Socheat <tspan fill="{theme["accent"]}">Rotanak</tspan></text>',
        text(2, 124, "Local-first tools, built in Rust.", 22, theme["muted"]),
        '  <g class="g">', *parts, "  </g>",
        text(0, 188, "SEGMENTED  /  RESUMABLE  /  LOCAL-FIRST", 11, theme["faint"], family=MONO, spacing=1.6),
    ])
    return svg(FULL, 200, "Socheat Rotanak: local-first tools, built in Rust", body)


# ------------------------------------------------------------- languages
LANGS = [("Rust", "rust", 69.6), ("TypeScript", "typescript", 11.1), ("JavaScript", "javascript", 7.8),
         ("Svelte", "svelte", 4.2), ("Other", None, 7.3)]
MONTH = "NOVEMBER 2026"


def languages(theme: dict) -> str:
    h = 140
    bx, by, bw, bh, gap = 36, 62, FULL - 72, 12, 2
    inner = bw - gap * (len(LANGS) - 1)
    total = sum(p for *_, p in LANGS)
    css = ["  <style>",
           "    .l{transform-box:fill-box;transform-origin:0 50%;animation:grow 1.1s cubic-bezier(.2,.7,.2,1) both}",
           "    @keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}",
           "    " + REDUCED, "  </style>"]
    segs, legend, cur = [], [], bx
    col = bw / len(LANGS)
    for i, (name, key, pct) in enumerate(LANGS):
        c = theme["ramp"][i]
        w = max(5.0, inner * pct / total)
        segs.append(f'  <rect class="l" style="animation-delay:{i * 0.12:.2f}s" x="{cur:.1f}" y="{by}" '
                    f'width="{w:.1f}" height="{bh}" rx="3" fill="{c}"/>')
        cur += w + gap
        x = bx + i * col
        if key:
            legend.append(icon(key, x, 94, 18, c))
        else:
            legend.append(f'  <circle cx="{x + 9}" cy="103" r="4" fill="{c}"/>')
        legend.append(
            f'  <text x="{x + 28}" y="108" font-family="{escape(FONT)}" font-size="14" fill="{theme["text"]}">'
            f'{escape(name)}<tspan dx="8" font-family="{escape(MONO)}" font-size="11" fill="{theme["muted"]}">'
            f'{pct:.1f}%</tspan></text>')
    body = "\n".join([
        *css, card(0, FULL, h, theme),
        text(36, 38, "LANGUAGES", 10, theme["accent"], family=MONO, spacing=1.6),
        text(FULL - 36, 38, f"PUBLIC REPOS  /  BY BYTES  /  AS OF {MONTH}", 10, theme["faint"],
             family=MONO, anchor="end", spacing=1.3),
        *segs, *legend,
    ])
    return svg(FULL, h, f"Language mix across public repositories, as of November 2026: "
               + ", ".join(f"{n} {p:.1f}%" for n, _, p in LANGS), body)


# --------------------------------------------------------------- contact
def pill(theme: dict, key: str, label: str, width: int, alt: str) -> str:
    h = 44
    body = "\n".join([
        card(0, width, h, theme),
        icon(key, 16, 12, 20, theme["accent"]),
        text(48, 27, label, 14, theme["text"], weight=500),
    ])
    return svg(width, h, alt, body)


def write(name: str, content: str) -> None:
    (ASSETS / name).write_text(content)
    print("wrote", name, len(content))


def main() -> None:
    for tag, theme in (("light", LIGHT), ("dark", DARK)):
        write(f"header-{tag}.svg", header(theme))
        write(f"languages-{tag}.svg", languages(theme))
        write(f"contact-email-{tag}.svg", pill(theme, "gmail", "socheatrotanak@gmail.com", 280, "Email socheatrotanak@gmail.com"))
        write(f"contact-x-{tag}.svg", pill(theme, "x", "@ZeusVeilmon", 176, "X: @ZeusVeilmon"))


if __name__ == "__main__":
    main()
