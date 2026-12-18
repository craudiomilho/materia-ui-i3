#!/usr/bin/env python3
"""materia-status — status_command do i3bar no estilo Materia-UI / FF7.

Gera blocos JSON (protocolo i3bar v1) com:
  - workspaces em "tiles" com bisel prateado (foco em azul HP, urgente em vermelho/ouro)
  - indicador de modo (resize / system) quando ativo
  - módulos de status em duplas rótulo ciano + valor claro:
      CPU, MEM, HD, VOL, REDE, BAT e HORA/DATA

Sem dependências externas além de Python 3 e utilitários do sistema
(i3 via socket IPC, pactl para volume). Módulos que não existem no
sistema são simplesmente omitidos.
"""
import glob
import json
import locale
import os
import shutil
import socket
import struct
import subprocess
import sys
import time

try:
    locale.setlocale(locale.LC_TIME, "")
except Exception:
    pass

# ── Paleta Materia-UI ────────────────────────────────────────────────────
BAR_BG = "#04082e"
TILE_BG = "#050b3c"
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

# Blocos de status exibidos (ordem da esquerda para a direita, depois dos workspaces)
MODULES = os.environ.get("MATERIA_MODULES", "cpu,mem,disk,vol,net,bat,clock").split(",")
REFRESH = float(os.environ.get("MATERIA_REFRESH", "1"))

# ── i3 IPC (stdlib) ──────────────────────────────────────────────────────
_I3_PATH = None
_I3_ARGS = None


def _i3_socket():
    global _I3_PATH, _I3_ARGS
    if _I3_PATH is not None:
        return _I3_PATH
    p = os.environ.get("I3SOCK")
    if p and os.path.exists(p):
        _I3_PATH = p
        return p
    try:
        _I3_PATH = subprocess.check_output(
            ["i3", "--get-socketpath"], stderr=subprocess.DEVNULL, text=True
        ).strip()
    except Exception:
        _I3_PATH = ""
    return _I3_PATH


def i3_request(msg_type, payload=""):
    path = _i3_socket()
    if not path:
        return None
    try:
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        s.settimeout(0.25)
        s.connect(path)
        data = payload.encode()
        s.sendall(b"i3-ipc" + struct.pack("=II", len(data), msg_type) + data)
        hdr = b""
        while len(hdr) < 14:
            chunk = s.recv(14 - len(hdr))
            if not chunk:
                break
            hdr += chunk
        if len(hdr) < 14:
            s.close()
            return None
        magic, length, _ = struct.unpack("=6sII", hdr)
        body = b""
        while len(body) < length:
            chunk = s.recv(length - len(body))
            if not chunk:
                break
            body += chunk
        s.close()
        return json.loads(body.decode("utf-8"))
    except Exception:
        return None


def get_workspaces():
    ws = i3_request(1)  # GET_WORKSPACES
    if not isinstance(ws, list):
        ws = []
    # ordena por número quando possível, senão por nome
    def key(w):
        n = w.get("num", -1)
        return (n if isinstance(n, int) and n >= 0 else 9999, str(w.get("name", "")))
    return sorted(ws, key=key)


def get_binding_state():
    r = i3_request(12)  # GET_BINDING_STATE
    if isinstance(r, dict):
        return r.get("name", "default")
    return "default"


# ── helpers de formatação ────────────────────────────────────────────────
def block(text, color=INK, bg=BAR_BG, borders=None, sep_w=0, urgent=False):
    b = {
        "full_text": text,
        "color": color,
        "background": bg,
        "separator": False,
        "separator_block_width": sep_w,
    }
    if urgent:
        b["urgent"] = True
    if borders:
        b["border_top"], b["border_left"], b["border_bottom"], b["border_right"] = borders
    return b


def ws_block(w):
    name = str(w.get("name", w.get("num", "?")))
    if w.get("urgent"):
        bg, fg, bt, bb = "#521420", YELLOW, YELLOW, "#e83838"
    elif w.get("focused"):
        bg, fg, bt, bb = HP1, "#ffffff", LIGHT, "#16309c"
    elif w.get("visible"):
        bg, fg, bt, bb = "#10267a", INK, MID, SHADOW
    else:
        bg, fg, bt, bb = "#050a2c", MUTED, INNER, SHADOW
    return block(f" {name} ", color=fg, bg=bg, borders=(bt, bt, bb, bb), sep_w=4)


def tile(label, value, value_color=INK, label_color=LABEL, sep_w=8):
    """Dupla rótulo+valor formando um único tile com bisel."""
    return [
        block(f" {label} ", color=label_color, bg=TILE_BG,
              borders=(LIGHT, LIGHT, SLOPE, TILE_BG), sep_w=0),
        block(f" {value} ", color=value_color, bg=TILE_BG,
              borders=(LIGHT, SLOPE, SLOPE, TILE_BG), sep_w=sep_w),
    ]


def color_for_pct(pct, warn=70, bad=90):
    if pct >= bad:
        return RED
    if pct >= warn:
        return YELLOW
    return INK


# ── módulos ──────────────────────────────────────────────────────────────
_state = {"cpu": None}


def mod_cpu():
    try:
        with open("/proc/stat") as fh:
            vals = [int(x) for x in fh.readline().split()[1:]]
        idle = vals[3] + (vals[4] if len(vals) > 4 else 0)
        total = sum(vals)
        prev = _state.get("cpu")
        _state["cpu"] = (total, idle)
        if prev is None:
            pct = 0
        else:
            dt = total - prev[0]
            di = idle - prev[1]
            pct = int(round(100 * (dt - di) / dt)) if dt > 0 else 0
        pct = max(0, min(100, pct))
        return tile("CPU", f"{pct}%", color_for_pct(pct, 65, 90))
    except Exception:
        return []


