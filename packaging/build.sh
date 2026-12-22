#!/usr/bin/env bash
# Builds dist/linux-gnome-aurora-theme_VERSION_all.deb
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
VERSION=$(python3 -c "import json;print(json.load(open('$ROOT/extension/metadata.json'))['version-name'])")
STAGE=$(mktemp -d); trap 'rm -rf "$STAGE"' EXIT
EXT="$STAGE/usr/share/gnome-shell/extensions/gnome-aurora-theme@jgu"
DOC="$STAGE/usr/share/doc/linux-gnome-aurora-theme"
mkdir -p "$EXT/lib" "$EXT/schemas" "$EXT/gtk" "$DOC" "$STAGE/DEBIAN" "$ROOT/dist"
glib-compile-schemas --strict "$ROOT/extension/schemas"
install -m644 "$ROOT"/extension/{metadata.json,extension.js,prefs.js} "$EXT/"
install -m644 "$ROOT"/extension/schemas/{*.xml,gschemas.compiled} "$EXT/schemas/"
install -m644 "$ROOT"/extension/gtk/*.css "$EXT/gtk/"
install -m644 "$ROOT"/extension/lib/*.js "$EXT/lib/"
install -m644 "$ROOT/README.md" "$DOC/"; install -m644 "$ROOT/LICENSE" "$DOC/copyright"
cat > "$STAGE/DEBIAN/control" <<CTL
Package: linux-gnome-aurora-theme
Version: $VERSION
Architecture: all
Maintainer: JGu
Section: gnome
Priority: optional
Depends: gnome-shell (>= 51~), gnome-shell (<< 52~)
Description: Aurora look for the whole GNOME Shell
 Blurred navy-violet (dark) or muted lavender (light) glass for the top bar,
 calendar, Quick Settings, menus, notifications, dialogs and the overview,
 and the same look inside GTK apps (Files, Calculator, Settings...).
 Turn it on in the Extensions app after logging in again.
CTL
chmod 755 "$STAGE" "$STAGE/DEBIAN"; find "$STAGE/usr" -type d -exec chmod 755 {} +
OUT="$ROOT/dist/linux-gnome-aurora-theme_${VERSION}_all.deb"
dpkg-deb --root-owner-group --build "$STAGE" "$OUT" >/dev/null; echo "$OUT"
