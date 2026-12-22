#!/usr/bin/env bash
# Builds dist/linux-gnome-aurora-theme_VERSION_all.deb
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
VERSION=$(python3 -c "import json;print(json.load(open('$ROOT/extension/metadata.json'))['version-name'])")
STAGE=$(mktemp -d); trap 'rm -rf "$STAGE"' EXIT
EXT="$STAGE/usr/share/gnome-shell/extensions/gnome-aurora-theme@jgu"
DOC="$STAGE/usr/share/doc/linux-gnome-aurora-theme"
mkdir -p "$EXT/lib" "$EXT/schemas" "$EXT/gtk" "$DOC" "$STAGE/DEBIAN" "$STAGE/usr/sbin" "$ROOT/dist"
glib-compile-schemas --strict "$ROOT/extension/schemas"
install -m644 "$ROOT"/extension/{metadata.json,extension.js,prefs.js} "$EXT/"
install -m644 "$ROOT"/extension/schemas/{*.xml,gschemas.compiled} "$EXT/schemas/"
install -m644 "$ROOT"/extension/gtk/*.css "$EXT/gtk/"
install -m644 "$ROOT"/extension/lib/*.js "$EXT/lib/"
install -m755 "$ROOT/packaging/gnome-aurora-theme-login" "$STAGE/usr/sbin/"
# Aurora-Light and Aurora-Dark in Tweaks' Shell theme list (User Themes): the extension sees the name and holds the Shell
# in that variant; the stylesheet itself is GNOME's own, for when the extension is off
for v in Light Dark; do
    mkdir -p "$STAGE/usr/share/themes/Aurora-$v/gnome-shell"
    printf '/* Aurora %s: the Aurora Theme extension draws the Shell; without it this is GNOME'"'"'s own look */\n@import url("resource:///org/gnome/shell/theme/gnome-shell-%s.css");\n' \
        "$v" "$(echo $v | tr A-Z a-z)" > "$STAGE/usr/share/themes/Aurora-$v/gnome-shell/gnome-shell.css"
    chmod 644 "$STAGE/usr/share/themes/Aurora-$v/gnome-shell/gnome-shell.css"
