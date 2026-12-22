# Aurora Theme for GNOME Shell

The Aurora look of the JGu Linux Apps series for the whole GNOME Shell on Ubuntu: blurred navy-violet glass in dark
mode, muted lavender glass in light mode.

- Top bar, calendar and notifications, Quick Settings, all right-click menus of the Shell, notification banners,
  volume and brightness pop-ups, Alt+Tab, dialogs, the screenshot tool, search and the app grid
- Follows the system light/dark setting live, also with a menu open
- Matches the [Dhruva](https://github.com/narkagni/dhruva) dock and its menus when it is in use
- GTK 4 / libadwaita apps (Files, Calculator, Settings, Text Editor…) get the same glass, with a real blur of what
  is behind the window, and their right-click menus too; selected rows are a soft navy
- Settings (Extensions app → Aurora Theme): blur on or off (on by default) and the look in apps on or off
- Lock screen in the same style: a large clock at the top, notifications under it, the user and the password field at
  the bottom; the wallpaper is smoked behind the clock and blurred behind the password field (only the look changes:
  unlocking stays the Shell's own, and any error brings back the stock lock screen)
- Old X11 tray icons (shown by the AppIndicator extension) get the panel's real colour behind them, also after a
  light/dark switch
- Not changed: the login screen (GDM); older GTK 3 apps get the colours only partly (libhandy apps such as
  Disks keep their own)

Requires GNOME Shell 51 (Ubuntu 26.10).

## Install

    sudo apt install ./linux-gnome-aurora-theme_0.3.2_all.deb

Log out and in, then turn on **Aurora Theme** in the Extensions app.

## Go back

Turn **Aurora Theme** off: the previous look returns at once, the dock's colours and the apps' theme too. Do this before removing the
package. If the desktop does not respond, press Ctrl+Alt+F3, log in and run
`gnome-extensions disable gnome-aurora-theme@jgu`.

## How it works

The extension reads the stylesheet of the installed Shell theme (Yaru), changes only its colours and adds the glass
surfaces on top, so no Shell file is replaced. The result is kept in `~/.cache/gnome-aurora-theme`. The dock's own
colours are saved in `~/.config/gnome-aurora-theme` before they are changed.

For apps, `~/.config/gtk-4.0/gtk.css` is moved aside to `~/.config/gnome-aurora-theme/` and replaced by a short file
that imports the stylesheets of the extension; GTK 3 apps get the `Aurora` / `Aurora-dark` theme, made in
`~/.local/share/themes` from the installed Yaru. Both are put back when the extension is turned off.

## Development

`tools/nested/run.sh OUTDIR WALLPAPER` opens every surface in an isolated headless GNOME Shell and takes screenshots
(`PART=a|b`, `COLOR_SCHEME=prefer-light`). `packaging/build.sh` builds the package into `dist/`.
