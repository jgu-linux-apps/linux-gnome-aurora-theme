# Aurora Theme for GNOME Shell

The Aurora look of the JGu Linux Apps series for the whole GNOME Shell on Ubuntu: blurred navy-violet glass in dark
mode (or near-black glass, as an option), muted lavender glass in light mode.

- Top bar, calendar and notifications, Quick Settings, all right-click menus of the Shell, notification banners,
  volume and brightness pop-ups, Alt+Tab, dialogs, the screenshot tool, search and the app grid
- Follows the system light/dark setting live, also with a menu open
- Matches the [Dhruva](https://github.com/narkagni/dhruva) dock and its menus when it is in use
- GTK 4 / libadwaita apps (Files, Calculator, Settings, Text Editor…) get the same glass, with a real blur of what
  is behind the window, and their right-click menus too; selected rows are a soft navy
- Settings (Extensions app → Aurora Theme): blur, the look in apps and the Aurora icons, each on or off (all on by default),
  and the dark style: violet (the default) or near black
- Lock screen in the same style: a large clock at the top, notifications under it, the user and the password field at
  the bottom; the wallpaper is smoked behind the clock and blurred behind the password field (only the look changes:
  unlocking stays the Shell's own, and any error brings back the stock lock screen)
- Old X11 tray icons (shown by the AppIndicator extension) get the panel's real colour behind them, also after a
  light/dark switch
- Login screen (GDM) in the same style, when turned on (see below): a large clock, the users in a row at the bottom,
  your wallpaper smoked behind them and blurred behind the password field
- Aurora icons (Aurora-Icons-Dark and Aurora-Icons-Light, in the package): app, folder, device and file type icons
  without rims, switched together with light/dark; icons not drawn yet come from Papirus (see `icons/`)
- Eleven Aurora wallpapers (three in the theme's violet, three quiet neutral scenes, five real photographs: auroras,
  snow-lit fjords), each a light and a dark version, in Settings →
  Appearance; the picture switches together with light/dark (see below)
- Aurora boot splash, when turned on (see below): aurora curtains over a night sky, the Aurora mark and pulsing dots
  instead of the maker's logo and the spinner, with Ubuntu's logo kept at the bottom (a link to the system's own
  file); a glass field if the disk asks for a passphrase
- Not changed: older GTK 3 apps get the colours only partly (libhandy apps such as
  Disks keep their own)

Requires GNOME Shell 51 (Ubuntu 26.10).

## Install

    sudo apt install ./linux-gnome-aurora-theme_0.5.14_all.deb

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

The icon theme is set to Aurora-Icons-Dark or -Light to match the mode; the one chosen before is kept in
`~/.config/gnome-aurora-theme/icon-theme-before` and comes back when the extension or the icons switch is turned off.
Picking another icon theme yourself turns the switch off and keeps your choice.

## Wallpapers

Eleven wallpapers, 3840×2160. Three are drawn from code in the theme's colours: Aurora, Aurora Waves and Aurora Fjord.
Three are quiet, desaturated scenes drawn from code, on which the violet glass stands out instead of blending in, each
one place by day (light) and by moonlight (dark): Aurora Dunes, Aurora Ridges and Aurora Tide. Five are real
photographs from Wikimedia Commons in greens, golds and blues (never violet), each graded into a light and a dark
version of the same place, with the light one's brightness capped so it does not glare: Aurora Hebgen Lake, Aurora
Bear Lake and Aurora Abisko (northern lights; by night for dark, a soft hazy dawn for light), Aurora Øksfjord (low
sun over a fjord; turned into a cool night for dark) and Aurora Brofjord (moon over a fjord at blue hour). They are
installed in
`/usr/share/backgrounds/aurora-theme` and listed in Settings → Appearance; each entry holds a light and a dark
picture and GNOME shows the one that matches the system style. Aurora Waves is the default wallpaper (a gsettings
override, `50_linux-gnome-aurora-theme.gschema.override`): it shows for anyone who has not picked a wallpaper yet,
and a wallpaper you picked yourself stays.

`python3 tools/wallpapers/make_wallpapers.py` (the violet ones), `python3 tools/wallpapers/make_scenes.py` (the
scenes) and `python3 tools/wallpapers/make_photos.py --fetch` (the photos; `--fetch` downloads the originals, about
25 MB, into `~/.cache/aurora-theme-photos`) make them again into `wallpapers/` (numpy, scipy and Pillow; `--width 960
--sheet --out DIR` for a quick preview sheet; the scenes' and photos' sheets show each pair under a mock Aurora panel
and dock).

Photo credits (the photo wallpapers keep these licences, not the theme's licence; the graded versions of the CC BY-SA
photos are CC BY-SA 4.0 too; also in `wallpapers/CREDITS` and the package's copyright file):

- Aurora Hebgen Lake: "Aurora borealis at Earthquake Lake", Ellen Butler, USDA Forest Service, Northern Region,
  public domain
- Aurora Bear Lake: "The Aurora Borealis or Northern Lights shine above Bear Lake in Alaska", SSgt Joshua Strang,
  U.S. Air Force, public domain
- Aurora Abisko: "Aurora in Abisko near Torneträsk", Pavel.shyshkouski, CC BY-SA 4.0
- Aurora Øksfjord: "Low sunlight at Øksfjorden in Loppa, Troms og Finnmark, Norway, 2022 August", Ximonic (Simo
  Räsänen), CC BY-SA 4.0
- Aurora Brofjord: "Moon and clouds over Brofjorden 2", W.carter, CC0

## Development

`tools/nested/run.sh OUTDIR WALLPAPER` opens every surface in an isolated headless GNOME Shell and takes screenshots
(`PART=a|b`, `COLOR_SCHEME=prefer-light`).
`packaging/build.sh` builds the package into `dist/`.

## Login screen

The login screen runs as the system user `gdm`, which cannot read your home folder. So while the theme is on, your
session leaves a copy of your wallpaper and your light/dark choice in `/var/lib/gnome-aurora-theme/login` (a folder the
package makes: anyone can add their own files there, nobody can list or change someone else's). The login screen shows
the newest copy, and only files owned by the person they are named after.

The package turns the Aurora login screen on by itself when it is installed or updated (it takes effect the next time
the login screen starts, e.g. after logging out). Turn it off or on again with:

```bash
sudo gnome-aurora-theme-login disable
sudo gnome-aurora-theme-login enable
```

`enable` adds one settings file for GDM (`/usr/share/gdm/dconf/95-gnome-aurora-theme`); `disable` and removing the
package take it away. `disable` is remembered (`/var/lib/gnome-aurora-theme/login-off`), so updates do not turn it
back on. If the login screen ever misbehaves, switch to a text console (Ctrl+Alt+F3), log in there and run the
`disable` command. Logging in itself stays GNOME's own: only the look changes, and any error brings back the stock
login screen.

## Boot splash

The splash shown while the computer starts (Plymouth) lives in the initramfs, so changing it means rebuilding the
initramfs. The package only adds Aurora to the list of splashes (`/usr/share/plymouth/themes/aurora`, at a lower
priority than Ubuntu's own), so nothing changes until you turn it on:

```bash
sudo gnome-aurora-theme-boot enable
sudo gnome-aurora-theme-boot disable
gnome-aurora-theme-boot status
```

`enable` writes down the splash in use and whether the system picked it by itself
(`/var/lib/gnome-aurora-theme/boot-previous`), keeps one copy of the running kernel's initramfs
(`/boot/initrd.img-VERSION.before-aurora`, made once, never overwritten), selects Aurora with update-alternatives and
runs `update-initramfs -u -k all`. `disable` puts back exactly the splash from before and rebuilds again. Removing the
package does the same if Aurora is still selected; updating it while Aurora is selected rebuilds the initramfs too.

If the start ever looks wrong: the splash cannot stop the computer from starting (without it Plymouth shows text).
In GRUB (hold Shift or press Esc while starting) press `e`, delete the word `splash` from the line that starts with
`linux`, start with Ctrl+X, log in and run `sudo gnome-aurora-theme-boot disable`. If a rebuilt initramfs itself
ever failed, add `.before-aurora` to the end of the `initrd` line in the same editor to start from the saved copy.

`python3 tools/boot/make_plymouth.py` draws the splash's images into `plymouth/aurora/`.

## Light and dark

The Shell, the dock, apps, icons and the wallpaper always follow the system's light/dark style together. Picking
**Aurora-Light** or **Aurora-Dark** as the Shell theme in Tweaks (needs the User Themes extension) is a shortcut that
switches the system style to light or dark; after that everything follows the system style again, also when it is
switched elsewhere (Quick Settings, Settings, a night switcher).

**Dark style** in the settings chooses what dark mode looks like: **Violet**, the navy-violet glass (the default), or
**Near black**, near-black glass with neutral greys and a graphite (silver) accent, closer to macOS dark mode. It
changes the Shell, the dock, GTK apps (Aurora-black for GTK 3), the lock screen and the login screen, live. Light
mode stays the same, and dark mode still comes and goes with the system style.
