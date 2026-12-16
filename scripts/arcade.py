#!/usr/bin/env python3
"""Genera los SVG con estilo arcade del README de perfil de GitHub.

    python scripts/arcade.py               # escribe los SVG en ./dist
    python scripts/arcade.py --preview     # ademas dist/preview.html para verlo en local

Los textos del perfil estan en el bloque CONFIG. Solo usa la libreria estandar de Python.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import random
import re
import urllib.request
from pathlib import Path

# ── CONFIG ────────────────────────────────────────────────────────────────────
USER = "Manuqc98"
NAME = "MANUEL QUEIRO CASTRO"
ROLE = "BACKEND SOFTWARE ENGINEER"
CHIPS = [("C#/.NET", "purple"), ("PYTHON", "yellow"), ("SQL", "cyan"), ("JAVA/SPRING BOOT", "green")]
PLAYER = [
    ("CLASS", "BACKEND ENGINEER"),
    ("LEVEL", "7+ YEARS OF XP"),
    ("BASE", "A CORUÑA, SPAIN"),
    ("GUILD", "IDONEEA"),
]
MOTTO = "BUILD CLEAN, KEEP IT LOCAL-FIRST, SHIP WHAT SOLVES REAL PROBLEMS."
BUTTONS = [("btn-linkedin", "LINKEDIN", "cyan"), ("btn-repos", "REPOS", "green")]

W = 840
C = {
    "bg": "#0b0716", "panel": "#160f2c", "line": "#2b2150", "text": "#ece9f5", "dim": "#8a84a3",
    "yellow": "#ffd23f", "orange": "#ff9f43", "pink": "#ff4f8b", "cyan": "#3ad6e0",
    "green": "#4cdc3c", "purple": "#a06cf0", "red": "#ff4d4d", "grey": "#5c5478",
}

# ── FUENTE PIXEL 5x7 ──────────────────────────────────────────────────────────
_F = """
A .###. #...# #...# ##### #...# #...# #...#
B ####. #...# #...# ####. #...# #...# ####.
C .###. #...# #.... #.... #.... #...# .###.
D ####. #...# #...# #...# #...# #...# ####.
E ##### #.... #.... ####. #.... #.... #####
F ##### #.... #.... ####. #.... #.... #....
G .###. #...# #.... #.### #...# #...# .####
H #...# #...# #...# ##### #...# #...# #...#
I .###. ..#.. ..#.. ..#.. ..#.. ..#.. .###.
J ..### ...#. ...#. ...#. ...#. #..#. .##..
K #...# #..#. #.#.. ##... #.#.. #..#. #...#
L #.... #.... #.... #.... #.... #.... #####
M #...# ##.## #.#.# #.#.# #...# #...# #...#
N #...# #...# ##..# #.#.# #..## #...# #...#
O .###. #...# #...# #...# #...# #...# .###.
P ####. #...# #...# ####. #.... #.... #....
Q .###. #...# #...# #...# #.#.# #..#. .##.#
R ####. #...# #...# ####. #.#.. #..#. #...#
S .#### #.... #.... .###. ....# ....# ####.
T ##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..
U #...# #...# #...# #...# #...# #...# .###.
V #...# #...# #...# #...# #...# .#.#. ..#..
W #...# #...# #...# #.#.# #.#.# #.#.# .#.#.
X #...# #...# .#.#. ..#.. .#.#. #...# #...#
Y #...# #...# .#.#. ..#.. ..#.. ..#.. ..#..
Z ##### ....# ...#. ..#.. .#... #.... #####
0 .###. #...# #..## #.#.# ##..# #...# .###.
1 ..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.
2 .###. #...# ....# ...#. ..#.. .#... #####
3 ####. ....# ....# .###. ....# ....# ####.
4 ...#. ..##. .#.#. #..#. ##### ...#. ...#.
5 ##### #.... ####. ....# ....# #...# .###.
6 .###. #.... #.... ####. #...# #...# .###.
7 ##### ....# ...#. ..#.. .#... .#... .#...
8 .###. #...# #...# .###. #...# #...# .###.
9 .###. #...# #...# .#### ....# ....# .###.
. ..... ..... ..... ..... ..... .##.. .##..
, ..... ..... ..... ..... .##.. ..#.. .#...
: ..... .##.. .##.. ..... .##.. .##.. .....
- ..... ..... ..... .###. ..... ..... .....
+ ..... ..#.. ..#.. ##### ..#.. ..#.. .....
/ ....# ....# ...#. ..#.. .#... #.... #....
# .#.#. .#.#. ##### .#.#. ##### .#.#. .#.#.
! ..#.. ..#.. ..#.. ..#.. ..#.. ..... ..#..
? .###. #...# ....# ...#. ..#.. ..... ..#..
' ..#.. ..#.. ..... ..... ..... ..... .....
( ...#. ..#.. .#... .#... .#... ..#.. ...#.
) .#... ..#.. ...#. ...#. ...#. ..#.. .#...
& .##.. #..#. #.#.. .#... #.#.# #..#. .##.#
% ##..# ##..# ...#. ..#.. .#... #..## #..##
* ..... #.#.# .###. ##### .###. #.#.# .....
= ..... ..... ##### ..... ##### ..... .....
< ...#. ..#.. .#... #.... .#... ..#.. ...#.
> .#... ..#.. ...#. ....# ...#. ..#.. .#...
_..... ..... ..... ..... ..... ..... #####
· ..... ..... ..... ..#.. ..... ..... .....
▶ #.... ##... ###.. ####. ###.. ##... #....
▼ ..... ##### .###. .###. ..#.. ..#.. .....
★ ..#.. ..#.. ##### .###. .###. ##.## #...#
"""
FONT = {ln[0]: ln[2:].split() for ln in _F.strip("\n").splitlines()}
FONT[" "] = ["....."] * 7
MARKS = {"acute": ["...#.", "..#.."], "tilde": [".##.#", "#.##."]}
ACCENTS = {"Á": ("A", "acute"), "É": ("E", "acute"), "Í": ("I", "acute"),
           "Ó": ("O", "acute"), "Ú": ("U", "acute"), "Ñ": ("N", "tilde")}


def _glyph(ch: str) -> list[tuple[int, int]]:
    base, mark = ACCENTS.get(ch, (ch, None))
    rows = FONT.get(base, FONT["?"])
    px = [(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == "#"]
    if mark:
        px += [(x, y - 3) for y, r in enumerate(MARKS[mark]) for x, c in enumerate(r) if c == "#"]
    return px


def _runs(pixels) -> str:
    """Une los pixeles de cada fila en tramos horizontales y devuelve un path."""
    rows: dict[int, list[int]] = {}
    for x, y in pixels:
        rows.setdefault(y, []).append(x)
    out = []
    for y, xs in sorted(rows.items()):
        xs = sorted(set(xs))
        start = prev = xs[0]
        for x in xs[1:] + [None]:
            if x is not None and x == prev + 1:
                prev = x
                continue
            out.append(f"M{start} {y}h{prev - start + 1}v1h-{prev - start + 1}z")
            if x is not None:
                start = prev = x
    return "".join(out)


def tw(s: str, scale: int) -> int:
    return (len(s) * 6 - 1) * scale


# Zonas ocupadas de la tarjeta en curso: las estrellas del fondo no caen encima.
_BOXES: list[tuple[float, float, float, float]] = []


def keep(x0: float, y0: float, x1: float, y1: float, pad: int = 14) -> None:
    _BOXES.append((x0 - pad, y0 - pad, x1 + pad, y1 + pad))


def pix(s: str, x: float, y: float, scale: int = 2, fill: str = C["text"],
        anchor: str = "start", attrs: str = "") -> str:
    if anchor == "middle":
        x -= tw(s, scale) / 2
    elif anchor == "end":
        x -= tw(s, scale)
    keep(x, y - 3 * scale, x + tw(s, scale), y + 7 * scale)
    pixels = [(i * 6 + gx, gy) for i, ch in enumerate(s) for gx, gy in _glyph(ch)]
    return (f'<path transform="translate({x:g} {y:g}) scale({scale})" '
            f'd="{_runs(pixels)}" fill="{fill}"{attrs}/>')


def sprite(rows: list[str], pal: dict[str, str], x: float, y: float, scale: int,
           attrs: str = "", reg: bool = True) -> str:
    if reg:
        keep(x, y, x + len(rows[0]) * scale, y + len(rows) * scale)
    by: dict[str, list] = {}
    for ry, r in enumerate(rows):
        for rx, c in enumerate(r):
            if c in pal:
                by.setdefault(c, []).append((rx, ry))
    paths = "".join(f'<path d="{_runs(p)}" fill="{pal[c]}"/>' for c, p in by.items())
    return f'<g transform="translate({x:g} {y:g}) scale({scale})"{attrs}>{paths}</g>'


def wrap(s: str, width: int) -> list[str]:
    lines, cur = [], ""
    for word in s.split():
        if cur and len(cur) + 1 + len(word) > width:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    return lines + [cur] if cur else lines


# ── SPRITES (originales) ──────────────────────────────────────────────────────
JELLY = (["...###...", ".#######.", "##.###.##", "#########", ".#.#.#.#.", "#.#...#.#"],
         ["...###...", ".#######.", "##.###.##", "#########", "#.#.#.#.#", ".#.#.#.#."])
CYCLOPS = (["..#...#..", "...#.#...", ".#######.", "##..#..##", "#########", ".#######.", ".#.....#.", "#.......#"],
           ["..#...#..", "...#.#...", ".#######.", "##..#..##", "#########", ".#######.", ".#.....#.", "..#...#.."])
SAUCER = (["...#####...", ".#########.", "##.#.#.#.##", "###########", "..##...##..", ".#.......#."],
          ["...#####...", ".#########.", "#.#.#.#.#.#", "###########", "..##...##..", "...#...#..."])
SHIP = [".....#.....", "....###....", "....#.#....", "...#####...", ".#.#####.#.", "###########", "#.##.#.##.#"]
UFO = ["....####....", "..########..", ".##.##.##.##", "############", "..###..###..", "...#....#..."]
DEV = [
    "....HHHHHH....", "...HHHHHHHH...", "..HHHHHHHHHH..", "..HHSSSSSSHH..", "..HSSSSSSSSH..",
    "..SSEESSEESS..", "..SSEESSEESS..", "..SSSSSSSSSS..", "...SSSMMSSS...", ".....SSSS.....",
    "...TTTTTTTT...", "..TTTTWWTTTT..", ".TTTTTWWTTTTT.", ".TTTTTTTTTTTT.", "SSLLLLLLLLLLSS",
    ".LLLLLLLLLLLL.",
]
DEV_PAL = {"H": "#4a2c1a", "S": "#f2c48d", "E": "#1b1430", "M": "#c0705a", "T": C["purple"],
           "W": C["text"], "L": "#8a84a3"}

# ── PIEZAS COMUNES ────────────────────────────────────────────────────────────
DEFS = f"""<linearGradient id="gt" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#fff27a"/><stop offset=".45" stop-color="{C['yellow']}"/>
<stop offset=".7" stop-color="{C['orange']}"/><stop offset="1" stop-color="{C['pink']}"/></linearGradient>
<filter id="glow" filterUnits="userSpaceOnUse" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="2.5" result="b"/>
<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity=".28"/></pattern>"""

CSS = """
.blink{animation:blink 1.1s infinite}@keyframes blink{0%,55%{opacity:1}56%,100%{opacity:0}}
.tw{animation:tw 3.2s ease-in-out infinite}@keyframes tw{50%{opacity:.15}}
.march{animation:march 3.2s steps(8) infinite alternate}@keyframes march{to{transform:translateX(40px)}}
.fa{animation:fa .8s infinite}@keyframes fa{0%,49%{opacity:1}50%,100%{opacity:0}}
.fb{animation:fb .8s infinite}@keyframes fb{0%,49%{opacity:0}50%,100%{opacity:1}}
.shot{animation:shot 2.6s linear infinite}
@keyframes shot{0%{transform:translateY(0);opacity:1}40%{transform:translateY(-150px);opacity:1}41%,100%{transform:translateY(-150px);opacity:0}}
.ufo{animation:ufo 14s linear infinite}@keyframes ufo{0%{transform:translateX(0)}55%,100%{transform:translateX(1000px)}}
.in{animation:in .35s backwards}@keyframes in{from{opacity:0}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def svg(w: int, h: int, body: str, label: str, n_stars: int = 0, seed: int = 0) -> str:
    sky = stars(w, h, n_stars, seed) if n_stars else ""
    _BOXES.clear()
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'shape-rendering="crispEdges" role="img" aria-label="{esc(label)}">\n'
            f"<title>{esc(label)}</title>\n<defs>{DEFS}</defs><style>{CSS}</style>\n"
            f'<rect x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" rx="14" fill="{C["bg"]}" '
            f'stroke="{C["line"]}" stroke-width="3"/>\n{sky}\n{body}\n'
            f'<rect x="3" y="3" width="{w - 6}" height="{h - 6}" rx="12" fill="url(#scan)"/>\n</svg>\n')


