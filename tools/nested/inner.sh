#!/usr/bin/env bash
# Opens every surface of the Shell and takes a picture of it. Runs inside the private session of run.sh.
set -uo pipefail
OUT=$1; WALL=$2; PART=${PART:-a}
DHRUVA=dhruva@narkagni
export LANGUAGE=pl LANG=pl_PL.UTF-8
UUID=gnome-aurora-theme@jgu
gsettings set org.gnome.shell disable-user-extensions false
gsettings set org.gnome.shell welcome-dialog-last-shown-version '999'
gsettings set org.gnome.shell enabled-extensions "['at-test-helper@jgu', '$UUID', 'user-theme@gnome-shell-extensions.gcampax.github.com', '$DHRUVA']"
[ -n "${NO_THEME:-}" ] && gsettings set org.gnome.shell enabled-extensions "['at-test-helper@jgu']"
[ -f "$OUT/dhruva.ini" ] && dconf load /org/gnome/shell/extensions/dhruva/ < "$OUT/dhruva.ini"
gsettings set org.gnome.desktop.interface color-scheme "${COLOR_SCHEME:-prefer-dark}"
# DARK_VARIANT=black: the optional black dark mode of the theme
AT() { gsettings --schemadir "$XDG_DATA_HOME/gnome-shell/extensions/gnome-aurora-theme@jgu/schemas" "$1" org.gnome.shell.extensions.gnome-aurora-theme dark-variant ${2:+"$2"}; }
[ -n "${DARK_VARIANT:-}" ] && AT set "$DARK_VARIANT"
gsettings set org.gnome.desktop.background picture-uri "file://$WALL"
gsettings set org.gnome.desktop.background picture-uri-dark "file://$WALL"
gnome-shell --headless --virtual-monitor 1920x1080 > "$OUT/shell.log" 2>&1 &
SHELL_PID=$!
cleanup() { kill $(jobs -p) 2>/dev/null; wait 2>/dev/null; }; trap cleanup EXIT
for _ in $(seq 60); do gdbus introspect --session -d org.jgu.AtTest -o /org/jgu/AtTest >/dev/null 2>&1 && break; sleep 0.5; done
ev() { gdbus call --session -d org.jgu.AtTest -o /org/jgu/AtTest -m org.jgu.AtTest.Eval "$1" | sed -e "s/^('//" -e "s/',)$//"; }
shot() { sleep "${2:-1}"; gdbus call --session -d org.jgu.AtTest -o /org/jgu/AtTest -m org.jgu.AtTest.Screenshot "$OUT/shots/$1.png" >/dev/null; echo "shot $1"; }
Q='const qs = Main.panel.statusArea.quickSettings; const dm = Main.panel.statusArea.dateMenu;'
UI='const imp = n => import(`resource:///org/gnome/shell/ui/${n}.js`);'
PTR='global._atPtr ??= global.stage.context.get_backend().get_default_seat().create_virtual_device(Clutter.InputDeviceType.POINTER_DEVICE); const d = global._atPtr; const t = GLib.get_monotonic_time();'
rclick() { ev "$PTR d.notify_absolute_motion(t, $1, $2); return 1" >/dev/null; sleep 0.3; ev "$PTR d.notify_button(t, 3, Clutter.ButtonState.PRESSED); return 1" >/dev/null; sleep 0.1; ev "$PTR d.notify_button(t, 3, Clutter.ButtonState.RELEASED); return 1" >/dev/null; }
sleep 1; ev "Main.overview.hide(); return 1" >/dev/null; sleep 2
echo "theme: $(ev "const e = Main.extensionManager.lookup('$UUID'); return [e?.state, e?.error ? String(e.error) : null, Main.getThemeStylesheet()?.get_path()]")"
[ -n "${EXTRA_BEFORE:-}" ] && ev "$EXTRA_BEFORE"
WAYLAND_DISPLAY=$(basename "$(ls "$XDG_RUNTIME_DIR"/wayland-[0-9] | head -1)"); export WAYLAND_DISPLAY
gnome-calculator >/dev/null 2>&1 & gnome-text-editor >/dev/null 2>&1 & sleep 4
shot 01-desktop
if [ "$PART" = a ]; then
ev "$Q dm.menu.open(); return 1" >/dev/null;                                shot 02-calendar
ev "const {Source, Notification} = await import('resource:///org/gnome/shell/ui/messageTray.js'); const s = new Source({title: 'Poczta', iconName: 'mail-unread-symbolic'}); Main.messageTray.add(s); const n = new Notification({source: s, title: 'Nowa wiadomość', body: 'Podgląd powiadomienia w stylu Aurora', urgency: 1}); n.addAction('Otwórz', () => {}); n.addAction('Później', () => {}); s.addNotification(n); return 1" >/dev/null
shot 03-calendar-notification
ev "$Q dm.menu.close(); return 1" >/dev/null; sleep 1
ev "const {Source, Notification, Urgency} = await import('resource:///org/gnome/shell/ui/messageTray.js'); const s = new Source({title: 'Kalendarz', iconName: 'x-office-calendar-symbolic'}); Main.messageTray.add(s); const n = new Notification({source: s, title: 'Spotkanie za 10 minut', body: 'Podgląd banera w stylu Aurora', urgency: Urgency.CRITICAL}); n.addAction('Otwórz', () => {}); s.addNotification(n); globalThis.atN = n; return 1" >/dev/null
shot 04-banner 2; ev "globalThis.atN.destroy(); return 1" >/dev/null; sleep 1
ev "$Q qs.menu.open(); return 1" >/dev/null;                                 shot 05-quick-settings
echo "submenu: $(ev "$Q const i = qs.menu._grid.get_children().filter(c => c.visible && c.menu && c._menuButton?.visible !== false && c.menuEnabled !== false); const t = i.find(c => c.constructor.name.includes('Dark') || c.constructor.name.includes('Power')) ?? i[0]; t?.menu.open(); return i.map(c => c.constructor.name)")"
shot 06-quick-settings-submenu; ev "$Q qs.menu.close(); return 1" >/dev/null; sleep 1
rclick 300 760;                                                              shot 07-desktop-right-click
ev "$PTR d.notify_absolute_motion(t, 360, 800); return 1" >/dev/null;        shot 08-desktop-right-click-hover
ev "Main.layoutManager._bgManagers[0].backgroundActor._backgroundMenu.close(); return 1" >/dev/null; sleep 1
echo "window menu: $(ev "const w = global.get_window_actors().map(a => a.meta_window).find(w => w.get_title()); w.activate(global.get_current_time()); const r = w.get_frame_rect(); Main.wm._windowMenuManager.showWindowMenuForWindow(w, 0, {x: r.x + 60, y: r.y + 20, width: 1, height: 1}); return w.get_title()")"
shot 09-window-menu; ev "Main.wm._windowMenuManager._manager.activeMenu?.close(); return 1" >/dev/null; sleep 1
other=$([ "${COLOR_SCHEME:-prefer-dark}" = prefer-dark ] && echo prefer-light || echo prefer-dark)
ev "$Q dm.menu.open(); return 1" >/dev/null; sleep 0.5
gsettings set org.gnome.desktop.interface color-scheme $other;               shot 22-switched-live 1.2
for i in 1 2 3 4 5 6; do gsettings set org.gnome.desktop.interface color-scheme prefer-light; sleep 0.15; gsettings set org.gnome.desktop.interface color-scheme prefer-dark; sleep 0.15; done
gsettings set org.gnome.desktop.interface color-scheme "${COLOR_SCHEME:-prefer-dark}"; shot 23-switched-back 1.2
if [ -n "${DARK_VARIANT:-}" ]; then      # the dark variant switched live, with the calendar open
    AT set violet; shot 24-variant-violet-live 1.2; AT set "$DARK_VARIANT"; shot 25-variant-back-live 1.2; fi