def mod_mem():
    try:
        info = {}
        with open("/proc/meminfo") as fh:
            for line in fh:
                k, v = line.split(":", 1)
                info[k] = int(v.strip().split()[0])
        total = info["MemTotal"]
        avail = info.get("MemAvailable", info.get("MemFree", 0))
        used = total - avail
        pct = int(round(100 * used / total)) if total else 0
        val = f"{used / 1048576:.1f}/{total / 1048576:.0f}G"
        return tile("MEM", val, color_for_pct(pct, 75, 90))
    except Exception:
        return []


def mod_disk():
    try:
        st = os.statvfs("/")
        total = st.f_blocks * st.f_frsize
        free = st.f_bavail * st.f_frsize
        used = total - free
        pct = int(round(100 * used / total)) if total else 0
        return tile("HD", f"{pct}%", color_for_pct(pct, 80, 92))
    except Exception:
        return []


vol_cache = {"t": 0, "v": None}


def _vol_color(muted, pct):
    if muted or pct > 100:
        return RED
    return YELLOW if pct == 100 else INK


def mod_vol():
    if not shutil.which("pactl"):
        return []
    now = time.time()
    if now - vol_cache["t"] < 1.5 and vol_cache["v"] is not None:
        muted, pct = vol_cache["v"]
        return tile("VOL", "MUDO" if muted else f"{pct}%",
                    _vol_color(muted, pct))
    try:
        env = dict(os.environ, LC_ALL="C")
        muted = "Mute: yes" in subprocess.check_output(
            ["pactl", "get-sink-mute", "@DEFAULT_SINK@"], text=True,
            stderr=subprocess.DEVNULL, env=env)
        out = subprocess.check_output(
            ["pactl", "get-sink-volume", "@DEFAULT_SINK@"], text=True,
            stderr=subprocess.DEVNULL, env=env)
        pct = 0
        for tok in out.replace("/", " ").split():
            if tok.endswith("%"):
                pct = int(tok[:-1])
                break
        vol_cache["t"] = now
        vol_cache["v"] = (muted, pct)
        return tile("VOL", "MUDO" if muted else f"{pct}%", _vol_color(muted, pct))
    except Exception:
        return []


net_cache = {"t": 0, "v": None}


def _default_iface():
    try:
        with open("/proc/net/route") as fh:
            next(fh)
            for line in fh:
                parts = line.split()
                if len(parts) >= 2 and parts[1] == "00000000":
                    return parts[0]
    except Exception:
        pass
    return None


def _iface_ip(iface):
    try:
        import fcntl
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        req = struct.pack("256s", iface.encode()[:15])
        res = fcntl.ioctl(s.fileno(), 0x8915, req)  # SIOCGIFADDR
        s.close()
        return socket.inet_ntoa(res[20:24])
    except Exception:
        return None


def mod_net():
    now = time.time()
    if now - net_cache["t"] < 3 and net_cache["v"] is not None:
        val, col = net_cache["v"]
        return tile("REDE", val, col)
    iface = _default_iface()
    val, col = "off", RED
    if iface:
        ip = _iface_ip(iface)
        if ip:
            short = iface
            if len(short) > 6:
                short = short[:6]
            val, col = f"{short} {ip}", INK
    net_cache["t"] = now
    net_cache["v"] = (val, col)
    return tile("REDE", val, col)


def mod_bat():
    bats = sorted(glob.glob("/sys/class/power_supply/BAT*"))
    if not bats:
        return []
    try:
        with open(os.path.join(bats[0], "capacity")) as fh:
            pct = int(fh.read().strip())
        status = ""
        try:
            with open(os.path.join(bats[0], "status")) as fh:
                status = fh.read().strip()
        except Exception:
            pass
        col = INK
        if status in ("Charging", "Full"):
            col = GREEN
            label = f"BAT+"
        else:
            label = "BAT"
            if pct <= 15:
                col = RED
            elif pct <= 30:
                col = YELLOW
        return tile(label, f"{pct}%", col)
    except Exception:
        return []


def mod_clock():
    out = []
    out += tile("HORA", time.strftime("%H:%M"), INK, LABEL_HI, sep_w=4)
    out += tile("DATA", time.strftime("%a %d/%m").replace(".", ""), INK, LABEL_HI, sep_w=8)
    return out


MODULE_FUNCS = {
    "cpu": mod_cpu,
    "mem": mod_mem,
    "disk": mod_disk,
    "vol": mod_vol,
    "net": mod_net,
    "bat": mod_bat,
    "clock": mod_clock,
}


def build_blocks():
    blocks = []
    for w in get_workspaces():
        blocks.append(ws_block(w))
    if blocks:
        # pequeno respiro depois dos workspaces
        blocks[-1]["separator_block_width"] = 10
    mode = get_binding_state()
    if mode and mode != "default":
        blocks.append(block(f" MODO: {mode} ", color=YELLOW, bg="#521420",
                            borders=(YELLOW, YELLOW, "#e83838", "#e83838"), sep_w=10))
    for name in MODULES:
        fn = MODULE_FUNCS.get(name.strip())
        if fn:
            blocks.extend(fn())
    if not blocks:
        blocks.append(block(" Materia-UI ", color=LABEL, bg=BAR_BG))
    return blocks


def main():
    # cabeçalho do protocolo i3bar
    sys.stdout.write('{"version": 1, "click_events": false}\n[\n')
    sys.stdout.flush()
    while True:
        blocks = build_blocks()
        sys.stdout.write(json.dumps(blocks, ensure_ascii=False) + ",\n")
        sys.stdout.flush()
        time.sleep(REFRESH)


if __name__ == "__main__":
    try:
        main()
    except (BrokenPipeError, KeyboardInterrupt):
        pass
