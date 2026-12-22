#!/usr/bin/env bash
# Opens applications with the theme on and takes pictures. Runs inside the private session of run.sh (SCRIPT=apps).
# PART: h the dock over bright windows; g old X11 tray icon across a light/dark switch; f lock screen (with a music player); e stacked notifications in the calendar; a Files + Calculator, b Settings + Text Editor, c GTK 3 apps, d settings window, blur off
set -uo pipefail
OUT=$1; WALL=$2; PART=${PART:-a}; UUID=gnome-aurora-theme@jgu
export LANGUAGE=pl LANG=pl_PL.UTF-8
mkdir -p "$XDG_CONFIG_HOME/gtk-4.0"; ln -s /usr/share/themes/Yaru/gtk-4.0/gtk.css "$XDG_CONFIG_HOME/gtk-4.0/gtk.css"       # as on the real desktop
D="$OUT/Dokumenty testowe"; mkdir -p "$D"/{Faktury,Muzyka,Projekty,Zdjęcia}; echo test > "$D/notatka.txt"; cp "$WALL" "$D/góry.jpg"
EXT="'at-test-helper@jgu', '$UUID'"; [ "$PART" = h ] && { dconf load /org/gnome/shell/extensions/dhruva/ < "$OUT/dhruva.ini"; EXT="'dhruva@narkagni', $EXT"; }
[ "$PART" = g ] && EXT="'ubuntu-appindicators@ubuntu.com', $EXT"
gsettings set org.gnome.shell enabled-extensions "[$EXT]"
gsettings set org.gnome.shell welcome-dialog-last-shown-version '999'
gsettings set org.gnome.desktop.interface gtk-theme Yaru-blue
gsettings set org.gnome.desktop.interface color-scheme "${COLOR_SCHEME:-prefer-dark}"
# DARK_VARIANT=black: the optional black dark mode of the theme
AT() { gsettings --schemadir "$XDG_DATA_HOME/gnome-shell/extensions/gnome-aurora-theme@jgu/schemas" "$1" org.gnome.shell.extensions.gnome-aurora-theme dark-variant ${2:+"$2"}; }
[ -n "${DARK_VARIANT:-}" ] && AT set "$DARK_VARIANT"
gsettings set org.gnome.desktop.screensaver picture-uri "file://$WALL"; gsettings set org.gnome.desktop.background picture-uri "file://$WALL"; gsettings set org.gnome.desktop.background picture-uri-dark "file://$WALL"
gnome-shell --headless --virtual-monitor 1920x1080 > "$OUT/shell.log" 2>&1 &
trap 'kill $(jobs -p) 2>/dev/null; wait 2>/dev/null' EXIT
for _ in $(seq 60); do gdbus introspect --session -d org.jgu.AtTest -o /org/jgu/AtTest >/dev/null 2>&1 && break; sleep 0.5; done
ev() { gdbus call --session -d org.jgu.AtTest -o /org/jgu/AtTest -m org.jgu.AtTest.Eval "$1" | sed -e "s/^('//" -e "s/',)$//"; }
shot() { sleep "${2:-1}"; gdbus call --session -d org.jgu.AtTest -o /org/jgu/AtTest -m org.jgu.AtTest.Screenshot "$OUT/shots/$1.png" >/dev/null; }
PTR='global._atPtr ??= global.stage.context.get_backend().get_default_seat().create_virtual_device(Clutter.InputDeviceType.POINTER_DEVICE); const d = global._atPtr; const t = GLib.get_monotonic_time();'
click() { ev "$PTR d.notify_absolute_motion(t, $1, $2); return 1" >/dev/null; sleep 0.2; ev "$PTR d.notify_button(t, $3, Clutter.ButtonState.PRESSED); return 1" >/dev/null; sleep 0.1; ev "$PTR d.notify_button(t, $3, Clutter.ButtonState.RELEASED); return 1" >/dev/null; }
place() { ev "const w = global.get_window_actors().map(a => a.meta_window).filter(w => w.get_title() && w.get_wm_class()?.toLowerCase().includes('$1'))[0]; w.move_resize_frame(true, $2, $3, $4, $5); w.activate(global.get_current_time()); return w.get_wm_class()"; }
ev "Main.overview.hide(); return 1" >/dev/null
export WAYLAND_DISPLAY=$(basename "$(ls "$XDG_RUNTIME_DIR"/wayland-[0-9] | head -1)")
echo "gtk.css: $(head -c 32 "$XDG_CONFIG_HOME/gtk-4.0/gtk.css"), gtk-theme: $(gsettings get org.gnome.desktop.interface gtk-theme)"
other=$([ "${COLOR_SCHEME:-prefer-dark}" = prefer-dark ] && echo prefer-light || echo prefer-dark)
case $PART in
a) nautilus --new-window "$D" >"$OUT/a1.log" 2>&1 & gnome-calculator >"$OUT/a2.log" 2>&1 & sleep 5
   place calculator 1300 200 400 640; place nautilus 160 140 1000 640; ev "$PTR d.notify_absolute_motion(t, 100, 1000); return 1" >/dev/null; click 430 230 1; shot 01-files-calc
   click 700 640 3; shot 02-files-menu; ev "$PTR d.notify_absolute_motion(t, 100, 1000); return 1" >/dev/null; click 100 1000 1; sleep 0.5
   click 480 300 3; shot 03-file-right-click; click 100 1000 1 ;;