echo "after 12 quick switches: $(ev "return [Main.getThemeStylesheet().get_basename(), Main.layoutManager.uiGroup.get_children().filter(c => c.name === 'aurora-theme-blur').length]")"
else
ev "Main.osdWindowManager.showAll(Gio.ThemedIcon.new('audio-volume-high-symbolic'), 'Głośniki', 0.6, 1); return 1" >/dev/null; shot 10-osd 0.6; sleep 2
ev "$UI const {AppSwitcherPopup} = await imp('altTab'); const p = new AppSwitcherPopup(); globalThis.atP = p; p.show(false, 'switch-applications', 0); p.visible = true; p.opacity = 255; return 1"; shot 11-alt-tab 0.6
ev "globalThis.atP?.destroy(); return 1" >/dev/null; sleep 1
ev "$UI const w = await imp('workspaceSwitcherPopup'); const p = new w.WorkspaceSwitcherPopup(); p.display(0); return 1" >/dev/null; shot 12-workspace 0.4; sleep 1
ev "Main.openRunDialog(); return 1" >/dev/null;                              shot 13-run-dialog
ev "Main.runDialog.close(); return 1" >/dev/null; sleep 1
ev "Main.screenshotUI.open(); return 1" >/dev/null;                          shot 15-screenshot-ui 2; ev "Main.screenshotUI.close(true); return 1" >/dev/null; sleep 1
ev "Main.overview.show(); return 1" >/dev/null;                              shot 16-overview 2
ev "$Q qs.menu.open(); return 1" >/dev/null;                                 shot 17-overview-quick-settings; ev "$Q qs.menu.close(); return 1" >/dev/null
ev "Main.overview.searchEntry.text = 'ust'; return 1" >/dev/null;            shot 18-search 3; ev "Main.overview.searchEntry.text = ''; return 1" >/dev/null; sleep 1
ev "Main.overview._overview.controls._stateAdjustment.value = 2; return 1" >/dev/null;                         shot 19-apps 2
ev "const a = Main.overview._overview.controls.appDisplay._orderedItems.find(i => i.app); a.popupMenu(); globalThis.atA = a; return 1" >/dev/null; shot 20-app-right-click
ev "globalThis.atA._menu.close(); Main.overview.hide(); return 1" >/dev/null; sleep 1
echo "dock menu: $(ev "const find = (a, f) => f(a) ? a : a.get_children().reduce((r, c) => r ?? find(c, f), null); const b = find(Main.layoutManager.uiGroup, a => a.app && a.mapped && a.get_transformed_position()[1] > 900); if (!b) return 'no dock'; const [x, y] = b.get_transformed_position(); return [x + b.width / 2, y + b.height / 2].map(Math.round)")"
rclick ${DOCK_X:-960} 1040;                                                 shot 21-dock-right-click 1.5
ev "$PTR d.notify_absolute_motion(t, 200, 300); d.notify_button(t, 1, Clutter.ButtonState.PRESSED); d.notify_button(t, 1, Clutter.ButtonState.RELEASED); return 1" >/dev/null; sleep 0.5
[ -n "${EXTRA:-}" ] && { echo "extra: $(ev "$EXTRA")"; shot 21-extra 2; }
CPU0=$(awk '{print $14+$15}' /proc/$SHELL_PID/stat); sleep 5; echo "idle CPU ticks in 5 s: $(( $(awk '{print $14+$15}' /proc/$SHELL_PID/stat) - CPU0 ))"
echo "blurs alive: $(ev "return Main.layoutManager.uiGroup.get_children().filter(c => c.name === 'aurora-theme-blur').map(c => c.visible)")"
dconf dump /org/gnome/shell/extensions/dhruva/ | grep -E "tint|bright|stroke" | tr "\n" " "; echo
gnome-extensions disable $UUID;                                              shot 30-disabled 2
echo "after disable: $(ev "return [Main.getThemeStylesheet()?.get_path() ?? null, Main.layoutManager.uiGroup.get_children().filter(c => c.name === 'aurora-theme-blur').length]")"
cmp <(sort "$OUT/dhruva.ini") <(dconf dump /org/gnome/shell/extensions/dhruva/ | sort) && echo "dock settings restored exactly"
gnome-extensions enable $UUID;                                               shot 31-enabled-again 2
ev "$UI const {EndSessionDialog} = await imp('endSessionDialog'); const m = Main.endSessionDialog ?? null; const d = m ?? new EndSessionDialog(); globalThis.atD = d; d.OpenAsync([1, 0, 60, []], {return_value() {}, return_dbus_error() {}}); return 1"; shot 14-end-session 3
fi
grep -nE 'JS ERROR|Aurora Theme|CRITICAL|shader|Failed to parse|st-theme' "$OUT/shell.log" | sed -E 's/^[0-9]+://; s/[0-9]{2}:[0-9:.]+//' | sort | uniq -c | sort -rn | cut -c1-260 | head -14