done
install -m644 "$ROOT/README.md" "$DOC/"; install -m644 "$ROOT/LICENSE" "$DOC/copyright"
# the Aurora wallpapers (made by tools/wallpapers/make_wallpapers.py and make_scenes.py): each light/dark pair is one entry in
# Settings > Appearance, which switches between the two with the system style
BG="$STAGE/usr/share/backgrounds/aurora-theme"; BGP="$STAGE/usr/share/gnome-background-properties"
mkdir -p "$BG" "$BGP"
install -m644 "$ROOT"/wallpapers/aurora-*-{light,dark}.jpg "$BG/"
{
    echo '<?xml version="1.0" encoding="UTF-8"?>'
    echo '<!DOCTYPE wallpapers SYSTEM "gnome-wp-list.dtd">'
    echo '<wallpapers>'
    for w in aurora:Aurora waves:"Aurora Waves" fjord:"Aurora Fjord" silk:"Aurora Silk" mist:"Aurora Mist" \
             dunes:"Aurora Dunes" ridges:"Aurora Ridges" tide:"Aurora Tide" slate:"Aurora Slate" pines:"Aurora Pines"; do
        [ -f "$BG/aurora-${w%%:*}-light.jpg" ] && [ -f "$BG/aurora-${w%%:*}-dark.jpg" ] || { echo "missing wallpaper ${w%%:*}" >&2; exit 1; }
        cat <<XML
  <wallpaper deleted="false">
    <name>${w#*:}</name>
    <filename>/usr/share/backgrounds/aurora-theme/aurora-${w%%:*}-light.jpg</filename>
    <filename-dark>/usr/share/backgrounds/aurora-theme/aurora-${w%%:*}-dark.jpg</filename-dark>
    <options>zoom</options>
    <shade_type>solid</shade_type>
    <pcolor>#1b1636</pcolor>
    <scolor>#ecebff</scolor>
  </wallpaper>
XML
    done
    echo '</wallpapers>'
} > "$BGP/aurora-theme.xml"
chmod 644 "$BGP/aurora-theme.xml"
# Aurora Waves as the default wallpaper: this only changes the default, so anyone who picked a wallpaper keeps it.
# Ubuntu sets its own in an ":ubuntu" section, which wins over a plain one, so both are here; the 50_ prefix comes
# after Ubuntu's 10_ file. glib's dpkg trigger recompiles the schemas on install and removal.
DEF_L="file:///usr/share/backgrounds/aurora-theme/aurora-waves-light.jpg"
DEF_D="file:///usr/share/backgrounds/aurora-theme/aurora-waves-dark.jpg"
[ -f "$BG/aurora-waves-light.jpg" ] && [ -f "$BG/aurora-waves-dark.jpg" ] || { echo "missing default wallpaper" >&2; exit 1; }
mkdir -p "$STAGE/usr/share/glib-2.0/schemas"
OVR="$STAGE/usr/share/glib-2.0/schemas/50_linux-gnome-aurora-theme.gschema.override"
for sec in "" ":ubuntu"; do
    printf "[org.gnome.desktop.background%s]\npicture-uri = '%s'\npicture-uri-dark = '%s'\n\n" "$sec" "$DEF_L" "$DEF_D"
    printf "[org.gnome.desktop.screensaver%s]\npicture-uri = '%s'\n\n" "$sec" "$DEF_L"
done > "$OVR"
chmod 644 "$OVR"
# the Aurora icon themes, built from icons/ (alias names come from the Papirus installed on the build machine)
# the full set (every Papirus app name) needs Papirus here: without it the long tail would be silently missing
[ -d /usr/share/icons/Papirus/64x64/apps ] || { echo "papirus-icon-theme is needed to build the icons" >&2; exit 1; }
python3 "$ROOT/icons/tools/build.py" --out "$STAGE/.icons" >/dev/null
names=$(find "$STAGE/.icons/Aurora-Icons-Dark/scalable" -name '*.svg' | wc -l)
[ "$names" -ge 9000 ] || { echo "only $names icon names built, expected the full set" >&2; exit 1; }
mkdir -p "$STAGE/usr/share/icons"
cp -a "$STAGE/.icons/Aurora-Icons-Dark" "$STAGE/.icons/Aurora-Icons-Light" "$STAGE/usr/share/icons/"
find "$STAGE/usr/share/icons" -type f -exec chmod 644 {} +
rm -rf "$STAGE/.icons"
cat > "$STAGE/DEBIAN/control" <<CTL
Package: linux-gnome-aurora-theme
Version: $VERSION
Architecture: all
Maintainer: JGu
Section: gnome
Priority: optional
Depends: gnome-shell (>= 51~), gnome-shell (<< 52~)
Recommends: papirus-icon-theme
Description: Aurora look for the whole GNOME Shell
 Blurred navy-violet (dark) or muted lavender (light) glass for the top bar,
 calendar, Quick Settings, menus, notifications, dialogs and the overview,
 and the same look inside GTK apps (Files, Calculator, Settings...), the lock
 screen and, when turned on with gnome-aurora-theme-login, the login screen.
 Also the Aurora icon themes (Aurora-Icons-Dark and Aurora-Icons-Light), which
 follow light and dark; icons not drawn yet come from Papirus.
 And ten Aurora wallpapers, each a light/dark pair, in Settings > Appearance.
 Turn it on in the Extensions app after logging in again.
CTL
# the folder where each person's session leaves the wallpaper and light/dark choice for the login screen: anyone may
# add their own files (sticky: nobody can touch another's), nobody can list it, the "gdm" user reads known names
cat > "$STAGE/DEBIAN/postinst" <<'SH'
#!/bin/sh
set -e
if [ "$1" = configure ]; then
    install -d -m 755 /var/lib/gnome-aurora-theme
    install -d -m 1733 /var/lib/gnome-aurora-theme/login
    for t in Aurora-Icons-Dark Aurora-Icons-Light; do
        gtk-update-icon-cache -q -f /usr/share/icons/$t 2>/dev/null || true
    done
    # the Aurora login screen comes on by itself, unless someone turned it off with "gnome-aurora-theme-login disable"
    /usr/sbin/gnome-aurora-theme-login auto || true
fi
SH
# removing the package also takes the login screen back to GNOME's own
cat > "$STAGE/DEBIAN/postrm" <<'SH'
#!/bin/sh
set -e
case "$1" in
remove|purge)
    if [ -f /usr/share/gdm/dconf/95-gnome-aurora-theme ]; then
        rm -f /usr/share/gdm/dconf/95-gnome-aurora-theme
        [ -x /usr/share/gdm/generate-config ] && /usr/share/gdm/generate-config || true
    fi
    for t in Aurora-Icons-Dark Aurora-Icons-Light; do      # the cache is made after unpacking, dpkg does not know it
        rm -f /usr/share/icons/$t/icon-theme.cache
        rmdir --ignore-fail-on-non-empty /usr/share/icons/$t 2>/dev/null || true
    done
    [ "$1" = purge ] && rm -rf /var/lib/gnome-aurora-theme
    ;;
esac
exit 0
SH
chmod 755 "$STAGE/DEBIAN/postinst" "$STAGE/DEBIAN/postrm"
chmod 755 "$STAGE" "$STAGE/DEBIAN"; find "$STAGE/usr" -type d -exec chmod 755 {} +
OUT="$ROOT/dist/linux-gnome-aurora-theme_${VERSION}_all.deb"
dpkg-deb --root-owner-group --build "$STAGE" "$OUT" >/dev/null; echo "$OUT"
