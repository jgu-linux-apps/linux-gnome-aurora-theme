#!/usr/bin/env bash
# Plays the Aurora boot splash in a window on the running desktop, without rebooting and without selecting it:
# the splash itself, a message, then a passphrase prompt (type anything and press Enter). It ends by itself after 45 s.
# Needs the package installed (the theme files) and plymouth-x11 (the window renderer). Run it with sudo (sudo -E with classic sudo) so the
# window can open on your desktop:   sudo tools/boot/test_plymouth.sh
set -uo pipefail
[ "$(id -u)" -eq 0 ] || { echo "Run it with: sudo -E $0" >&2; exit 1; }
[ -f /usr/share/plymouth/themes/aurora/aurora.plymouth ] || { echo "Install linux-gnome-aurora-theme first." >&2; exit 1; }
ls /usr/lib/*/plymouth/renderers/x11.so >/dev/null 2>&1 || { echo "Install plymouth-x11 first: sudo apt install plymouth-x11" >&2; exit 1; }
[ -n "${DISPLAY:-}" ] || { echo "No DISPLAY: run it with sudo -E from a terminal on the desktop." >&2; exit 1; }
if pgrep -x plymouthd >/dev/null; then echo "plymouthd is already running; not touching it." >&2; exit 1; fi
LOG=$(mktemp /tmp/aurora-plymouth.XXXXXX.log)
plymouthd --no-daemon --debug --debug-file="$LOG" --tty=/dev/tty \
    --kernel-command-line="quiet splash plymouth.splash=aurora" 2>>"$LOG" &
PID=$!
# the splash owns the keyboard like at boot (Esc and Ctrl+C do nothing there): a watchdog ends it after 45 s whatever
# happens, and the terminal is put back to normal afterwards
( sleep 45; kill $PID 2>/dev/null ) &
DOG=$!
trap 'plymouth quit 2>/dev/null; sleep 0.5; kill $PID $DOG 2>/dev/null; wait $PID 2>/dev/null; stty sane 2>/dev/null' EXIT
sleep 1
plymouth show-splash
echo "Splash: 8 s of the aurora and the dots"; sleep 8
plymouth display-message --text="Sprawdzanie dysku… (test)"
echo "Message at the bottom: 4 s"; sleep 4
plymouth hide-message --text="Sprawdzanie dysku… (test)"
echo "Passphrase prompt: type anything and press Enter (it ends by itself after 15 s)"
timeout 15 plymouth ask-for-password --prompt="Hasło do dysku (test)" --number-of-tries=1 >/dev/null
echo "Back to the splash: 4 s"; sleep 4
plymouth quit; sleep 0.5
grep -q "Trying override splash at '/usr/share/plymouth/themes/aurora" "$LOG" \
    && echo "Theme loaded: Aurora" || echo "WARNING: Aurora was not loaded, see $LOG"
echo "Script errors in the log ($LOG):"
grep -iE "script|error|parse|could not" "$LOG" | grep -viE "loading plugin|debug" | head -20 || echo "  none"