b) gnome-text-editor "$D/notatka.txt" >"$OUT/b1.log" 2>&1 & gnome-control-center background >"$OUT/b2.log" 2>&1 & sleep 6
   place texteditor 1220 200 640 560; place settings 120 120 1040 760; shot 01-settings-editor
   click 1400 500 3; shot 02-editor-menu; click 100 1000 1 ;;
c) seahorse >"$OUT/c1.log" 2>&1 & nm-connection-editor >"$OUT/c2.log" 2>&1 & gnome-disks >"$OUT/c3.log" 2>&1 & sleep 5
   place seahorse 100 120 800 560; place nm-conn 1000 120 600 480; place disks 700 500 900 520; shot 01-gtk3 ;;
d) gnome-extensions prefs $UUID >"$OUT/d1.log" 2>&1 & nautilus --new-window "$D" >"$OUT/d2.log" 2>&1 & sleep 6
   place nautilus 100 140 1000 640; place extensions 1150 200 620 440; shot 01-prefs
   dconf write /org/gnome/shell/extensions/gnome-aurora-theme/blur false; sleep 1
   echo "blur off: blur actors $(ev 'return Main.layoutManager.uiGroup.get_children().filter(a => a.constructor.name.includes("Blur")).length'), gtk.css $(tail -1 "$XDG_CONFIG_HOME/gtk-4.0/gtk.css" | grep -o 'gtk-4[a-z-]*.css')"
   click 960 17 1; shot 02-blur-off
   echo "probe: $(ev 'let a = global.stage.get_actor_at_pos(Clutter.PickMode.ALL, 660, 614); const out = []; for (let i = 0; a && i < 4; i++, a = a.get_parent()) out.push(`${a.constructor.name}.${a.get_style_class_name?.() ?? ""}#${a.name ?? ""} bg=${a.get_theme_node?.().get_background_color().to_string()}`); return out.join(" < ")')"
   click 960 17 1
   dconf write /org/gnome/shell/extensions/gnome-aurora-theme/blur true; sleep 1
   gsettings set org.gnome.desktop.interface gtk-theme Yaru-red; sleep 1; echo "gtk-theme taken back: $(gsettings get org.gnome.desktop.interface gtk-theme), kept: $(cat "$XDG_CONFIG_HOME/gnome-aurora-theme/gtk-theme-before")" ;;
h) nautilus --new-window "$D" >"$OUT/h1.log" 2>&1 & gnome-text-editor "$D/notatka.txt" >"$OUT/h2.log" 2>&1 & sleep 6
   place nautilus 0 34 1920 1046 >/dev/null; place text-editor 500 500 1100 580 >/dev/null; sleep 1
   ev "$PTR d.notify_absolute_motion(t, 960, 1079); return 1" >/dev/null; shot 01-dock-hover 2
   echo "dock: $(dconf dump /org/gnome/shell/extensions/dhruva/ | grep -E 'tint-color|grid-icon|stroke-color' | tr '\n' ' ')"
   gsettings set org.gnome.desktop.interface color-scheme $other; sleep 2; ev "$PTR d.notify_absolute_motion(t, 961, 1079); return 1" >/dev/null; shot 02-dock-switched 2 ;;
