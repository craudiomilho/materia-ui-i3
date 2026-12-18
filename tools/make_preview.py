#!/usr/bin/env python3
"""Gera docs/preview.png — mockup ilustrativo do tema Materia-UI para i3wm."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
F_UI = os.path.join(ROOT, "assets", "fonts", "Reactor7.ttf")
W, H = 1920, 1080

OUTER = "#101016"
SLOPE = "#7e808a"
LIGHT = "#eceef2"
MID = "#989aa8"
INNER = "#44466c"
SHADOW = "#181a48"
INK = "#f0f0f4"
LABEL = "#38c8e8"
LABEL_HI = "#7cf4ff"
MUTED = "#8a8eb8"
YELLOW = "#f0e442"
RED = "#ff5555"
GREEN = "#5ce46c"
HP1 = "#2444dc"
HP2 = "#6088f4"

_cache = {}


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def font(size):
    if size not in _cache:
        _cache[size] = ImageFont.truetype(F_UI, size)
    return _cache[size]


def text(d, xy, s, size=20, fill=INK, anchor="la", shadow=(1, 1)):
    if shadow:
        d.text((xy[0] + shadow[0], xy[1] + shadow[1]), s, font=font(size),
               fill=(0, 0, 0), anchor=anchor)
    d.text(xy, s, font=font(size), fill=rgb(fill), anchor=anchor)


def tile(img, x, y, w, h, bg, bt=LIGHT, bb=SLOPE, bl=None, br=None):
    """Bloco com bisel de 1px (como os blocos do i3bar)."""
    bl = bt if bl is None else bl
    br = bb if br is None else br
    d = ImageDraw.Draw(img)
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=rgb(bg))
    d.line([(x, y), (x + w - 1, y)], fill=rgb(bt))
    d.line([(x, y), (x, y + h - 1)], fill=rgb(bl))
    d.line([(x + w - 1, y), (x + w - 1, y + h - 1)], fill=rgb(br))
    d.line([(x, y + h - 1), (x + w - 1, y + h - 1)], fill=rgb(bb))


def draw_bar(img):
    """Barra i3bar de 34px com workspaces e módulos em tiles FF7."""
    d = ImageDraw.Draw(img)
    bar_h = 34
    d.rectangle([0, 0, W, bar_h - 1], fill=rgb("#04082e"))
    fs = 18
    x = 6
    # workspaces
    ws = [("1", "visible"), ("2", "focused"), ("3", "idle"), ("4", "idle"),
          ("5", "idle"), ("6", "idle")]
    for name, st in ws:
        tw = int(d.textlength(f" {name} ", font=font(fs))) + 6
        if st == "focused":
            bg, fg, bt, bb = HP1, "#ffffff", LIGHT, "#16309c"
        elif st == "visible":
            bg, fg, bt, bb = "#10267a", INK, MID, SHADOW
        else:
            bg, fg, bt, bb = "#050a2c", MUTED, INNER, SHADOW
        tile(img, x, 0, tw, bar_h, bg, bt, bb)
        text(d, (x + tw // 2, bar_h // 2), name, fs, fg, anchor="mm", shadow=None)
        x += tw + 4
    # módulos à direita
    mods = [("CPU", "23%", INK), ("MEM", "5.8/19G", INK), ("HD", "48%", INK),
            ("VOL", "65%", INK), ("REDE", "enp3s0 192.168.3.59", INK),
            ("BAT+", "100%", GREEN), ("HORA", "21:10", INK),
            ("DATA", "qui 17/12", INK)]
    # mede largura total
    widths = []
    for label, val, col in mods:
        wl = int(d.textlength(f" {label} ", font=font(fs))) + 6
        wv = int(d.textlength(f" {val} ", font=font(fs))) + 6
        widths.append((wl, wv))
    total = sum(wl + wv + 8 for wl, wv in widths) + 6
    x = W - total
    for (label, val, col), (wl, wv) in zip(mods, widths):
        bw = 34
        # label (borda esquerda/topo/base; direita invisível)
        tile(img, x, 0, wl, bw, "#050b3c", LIGHT, SLOPE, LIGHT, "#050b3c")
        text(d, (x + wl // 2, bw // 2), label, fs, LABEL, anchor="mm", shadow=None)
        # valor
        tile(img, x + wl, 0, wv, bw, "#050b3c", LIGHT, SLOPE, "#050b3c", SLOPE)
        text(d, (x + wl + wv // 2, bw // 2), val, fs, col, anchor="mm", shadow=None)
        x += wl + wv + 8


FOLDER = [
    "..oooooo....",
    ".oLLLLLLo...",
    "oLyyyyyyLooo",
    "oLyyyyyyyLSo",
    "oyyyyyyyyyYo",
    "oyyyyyyyyyYo",
    "oYYYYYYYYYYo",
    ".oooooooooo.",
]


def px_grid(d, rows, x, y, scale, pal):
    for ry, row in enumerate(rows):
        for rx, ch in enumerate(row):
            if ch in pal:
                d.rectangle([x + rx * scale, y + ry * scale,
                             x + (rx + 1) * scale - 1, y + (ry + 1) * scale - 1],
                            fill=rgb(pal[ch]))


def draw_window(img, x, y, w, h, title, focused=False, icon=None):
    d = ImageDraw.Draw(img)
    border = "#7cf4ff" if focused else "#44466c"
    tbg = "#0b1c94" if focused else "#040a30"
    tfg = INK if focused else MUTED
    # borda 2px
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=rgb(border))
    # área interna
    d.rectangle([x + 2, y + 2, x + w - 3, y + h - 3], fill=rgb("#050a38"))
    # titlebar
    tb_h = 30
    d.rectangle([x + 2, y + 2, x + w - 3, y + 2 + tb_h - 1], fill=rgb(tbg))
    d.line([(x + 2, y + 2 + tb_h), (x + w - 3, y + 2 + tb_h)], fill=rgb("#101016" if not focused else "#eceef2"))
    # indicador lateral (faixa clara antes do título)
    if focused:
        d.rectangle([x + 8, y + 8, x + 11, y + 2 + tb_h - 5], fill=rgb("#eceef2"))
    text(d, (x + 20, y + 2 + tb_h // 2), title, 20, tfg, anchor="lm", shadow=(1, 1))
    return x + 2, y + 2 + tb_h + 1, w - 4, h - tb_h - 5


def draw_rofi(img, cx, cy, w, h):
    d = ImageDraw.Draw(img)
    x, y = cx - w // 2, cy - h // 2
    # sombra
    d.rectangle([x + 8, y + 8, x + w + 8, y + h + 8], fill="#02030c")
    # borda externa prateada 3px + fundo janela
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=rgb(LIGHT))
    d.rectangle([x + 3, y + 3, x + w - 4, y + h - 4], fill=rgb(SLOPE))
    d.rectangle([x + 4, y + 4, x + w - 5, y + h - 5], fill=rgb("#000050"))
    # inputbar
    ix, iy, iw, ih = x + 14, y + 14, w - 28, 40
    tile(img, ix, iy, iw, ih, "#050b3c", MID, MID, MID, MID)
    text(d, (ix + 12, iy + ih // 2), ">", 24, LABEL_HI, anchor="lm", shadow=(1, 1))
    text(d, (ix + 34, iy + ih // 2), "mate", 24, INK, anchor="lm", shadow=(1, 1))
    text(d, (ix + 88, iy + ih // 2), "ri", 24, LABEL_HI, anchor="lm", shadow=(0, 0))
    # lista
    rows = [
        ("Materia-UI — Arquivos", "folder", False),
        ("Firefox", "globe", False),
        ("Konsole", "term", False),
        ("Configurações do Sistema", "gear", False),
        ("Kate", "page", False),
        ("Elisa", "note", False),
    ]
    ry = iy + ih + 10
    for i, (name, icon, sel) in enumerate(rows):
        rh = 38
        if i == 0:
            tile(img, ix, ry, iw, rh, HP1, LIGHT, "#16309c", LIGHT, "#16309c")
            fg = "#ffffff"
        else:
            fg = INK
        # mini ícone
        if icon == "folder":
            px_grid(d, FOLDER, ix + 10, ry + 7, 2, {"o": OUTER, "L": LIGHT, "y": YELLOW, "Y": "#b89a10", "S": SLOPE})
        elif icon == "globe":
            d.rectangle([ix + 12, ry + 9, ix + 34, ry + 31], fill=rgb(LIGHT))
            d.rectangle([ix + 15, ry + 12, ix + 31, ry + 28], fill=rgb(LABEL))
            d.rectangle([ix + 20, ry + 12, ix + 28, ry + 28], fill=rgb(GREEN))
        elif icon == "term":
            d.rectangle([ix + 12, ry + 9, ix + 34, ry + 31], fill=rgb(LIGHT))
            d.rectangle([ix + 15, ry + 12, ix + 31, ry + 28], fill=rgb(HP1))
            d.rectangle([ix + 18, ry + 16, ix + 21, ry + 25], fill=rgb("#ffffff"))
        elif icon == "gear":
            px_grid(d, FOLDER, ix + 10, ry + 7, 2, {"o": OUTER, "L": "#f0e442", "y": YELLOW, "Y": "#b89a10", "S": "#b89a10"})
        elif icon == "page":
            d.rectangle([ix + 14, ry + 8, ix + 32, ry + 32], fill=rgb(LIGHT))
            d.rectangle([ix + 17, ry + 15, ix + 29, ry + 17], fill=rgb(LABEL))
            d.rectangle([ix + 17, ry + 21, ix + 29, ry + 23], fill=rgb(LABEL))
        else:
            d.rectangle([ix + 13, ry + 9, ix + 33, ry + 31], fill=rgb(LIGHT))
            d.rectangle([ix + 16, ry + 12, ix + 30, ry + 28], fill=rgb(HP1))
            d.rectangle([ix + 21, ry + 14, ix + 25, ry + 26], fill=rgb(YELLOW))
        text(d, (ix + 48, ry + rh // 2), name, 22, fg, anchor="lm", shadow=(1, 1))
        ry += rh + 2


def main():
    wall = Image.open(os.path.join(ROOT, "assets", "wallpaper.png")).convert("RGB")
    img = wall.resize((W, H), Image.Resampling.LANCZOS)
    draw_bar(img)
    # três janelas em tile com gaps (inner 6 / outer 8)
    top, bottom, left, right, gap = 34 + 8, H - 8, 8, W - 8, 6
    lw = 940
    rx = left + lw + gap
    rw = right - rx
    y_in, h_all = top, bottom - top
    # janela 1: arquivos (focada)
    cx, cy, cw, ch = draw_window(img, left, top, lw, h_all, "Dolphin — materia-ui-i3", focused=True)
    d = ImageDraw.Draw(img)
    # conteúdo: lista de arquivos FF7
    text(d, (cx + 18, cy + 20), "Arquivo   Editar   Exibir   Navegar   Ajuda", 20, LABEL, anchor="lm")
    d.line([(cx + 12, cy + 38), (cx + cw - 12, cy + 38)], fill=rgb(INNER))
    files = [
        ("materia-ui-i3", True, "folder"),
        ("i3", False, "folder"),
        ("README.md", False, "file"),
        ("install.sh", False, "file"),
        ("theme", False, "folder"),
        ("wallpaper.png", False, "file"),
        ("lock.png", False, "file"),
    ]
    ry = cy + 56
    for name, sel, kind in files:
        rh = 42
        if sel:
            tile(img, cx + 14, ry, cw - 28, rh, HP1, LIGHT, "#16309c", LIGHT, "#16309c")
        ix, iy = cx + 34, ry + 8
        if kind == "folder":
            px_grid(d, FOLDER, ix, iy, 2, {"o": OUTER, "L": LIGHT, "y": YELLOW, "Y": "#b89a10", "S": SLOPE})
        else:
            d.rectangle([ix + 6, iy, ix + 24, iy + 26], fill=rgb(OUTER))
            d.rectangle([ix + 8, iy + 2, ix + 22, iy + 24], fill=rgb(LIGHT))
            d.rectangle([ix + 11, iy + 8, ix + 19, iy + 10], fill=rgb(LABEL))
            d.rectangle([ix + 11, iy + 14, ix + 19, iy + 16], fill=rgb(LABEL))
        text(d, (ix + 42, ry + rh // 2), name, 22, "#ffffff" if sel else INK, anchor="lm")
        ry += rh + 4

    # janela 2 (direita, cima): terminal
    rh_top = (h_all - gap) // 2
    cx, cy, cw, ch = draw_window(img, rx, top, rw, rh_top, "Terminal — bash", focused=False)
    d = ImageDraw.Draw(img)
    term = [
        ("usuario@materia", LABEL_HI, ":", INK, "~", GREEN, "$ ", INK, "fastfetch", YELLOW),
    ]
    ty = cy + 22
    text(d, (cx + 16, ty), "usuario@materia:~$ i3 --version", 21, INK, anchor="lm")
    ty += 30
    text(d, (cx + 16, ty), "i3 version 4.25.1 (2026-02-06)", 21, LABEL, anchor="lm")
    ty += 30
    text(d, (cx + 16, ty), "usuario@materia:~$ matteria-status", 21, INK, anchor="lm")
    ty += 30
    text(d, (cx + 16, ty), "workspaces: 1 2* 3 4 5 6", 21, GREEN, anchor="lm")
    ty += 30
    text(d, (cx + 16, ty), "tema: Materia-UI / FF7 PSX", 21, YELLOW, anchor="lm")
    ty += 34
    text(d, (cx + 16, ty), "usuario@materia:~$ _", 21, LABEL_HI, anchor="lm")

    # janela 3 (direita, baixo): monitor estilo FF7
    y2 = top + rh_top + gap
    cx, cy, cw, ch = draw_window(img, rx, y2, rw, h_all - rh_top - gap, "Elisa — Música", focused=False)
    d = ImageDraw.Draw(img)
    text(d, (cx + 18, cy + 22), "TOCANDO AGORA", 18, LABEL, anchor="lm")
    text(d, (cx + 18, cy + 52), "Materia-UI Theme — One-Winged Pixel", 24, INK, anchor="lm")
    # barras HP/MP decorativas
    for i, (label, col1, col2, val) in enumerate([("HP", HP1, HP2, 0.8), ("MP", "#20cc7c", "#b8fcf4", 0.64)]):
        bx, by = cx + 22, cy + 96 + i * 44
        text(d, (bx, by + 10), label, 17, LABEL, anchor="lm")
        gx, gw, gh = bx + 46, cw - 160, 20
        tile(img, gx, by, gw, gh, "#141638", INNER, MID, INNER, MID)
        fw = int((gw - 6) * val)
        d.rectangle([gx + 3, by + 3, gx + 3 + fw - 1, by + gh - 4], fill=rgb(col1))
        d.rectangle([gx + 3, by + 3, gx + 3 + fw - 1, by + 7], fill=rgb(col2))
        text(d, (gx + gw + 14, by + 10), "9999/9999", 21, INK, anchor="lm")
    text(d, (cx + 18, cy + ch - 24), "Materia-UI para i3wm — barra i3bar + i3status próprio", 18, MUTED, anchor="lm")

    # rofi sobreposto
    draw_rofi(img, W // 2 - 80, H // 2 + 60, 720, 420)

    os.makedirs(DOCS, exist_ok=True)
    out = os.path.join(DOCS, "preview.png")
    img.save(out)
    print("saved", out)


if __name__ == "__main__":
    main()
