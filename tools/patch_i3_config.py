#!/usr/bin/env python3
"""Integra o tema Materia-UI a um config do i3 existente, preservando atalhos.

Uso:
  patch_i3_config.py [--src ~/.config/i3/config] [--theme theme/materia-ui.conf]
                     [--dst CAMINHO] [--validate]

O que ele faz:
  - remove o bloco `bar { ... }`, linhas `font`, `client.*`, `gaps`, `smart_gaps`,
    `default_border` e `title_align` antigos;
  - insere o bloco de tema (theme/materia-ui.conf) logo após `set $mod ...`;
  - troca o comando de lock (`set $Locker ...`) por lock-materia.sh;
  - troca o wallpaper do feh pelo wallpaper do tema e adiciona `xrdb -merge`;
  - usa dmenu-materia e rofi com `-theme materia-ui` nos atalhos existentes.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DEFAULT_SRC = os.path.expanduser("~/.config/i3/config")
DEFAULT_THEME = os.path.join(ROOT, "theme", "materia-ui.conf")
MATERIA_DIR = "~/.config/i3/materia-ui"

THEME_LINES = [
    f"exec_always --no-startup-id xrdb -merge {MATERIA_DIR}/Xresources",
    f"exec_always --no-startup-id feh --bg-fill {MATERIA_DIR}/wallpaper.png",
]

REMOVE_PATTERNS = [
    re.compile(r"^\s*font\s+"),
    re.compile(r"^\s*client\.\w+\s+"),
    re.compile(r"^\s*gaps\s+"),
    re.compile(r"^\s*smart_gaps\b"),
    re.compile(r"^\s*default_border\b"),
    re.compile(r"^\s*title_align\b"),
]


def strip_bar_blocks(lines):
    out = []
    i = 0
    n = len(lines)
    bar_re = re.compile(r"^\s*bar\s*\{")
    while i < n:
        if bar_re.match(lines[i]):
            depth = lines[i].count("{") - lines[i].count("}")
            i += 1
            while i < n and depth > 0:
                depth += lines[i].count("{") - lines[i].count("}")
                i += 1
            continue
        out.append(lines[i])
        i += 1
    return out


MARK_BEGIN = "# >>> materia-ui theme >>>"
MARK_END = "# <<< materia-ui theme <<<"


def strip_marked_blocks(lines):
    out = []
    skipping = False
    skip_blank = False
    for line in lines:
        if MARK_BEGIN in line:
            skipping = True
            skip_blank = False
            continue
        if MARK_END in line:
            skipping = False
            skip_blank = True
            continue
        if skipping:
            continue
        if skip_blank:
            skip_blank = False
            if line.strip() == "":
                continue
        out.append(line)
    return out


def patch(src_text, theme_text):
    lines = src_text.splitlines()
    theme_lines = [l for l in theme_text.splitlines()]
    lines = strip_marked_blocks(lines)
    lines = strip_bar_blocks(lines)

    out = []
    inserted = False
    have_xrdb = False
    have_wall = False

    def insert_theme():
        nonlocal inserted, have_xrdb, have_wall
        if not inserted:
            out.append(MARK_BEGIN)
            out.extend(theme_lines)
            out.append("")
            # execs do tema (xrdb sempre; wallpaper só se o config não tiver feh)
            out.append(THEME_LINES[0])
            have_xrdb = True
            if not any("feh --bg-fill" in l for l in lines):
                out.append(THEME_LINES[1])
                have_wall = True
            out.append(MARK_END)
            out.append("")
            inserted = True

    for line in lines:
        if any(p.match(line) for p in REMOVE_PATTERNS):
            continue
        # set $Locker ...
        if re.match(r"^\s*set\s+\$Locker\b", line):
            out.append(f"set $Locker {MATERIA_DIR}/lock-materia.sh && sleep 1")
            continue
        # wallpaper do feh
        if "feh --bg-fill" in line and re.match(r"^\s*exec", line):
            out.append(f"exec_always --no-startup-id feh --bg-fill {MATERIA_DIR}/wallpaper.png")
            have_wall = True
            if THEME_LINES[0] not in out and not have_xrdb:
                out.append(THEME_LINES[0])
                have_xrdb = True
            continue
        if re.search(r"xrdb\s+-merge.*materia-ui", line):
            # já é inserido junto com o bloco de tema; evita duplicar no re-apply
            have_xrdb = True
            continue
        # launchers
        if "dmenu_run" in line:
            line = line.replace("dmenu_run", f"{MATERIA_DIR}/dmenu-materia")
        if re.search(r"\brofi\b.*-show\s+drun", line) and "-theme" not in line:
            line = line.rstrip() + " -theme materia-ui"
        out.append(line)
        if not inserted and re.match(r"^\s*set\s+\$mod\s+\S+", line):
            out.append("")
            insert_theme()

    if not inserted:
        out = theme_lines + [""] + out

    # garantir execs do tema uma única vez
    text = "\n".join(out)
    if THEME_LINES[0] not in text:
        text += "\n" + THEME_LINES[0] + "\n"
    if THEME_LINES[1] not in text and not have_wall:
        text += THEME_LINES[1] + "\n"
    return text.rstrip() + "\n"


def validate(path):
    if not shutil.which("i3"):
        print("i3 não encontrado; pulando validação (-C).")
        return True
    r = subprocess.run(["i3", "-C", "-c", path], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout[-2000:])
        print(r.stderr[-2000:])
        return False
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=DEFAULT_SRC)
    ap.add_argument("--theme", default=DEFAULT_THEME)
    ap.add_argument("--dst", default=None)
    ap.add_argument("--validate", action="store_true")
    args = ap.parse_args()

    with open(args.src, encoding="utf-8", errors="replace") as fh:
        src_text = fh.read()
    with open(args.theme, encoding="utf-8") as fh:
        theme_text = fh.read()

    result = patch(src_text, theme_text)

    if args.dst:
        dst = args.dst
    else:
        dst = sys.stdout
    if args.dst:
        os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
        fd, tmp = tempfile.mkstemp(prefix="i3-config-", dir=os.path.dirname(os.path.abspath(dst)))
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(result)
        if args.validate and not validate(tmp):
            os.unlink(tmp)
            sys.exit("Config inválido; nada foi gravado.")
        os.replace(tmp, dst)
    else:
        if args.validate:
            fd, tmp = tempfile.mkstemp(prefix="i3-config-")
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                fh.write(result)
            ok = validate(tmp)
            os.unlink(tmp)
            if not ok:
                sys.exit(1)
        sys.stdout.write(result)


if __name__ == "__main__":
    main()