g) python3 -c "from PIL import Image; Image.open('/usr/share/icons/hicolor/512x512/apps/linux-whazzapp.png').resize((64, 64)).save('$OUT/icon.png')" 2>/dev/null || cp /usr/share/icons/hicolor/48x48/apps/*.png "$OUT/icon.png"
   export DISPLAY=$(grep -oP "public X11 display \K:[0-9]+" "$OUT/shell.log" | head -1)
   export XAUTHORITY=$(ls -t "$XDG_RUNTIME_DIR"/.mutter-Xwaylandauth.* | head -1)
   GDK_BACKEND=x11 python3 "$(dirname "$0")/xembed-icon.py" "$OUT/icon.png" >"$OUT/g1.log" 2>&1 & sleep 6
   TI='const ic = Main.panel._rightBox.get_children().flatMap(c => [c, ...c.get_children()]).filter(a => a.constructor.name.includes("Tray")); '
   echo "tray before: $(ev "$TI return JSON.stringify({icons: ic.length, panel: Main.panel.get_theme_node().get_background_color().to_string()})")"; shot 01-tray
   gsettings set org.gnome.desktop.interface color-scheme $other; sleep 4
   echo "tray switched: $(ev "$TI return JSON.stringify({icons: ic.length, panel: Main.panel.get_theme_node().get_background_color().to_string()})")"; shot 02-tray-switched
   gsettings set org.gnome.desktop.interface color-scheme ${COLOR_SCHEME:-prefer-dark}; sleep 4; shot 03-tray-back
   gnome-extensions disable $UUID; sleep 3; shot 04-tray-off
   echo "tray off: $(ev "$TI return JSON.stringify({icons: ic.length, panel: Main.panel.get_theme_node().get_background_color().to_string()})")"
   gnome-extensions enable $UUID; sleep 2 ;;
e) for i in 1 2 3; do notify-send -a "Claude" "Tray Apps: bug $i" "0.0.$i frame fix built: awaiting your visual test"; sleep 0.4; done
   notify-send -a "Kalendarz" "Spotkanie" "Za 10 minut"; sleep 4; click 960 17 1; shot 01-stack 2
   echo "messages: $(ev 'return Main.panel.statusArea.dateMenu._messageList?.constructor.name ?? "?"')" ;;
f) python3 "$(dirname "$0")/fake-mpris.py" & notify-send -a "Kalendarz" "Spotkanie" "Za 15 minut"; notify-send -a "Poczta" "2 nowe wiadomości" "Od: zespół"; for a in Muzyka Wiadomości Telefon; do notify-send -a "$a" "Powiadomienie z $a" "Treść"; done; sleep 2
   WAKE='for (const l of [Main.screenShield._shortLightbox, Main.screenShield._longLightbox]) { l?.lightOff?.(); l?.hide?.(); } return 1'     # the test session blanks at once: wake it
   ev "Main.screenShield.lock(false); return 1" >/dev/null; sleep 1; ev "$WAKE" >/dev/null; sleep 5; ev "$WAKE" >/dev/null; shot 01-lock-clock
   LK='const d = Main.screenShield._dialog; const e = d?._backgroundGroup?.get_children()[0]?.get_effect("blur");'
   echo "lock clock: $(ev "$LK return JSON.stringify({room: d?._auroraRoom, locked: Main.sessionMode.isLocked, aurora: d?.has_style_class_name('aurora-lock'), top: !!d?._auroraTop, r: e?.radius, b: e?.brightness?.toFixed(2), panelBlurs: Main.layoutManager.uiGroup.get_children().filter(a => a.name === 'aurora-theme-blur' && a.visible).length})")"
   ev "Main.screenShield._dialog._showPrompt(); return 1" >/dev/null; sleep 1.5; ev "$WAKE" >/dev/null; shot 02-lock-password
   echo "lock prompt: $(ev "$LK return JSON.stringify({room: d._auroraRoom, r: e?.radius, b: e?.brightness?.toFixed(2), entry: !!d._authPrompt?._entry})")"
   gsettings set org.gnome.desktop.interface color-scheme $other; sleep 2; ev "$WAKE" >/dev/null; shot 03-lock-switched
   gnome-extensions disable $UUID; sleep 1; ev "$WAKE" >/dev/null; shot 04-locked-disabled
   echo "disabled while locked: $(ev "$LK return JSON.stringify({aurora: d?.has_style_class_name('aurora-lock'), top: !!d?._auroraTop, timeIn: d?._clock?._time?.get_parent() === d?._clock, r: e?.radius})")"
   gnome-extensions enable $UUID; sleep 1.5
   echo "enabled while locked: $(ev "$LK return JSON.stringify({aurora: d?.has_style_class_name('aurora-lock'), top: !!d?._auroraTop})")"
   ev "Main.screenShield.deactivate(false); return 1" >/dev/null; sleep 2
   echo "unlocked: $(ev 'return JSON.stringify({locked: Main.sessionMode.isLocked, dialog: !!Main.screenShield._dialog})')"
   gsettings set org.gnome.desktop.interface color-scheme ${COLOR_SCHEME:-prefer-dark}; click 960 17 1; shot 05-after-unlock; click 960 17 1
   ev "Main.screenShield.lock(false); return 1" >/dev/null; sleep 2; echo "locked again: $(ev "$LK return JSON.stringify({aurora: d?.has_style_class_name('aurora-lock')})")"; ev "Main.screenShield.deactivate(false); return 1" >/dev/null; sleep 1 ;;
esac
gsettings set org.gnome.desktop.interface color-scheme $other; shot 08-switched-live 2
ev "Main.sessionMode.currentMode; return 1" >/dev/null
gnome-extensions disable $UUID; sleep 1
echo "after disable: $(readlink "$XDG_CONFIG_HOME/gtk-4.0/gtk.css"), $(gsettings get org.gnome.desktop.interface gtk-theme), left: $(ls "$XDG_CONFIG_HOME/gnome-aurora-theme" | tr '\n' ' ')"
grep -hE 'Theme pars|CSS|css:' "$OUT"/*.log | sort | uniq -c | sort -rn | head -12 | cut -c1-220; grep -E 'Aurora Theme|JS ERROR' -A3 "$OUT/shell.log" | head