def stars(w: int, h: int, n: int, seed: int) -> str:
    rnd = random.Random(seed)
    out = []
    for _ in range(n * 30):
        if len(out) >= n:
            break
        x, y = rnd.randint(8, w - 10), rnd.randint(8, h - 10)
        if any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in _BOXES):
            continue
        s = rnd.choice([2, 2, 2, 3])
        col = rnd.choice(["#ccccdd", "#888899", "#666680"])
        tw_attr = f' class="tw" style="animation-delay:-{rnd.uniform(0, 3.2):.1f}s"' if rnd.random() < .45 else ""
        out.append(f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="{col}"{tw_attr}/>')
    return "".join(out)


def chip(label: str, x: float, y: float, color: str) -> tuple[str, int]:
    w = tw(label, 2) + 20
    col = C[color]
    keep(x, y, x + w, y + 26)
    return (f'<rect x="{x:g}" y="{y:g}" width="{w}" height="26" fill="{col}" fill-opacity=".08" '
            f'stroke="{col}" stroke-width="2"/>' + pix(label, x + 10, y + 6, 2, col)), w


def chip_row(items, y: float, x_end: float | None = None, center: float | None = None, gap: int = 10) -> str:
    widths = [tw(lbl, 2) + 20 for lbl, _ in items]
    total = sum(widths) + gap * (len(items) - 1)
    x = (x_end - total) if x_end is not None else (center - total / 2)
    out = []
    for (lbl, col), w in zip(items, widths):
        out.append(chip(lbl, x, y, col)[0])
        x += w + gap
    return "".join(out)


def big(s: str, x: float, y: float, scale: int, fill: str, anchor: str = "start", glow: bool = True) -> str:
    """Texto grande con sombra desplazada y brillo, como los titulos de recreativa."""
    shadow = pix(s, x + scale, y + scale, scale, "#2a0f2f", anchor)
    text = pix(s, x, y, scale, fill, anchor)
    # el filtro va en un grupo sin escalar para que el desenfoque se mida en pixeles reales
    return shadow + (f'<g filter="url(#glow)">{text}</g>' if glow else text)


# ── TARJETAS ──────────────────────────────────────────────────────────────────
def header() -> str:
    h = 270
    b = []
    b.append(pix("1UP", 26, 20, 2, C["pink"], attrs=' class="blink"'))
    b.append(pix("CREDIT 01", W - 26, 20, 2, C["dim"], "end"))
    # ovni que cruza de vez en cuando
    b.append(f'<g transform="translate(-80 34)"><g class="ufo">{sprite(UFO, {"#": C["red"]}, 0, 0, 3, reg=False)}</g></g>')
    # formacion de marcianos (dos fotogramas)
    aliens = [(JELLY, "pink", 0, 0), (CYCLOPS, "green", 58, -4), (SAUCER, "cyan", 118, 0),
              (JELLY, "purple", 30, 48), (CYCLOPS, "yellow", 90, 44)]
    frames = []
    for (fr, col, ax, ay) in aliens:
        pal = {"#": C[col]}
        frames.append(sprite(fr[0], pal, ax, ay, 4, ' class="fa"', reg=False))
        frames.append(sprite(fr[1], pal, ax, ay, 4, ' class="fb" opacity="0"', reg=False))
    keep(36, 70, 36 + 162 + 40, 78 + 80)
    b.append(f'<g transform="translate(36 78)"><g class="march">{"".join(frames)}</g></g>')
    # nave y disparo
    b.append(sprite(SHIP, {"#": C["green"]}, 104, 224, 3))
    b.append(f'<rect class="shot" x="119" y="212" width="3" height="10" fill="{C["yellow"]}"/>')
    # textos
    right = W - 28
    b.append(big(NAME, right, 56, 4, "url(#gt)", "end"))
    b.append(pix(ROLE, right, 108, 2, C["cyan"], "end"))
    b.append(chip_row(CHIPS, 138, x_end=right))
    b.append(pix("- PRESS START -", right, 196, 2, C["text"], "end", ' class="blink"'))
    b.append(f'<rect x="3" y="{h - 14}" width="{W - 6}" height="3" fill="{C["green"]}"/>')
    label = f"{NAME} · {ROLE.capitalize()} · " + " · ".join(c for c, _ in CHIPS) + " · PRESS START"
    return svg(W, h, "".join(b), label, 90, 7)


def player() -> str:
    h = 252
    b = []
    keep(30, 58, W - 30, 62, 2)
    keep(30, 78, 180, 228)
    b.append(big("PLAYER 1", 30, 24, 3, C["pink"]))
    b.append(pix("READY!", W - 30, 24, 3, C["yellow"], "end", ' class="blink"'))
    b.append("".join(f'<rect x="{x}" y="60" width="4" height="2" fill="{C["line"]}"/>' for x in range(30, W - 30, 10)))
    # retrato
    b.append(f'<rect x="30" y="78" width="150" height="150" fill="{C["panel"]}" stroke="{C["cyan"]}" stroke-width="3"/>')
    b.append(sprite(DEV, DEV_PAL, 49, 89, 8))
    # ficha
    x0, xv = 214, 410
    for i, (k, v) in enumerate(PLAYER):
        y = 84 + i * 28
        b.append(pix(k, x0, y, 2, C["dim"]))
        b.append("".join(f'<rect x="{x}" y="{y + 12}" width="2" height="2" fill="{C["grey"]}"/>'
                         for x in range(x0 + tw(k, 2) + 10, xv - 10, 8)))
        b.append(pix(v, xv, y, 2, [C["cyan"], C["yellow"], C["green"], C["purple"]][i % 4]))
    b.append(pix("MISSION:", x0, 200, 2, C["pink"]))
    for i, line in enumerate(wrap(MOTTO, 40)):
        b.append(pix(line, x0 + tw("MISSION:", 2) + 12, 200 + i * 22, 2, C["text"]))
    label = "PLAYER 1 · " + " · ".join(f"{k}: {v}" for k, v in PLAYER) + f" · MISSION: {MOTTO}"
    return svg(W, h, "".join(b), label, 30, 11)


def button(label: str, color: str) -> str:
    w, h = 260, 64
    col = C[color]
    text = f"▶ {label}"
    body = (f'<rect x="10" y="{h - 16}" width="{w - 20}" height="5" fill="{col}" opacity=".35"/>'
            + pix(text, w / 2, 22, 3, col, "middle"))
    return svg(w, h, body, label).replace(f'stroke="{C["line"]}"', f'stroke="{col}"', 1)


# ── PREVIEW LOCAL ─────────────────────────────────────────────────────────────
def _post_markdown(body: bytes, token: str | None) -> str:
    headers = {"User-Agent": "arcade-readme", "Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request("https://api.github.com/markdown", data=body, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


def preview(out: Path, readme: Path) -> None:
    """Renderiza el README con la API de markdown de GitHub y lo apunta a los SVG locales."""
    body = json.dumps({"text": readme.read_text(encoding="utf-8"), "mode": "gfm",
                       "context": f"{USER}/{USER}"}).encode()
    rendered = _post_markdown(body, os.environ.get("GITHUB_TOKEN"))
    rendered = re.sub(r"https://raw\.githubusercontent\.com/[^/]+/[^/]+/output/", "", rendered)
    page = f"""<!doctype html><html><head><meta charset="utf-8"><title>Preview README</title>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/github-markdown-css/5.5.1/github-markdown-dark.min.css">
<style>body{{background:#0d1117;margin:0}}
.markdown-body{{box-sizing:border-box;max-width:830px;margin:24px auto;padding:24px;
border:1px solid #30363d;border-radius:6px}}</style></head>
<body><article class="markdown-body">{rendered}</article></body></html>"""
    (out / "preview.html").write_text(page, encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="dist")
    ap.add_argument("--preview", action="store_true")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    files = {
        "header.svg": header(),
        "player.svg": player(),
    }
    for fname, label, color in BUTTONS:
        files[f"{fname}.svg"] = button(label, color)
    for name, content in files.items():
        (out / name).write_text(content, encoding="utf-8")
    print(f"{len(files)} SVG en {out}/")
    if args.preview:
        preview(out, Path(__file__).resolve().parent.parent / "README.md")
        print(f"Preview: {(out / 'preview.html').resolve()}")


if __name__ == "__main__":
    main()
