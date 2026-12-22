#!/usr/bin/env bash
# The login screen. Runs inside the private session of run.sh (SCRIPT=gdm).
# 1) a normal session must leave a copy of the wallpaper and the light/dark choice in AURORA_LOGIN_DIR;
# 2) a Shell in "gdm" mode must show the Aurora login screen from that copy.
# The password state is shown directly, without starting a login, so nothing is sent to the real GDM of this computer.
set -uo pipefail
OUT=$1; WALL=$2; UUID=gnome-aurora-theme@jgu
export LANGUAGE=pl LANG=pl_PL.UTF-8
export AURORA_LOGIN_DIR="$OUT/login" AURORA_LOGIN_USER=$(id -un) AURORA_LOGIN_UID=$(id -u)
mkdir -p "$AURORA_LOGIN_DIR"; chmod 1733 "$AURORA_LOGIN_DIR"
gsettings set org.gnome.shell enabled-extensions "['at-test-helper@jgu', '$UUID']"
gsettings set org.gnome.shell welcome-dialog-last-shown-version '999'
gsettings set org.gnome.desktop.interface color-scheme "${COLOR_SCHEME:-prefer-dark}"
gsettings set org.gnome.desktop.background picture-uri "file://$WALL"; gsettings set org.gnome.desktop.background picture-uri-dark "file://$WALL"
ev() { gdbus call --session -d org.jgu.AtTest -o /org/jgu/AtTest -m org.jgu.AtTest.Eval "$1" | sed -e "s/^('//" -e "s/',)$//"; }
shot() { sleep "${2:-1}"; gdbus call --session -d org.jgu.AtTest -o /org/jgu/AtTest -m org.jgu.AtTest.Screenshot "$OUT/shots/$1.png" >/dev/null; }
up() { for _ in $(seq 60); do gdbus introspect --session -d org.jgu.AtTest -o /org/jgu/AtTest >/dev/null 2>&1 && return 0; sleep 0.5; done; return 1; }

# 1) the user's session
gnome-shell --headless --virtual-monitor 1920x1080 > "$OUT/shell-user.log" 2>&1 & SH=$!
up; sleep 3
echo "shared: $(ls -l "$AURORA_LOGIN_DIR" | awk 'NR > 1 {print $1, $5, $9}' | tr '\n' ' ')"
echo "shared json: $(cat "$AURORA_LOGIN_DIR/$AURORA_LOGIN_USER.json")"
kill $SH; wait $SH 2>/dev/null; sleep 1

# 2) the login screen
gnome-shell --headless --virtual-monitor 1920x1080 --mode=gdm > "$OUT/shell.log" 2>&1 & SH=$!
trap 'kill $SH 2>/dev/null; wait 2>/dev/null' EXIT
up || { echo "gdm shell did not start"; tail -30 "$OUT/shell.log"; exit 1; }
sleep 4
# AccountsService gives this test session no users: put the tester in the list as GDM would
WAIT='await new Promise(r => GLib.timeout_add(0, 100, () => { r(); return false; }));'
ev "const d = Main.screenShield._dialog; const u = d._userManager.get_user('$AURORA_LOGIN_USER'); for (let i = 0; i < 30 && !u.is_loaded; i++) $WAIT d._userList.addUser(u); d._authPrompt.hide(); d._userSelectionBox.show(); d._notListedButton.show(); return 1" >/dev/null; sleep 1.5
D='const d = Main.screenShield?._dialog; const e = d?._auroraBackground?.get_children()[0]?.get_effect("blur");'
echo "gdm users: $(ev "$D return JSON.stringify({mode: Main.sessionMode.currentMode, dialog: d?.constructor.name, aurora: !!d?._aurora, users: d?._userList?._box?.get_n_children(), row: (() => { const it = d?._userList?._box?.get_child_at_index(0); if (!it) return null; const [x, y] = it.get_transformed_position(); return [Math.round(x + it.width / 2), Math.round(y), Math.round(it.height)]; })(), clock: d?._auroraClock?._auroraBox?.get_children().map(l => l.text), wallpaper: d?._auroraBackground?._auroraFile?.get_basename() ?? null, r: e?.radius, b: e?.brightness?.toFixed(2), date: Main.panel.statusArea.dateMenu?.container?.visible})")"
echo "gdm geometry: $(ev "$D const g = d._auroraBackground, c = d._auroraClock, w = g?.get_children()[0]; return JSON.stringify({group: g && [g.x, g.y, g.width, g.height, g.get_parent() === d.get_parent()], bg: w && [w.x, w.y, w.width, w.height, w.get_style(), String(w.get_theme_node().get_background_image()?.get_uri?.() ?? w.get_theme_node().get_background_image())], holder: c && [c.x, c.y, c.width, c.height], box: c && [c._auroraBox.x, c._auroraBox.y, c._auroraBox.height, c._auroraBox.get_style()], parent: d.get_parent()?.name, kids: d.get_parent()?.get_children().map(k => k.constructor.name + ':' + k.visible)})")"
shot 01-login-users
[ -n "${EXTRA:-}" ] && { echo "extra: $(ev "$D $EXTRA")"; shot 01b-extra 2; }
ev "$D const item = d._userList._box.get_child_at_index(0); d._authPrompt.setUser(item?.user ?? null); d._authPrompt._userWell?.get_child()?.showAvatar?.(); d._authPrompt.setQuestion('Hasło'); d._authPrompt.updateSensitivity({sensitive: true}); d._userSelectionBox.hide(); d._showPrompt(); d._authMenuButton?.updateVisibility?.({visible: true}); return 1" >/dev/null
sleep 1.5
echo "gdm prompt: $(ev "$D return JSON.stringify({prompt: d._authPrompt.visible, r: e?.radius, b: e?.brightness?.toFixed(2), y: Math.round(d._authPrompt.get_transformed_position()[1]), h: Math.round(d._authPrompt.height)})")"
shot 02-login-password
gnome-extensions disable $UUID; sleep 1.5
echo "gdm disabled: $(ev "$D return JSON.stringify({aurora: !!d?._aurora, clock: !!d?._auroraClock, horizontal: d?._userList?._box?.orientation, date: Main.panel.statusArea.dateMenu?.container?.visible})")"
shot 03-login-stock
ev "$D d._authPrompt.hide(); d._userSelectionBox.show(); return 1" >/dev/null
gnome-extensions enable $UUID; sleep 2
echo "gdm enabled again: $(ev "$D return JSON.stringify({aurora: !!d?._aurora, users: d?._userList?._box?.get_n_children()})")"
shot 04-login-again
grep -E 'Aurora Theme|JS ERROR' -A3 "$OUT/shell.log" "$OUT/shell-user.log" | head -20
