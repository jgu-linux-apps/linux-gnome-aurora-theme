#!/usr/bin/env bash
# Tests the theme in a headless GNOME Shell that cannot touch the real session: own D-Bus bus, own config/data/cache
# dirs (so GSettings too), and a memory-capped scope, started only with >= 4 GB available.
# Usage: tools/nested/run.sh OUTDIR WALLPAPER     (COLOR_SCHEME=prefer-light for the light look, PART=a|b, NO_THEME=1 for a
# SCRIPT=apps for applications, PART=a|b|c)
# baseline without the theme). Shots: OUTDIR/shots.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HERE/../.." && pwd)
OUT=${1:?output dir}; WALL=$(realpath "${2:?wallpaper}")
AVAIL_KB=$(awk '/MemAvailable/ {print $2}' /proc/meminfo)
if [ "$AVAIL_KB" -lt $((4 * 1024 * 1024)) ]; then echo "Only $((AVAIL_KB / 1024)) MB available, need 4096." >&2; exit 2; fi
[ -e "$OUT" ] && { echo "$OUT exists, give a new folder" >&2; exit 2; }
mkdir -p "$OUT"/{config,data/gnome-shell/extensions,cache,state,shots}; OUT=$(cd "$OUT" && pwd)
RUNTIME=$(mktemp -d "/run/user/$(id -u)/at-test.XXXXXX"); chmod 700 "$RUNTIME"
cp -r "$HERE/at-test-helper@jgu" "$OUT/data/gnome-shell/extensions/"
cp -r "$ROOT/extension" "$OUT/data/gnome-shell/extensions/gnome-aurora-theme@jgu"
UT="$HOME/.local/share/gnome-shell/extensions/user-theme@gnome-shell-extensions.gcampax.github.com"
[ -d "$UT" ] && cp -r "$UT" "$OUT/data/gnome-shell/extensions/"
DH="$HOME/.local/share/gnome-shell/extensions/dhruva@narkagni"      # the dock in use here, with its real settings
if [ -d "$DH" ]; then cp -r "$DH" "$OUT/data/gnome-shell/extensions/"; dconf dump /org/gnome/shell/extensions/dhruva/ > "$OUT/dhruva.ini"; fi
trap 'for _ in 1 2 3 4 5; do rm -rf "$RUNTIME" 2>/dev/null && break; sleep 1; done' EXIT
systemd-run --user --scope --quiet -p MemoryMax=2G -p MemorySwapMax=0 \
    env -u WAYLAND_DISPLAY -u DISPLAY XDG_CONFIG_HOME="$OUT/config" XDG_DATA_HOME="$OUT/data" XDG_CACHE_HOME="$OUT/cache" \
    XDG_STATE_HOME="$OUT/state" XDG_RUNTIME_DIR="$RUNTIME" dbus-run-session -- bash "$HERE/${SCRIPT:-inner}.sh" "$OUT" "$WALL"
