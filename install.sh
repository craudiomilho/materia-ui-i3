#!/usr/bin/env bash
# Instala os arquivos do tema Materia-UI para i3wm (sem alterar o config do i3).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
CONFIG="${XDG_CONFIG_HOME:-$HOME/.config}"
DEST="$CONFIG/i3/materia-ui"

echo "==> Instalando arquivos do Materia-UI para i3 em $DEST"
mkdir -p "$DEST/status" "$DEST/rofi" "$DATA/rofi/themes" "$DATA/fonts/Materia-UI"

# arquivos do tema
cp -f "$ROOT/theme/materia-ui.conf" "$DEST/materia-ui.conf"
cp -f "$ROOT/theme/Xresources" "$DEST/Xresources"
cp -f "$ROOT/theme/status/materia-status.py" "$DEST/status/materia-status.py"
cp -f "$ROOT/theme/dmenu-materia.sh" "$DEST/dmenu-materia"
cp -f "$ROOT/theme/lock-materia.sh" "$DEST/lock-materia.sh"
cp -f "$ROOT/theme/rofi/materia-ui.rasi" "$DEST/rofi/materia-ui.rasi"
cp -f "$ROOT/assets/wallpaper.png" "$DEST/wallpaper.png"
cp -f "$ROOT/assets/lock.png" "$DEST/lock.png"
chmod +x "$DEST/status/materia-status.py" "$DEST/dmenu-materia" "$DEST/lock-materia.sh"

# tema do rofi (busca por nome: rofi -theme materia-ui)
cp -f "$ROOT/theme/rofi/materia-ui.rasi" "$DATA/rofi/themes/materia-ui.rasi"

# fontes
cp -f "$ROOT/assets/fonts/Reactor7.ttf" "$ROOT/assets/fonts/Silkscreen-Bold.ttf" \
      "$ROOT/assets/fonts/Reactor7-LICENSE.txt" "$ROOT/assets/fonts/OFL.txt" \
      "$DATA/fonts/Materia-UI/"
if command -v fc-cache >/dev/null 2>&1; then
    fc-cache -f "$DATA/fonts/Materia-UI" >/dev/null 2>&1 || true
fi

echo "Arquivos instalados:"
echo "  $DEST/"
echo "  $DATA/rofi/themes/materia-ui.rasi"
echo "  $DATA/fonts/Materia-UI/"
echo
echo "Para aplicar no seu ~/.config/i3/config (com backup automático):"
echo "  $ROOT/apply.sh"
