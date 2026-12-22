#!/usr/bin/env bash
# Install the Aurora icon themes for this user only (~/.local/share/icons). No sudo.
#   tools/install.sh              build and copy both themes
#   tools/install.sh --uninstall  remove them again
# Neither changes the active icon theme; that is a separate, deliberate step.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="${XDG_DATA_HOME:-$HOME/.local/share}/icons"
THEMES=(Aurora-Icons-Dark Aurora-Icons-Light)

if [[ "${1:-}" == "--uninstall" ]]; then
    for t in "${THEMES[@]}"; do
        if [[ -f "$DEST/$t/index.theme" ]]; then
            rm -rf -- "${DEST:?}/$t"
            echo "removed $DEST/$t"
        fi
    done
    exit 0
fi

python3 "$ROOT/tools/build.py"
mkdir -p "$DEST"
for t in "${THEMES[@]}"; do
    # Build the new copy beside the old one and swap them in one rename: GNOME Shell must never
    # look into a half-copied theme, or it remembers icons as missing until the theme is reloaded.
    tmp="$DEST/.$t.new"
    rm -rf -- "$tmp"
    cp -a "$ROOT/build/$t" "$tmp"              # -a keeps the alias symlinks as links
    gtk-update-icon-cache -q -f -t "$tmp" 2>/dev/null || true
    if [[ -d "$DEST/$t" ]]; then
        mv -T --exchange "$tmp" "$DEST/$t" 2>/dev/null || { rm -rf -- "${DEST:?}/$t"; mv -T "$tmp" "$DEST/$t"; }
        rm -rf -- "$tmp"
    else
        mv -T "$tmp" "$DEST/$t"
    fi
    touch "$DEST/$t"                           # tells running apps and the Shell to look again
    echo "installed $DEST/$t ($(find "$DEST/$t/scalable/apps" -name '*.svg' | wc -l) names)"
done
