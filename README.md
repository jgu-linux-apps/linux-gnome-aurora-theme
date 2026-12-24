# Aurora Theme for GNOME Shell

Frosted glass for the whole GNOME desktop on Ubuntu, in the Aurora look of the JGu Linux Apps series. Dark mode is
blurred navy-violet glass, or near-black glass if you prefer. Light mode is muted lavender glass. Both switch
together with the system's light/dark style.

![The top bar, calendar and notifications in dark and light](docs/screenshots/shell-dark-light.jpg)

It covers the top bar, menus, Quick Settings, notifications, the lock and login screens, the boot splash, GTK apps,
icons and wallpapers, so the whole system looks like one piece. No Shell file is replaced, and turning the extension
off brings back the previous look at once.

Works on **Ubuntu 26.04 LTS** (GNOME Shell 50) and **Ubuntu 26.10** (GNOME Shell 51); see
[Supported systems](#supported-systems). The interface is in English, and in Polish on a Polish system.

## Contents

- [Features](#features)
- [Screenshots](#screenshots)
- [Supported systems](#supported-systems)
- [Install](#install)
- [Settings](#settings)
- [Light and dark](#light-and-dark)
- [Wallpapers](#wallpapers)
- [Login screen](#login-screen)
- [Boot splash](#boot-splash)
- [Go back and uninstall](#go-back-and-uninstall)
- [How it works](#how-it-works)
- [Development](#development)
- [Credits](#credits)
- [Licence](#licence)

## Features

**The Shell**

- The top bar is frosted glass that shows the blurred wallpaper.
- These Shell surfaces are themed:
  - the calendar and notifications, Quick Settings and every right-click menu;
  - notification banners and the volume and brightness pop-ups;
  - Alt+Tab, dialogs, the screenshot tool, search and the app grid.
- Changes between light and dark happen live, even while a menu is open.
- The [Dhruva](https://github.com/narkagni/dhruva) dock and its menus match the theme when it is in use.
- Old X11 tray icons, shown by the AppIndicator extension, get the panel's real colour behind them.

**Apps**

- GTK 4 and libadwaita apps get the same glass, with a real blur of what is behind the window. This covers Files,
  Calculator, Settings, Text Editor and others. On GNOME 50 the glass of apps is a little more solid and not blurred,
  because blurring behind a window needs GNOME 51 (see [Blur on Ubuntu 26.04](#blur-on-ubuntu-2604-gnome-50)).
- Their right-click menus are themed too, and selected rows are a soft navy.
- Older GTK 3 apps get the colours only partly. libhandy apps such as Disks keep their own look.

**Lock and login**

- **Lock screen:** a large clock at the top and notifications under it. The user and the password field are at the
  bottom. The wallpaper is smoked behind the clock and blurred behind the password field.
- **Login screen (GDM):** the same style, with a large clock and the users in a row at the bottom.
- Only the look changes on both screens. Unlocking and logging in stay GNOME's own. If anything goes wrong, the stock
  screen comes back.

**Boot splash (Plymouth)**

- Aurora curtains over a night sky, with the Aurora mark and pulsing dots.
- Ubuntu's logo stays at the bottom.
- If the disk asks for a passphrase, it shows a glass field.
- It is off until you turn it on.

**Aurora Icons**

- Two icon themes are included: Aurora-Icons-Dark and Aurora-Icons-Light. They switch together with light/dark.
- They cover app, folder, device and file-type icons, without rims.
- Every app name in Papirus's list has an Aurora icon. See [icons/README.md](icons/README.md).
- Snaps such as Firefox, App Center, Firmware Updater and Security Center get their Aurora icon too.

**Wallpapers**

- Eleven Aurora wallpapers at 3840×2160. Each has a light and a dark version.
- They change together with light/dark.

## Screenshots

| | |
|---|---|
| ![GTK apps as glass over a photo wallpaper](docs/screenshots/apps-glass.jpg) | ![A desktop right-click menu in dark mode](docs/screenshots/menus-dark.jpg) |
| GTK apps as frosted glass | Menus in dark mode |
| ![The lock screen with a large clock and notifications](docs/screenshots/lock-screen.jpg) | ![The Aurora boot splash](docs/screenshots/boot-splash.jpg) |
| Lock screen | Boot splash |

![The near-black dark style with a graphite accent](mockups/black-accents-0.5.11.jpg)
*The optional near-black dark style.*

![Aurora Icons for apps](icons/docs/preview-apps.png)

## Supported systems

| Ubuntu | GNOME Shell | Status |
|---|---|---|
| 26.04 LTS | 50 | Supported. App windows are frosted, not blurred ([details](#blur-on-ubuntu-2604-gnome-50)). |
| 26.10 | 51 | Supported. |
| 27.04 | 52 (expected) | Not yet. It is added after it has been tested. |

The package installs only next to a GNOME Shell it was tested with (`gnome-shell (>= 50~), gnome-shell (<< 52~)`).
A new GNOME Shell version is added to the extension and to that range only after the whole theme has been tried on it:
the Shell, the lock and login screens, the boot splash and the apps.

### Blur on Ubuntu 26.04 (GNOME 50)

One package serves both systems, and on 26.04 the theme looks the same except for the app windows:

| | 26.04 (GNOME 50) | 26.10 (GNOME 51) |
|---|---|---|
| Top bar, dock, menus, calendar, Quick Settings, notifications | blurred | blurred |
| Overview, app grid, lock screen, login screen | blurred | blurred |
| App windows (Files, Settings, Calculator, Text Editor…) | frosted, not blurred | blurred |

Why: the Shell glass is drawn by the extension itself, so it is blurred on both versions. The blur behind app
windows comes from the system instead: Mutter 51 and GTK 4.24 support the Wayland background effect that apps ask for,
and GNOME 50 has no such effect. On 26.04 the Aurora glass of apps is therefore a little more solid (about 95 %
opaque) and shows the wallpaper only faintly, so text stays readable over busy windows.

The **Blur** setting works the same on both: off, the Shell glass keeps its colours and becomes nearly solid. On
26.04 app windows are frosted with Blur on and nearly solid with it off.

## Install

Download `linux-gnome-aurora-theme_0.7.0_all.deb` and install it:

```bash
sudo apt install ./linux-gnome-aurora-theme_0.7.0_all.deb
```

Log out and back in (needed on Wayland). Then turn on **Aurora Theme** in the Extensions app.

## Settings

Open the Extensions app and choose **Aurora Theme** → Settings. Every switch is on by default.

| Setting | What it does |
|---|---|
| **Blur** | Blurs what is behind the top bar, menus, pop-ups and app windows (app windows on GNOME 51 only). Off: the same colours, nearly solid. |
| **Theme apps too** | Gives Files, Calculator, Settings and other GTK apps the Aurora colours as well. |
| **Aurora icons** | Uses Aurora-Icons-Dark or -Light to match the mode. Off: the icons you chose before come back. |
| **Dark style** | **Violet** (the default) or **Near black**. Light mode stays the same. |

## Light and dark

The Shell, the dock, apps, icons and the wallpaper always follow the system's light/dark style together. It does not
matter where the style is switched: Quick Settings, Settings or a night-light switcher extension.

**Dark style** chooses what dark mode looks like:

- **Violet** is the navy-violet glass. It is the default.
- **Near black** is near-black glass with neutral greys and a graphite (silver) accent, closer to macOS dark mode.

The choice applies live to the Shell, the dock, GTK apps (Aurora-black for GTK 3), the lock screen and the login
screen.

In Tweaks (needs the User Themes extension), picking **Aurora-Light** or **Aurora-Dark** as the Shell theme is a
shortcut: it switches the system style to light or dark. After that, everything follows the system style again.

## Wallpapers

![The photo wallpapers, light and dark](mockups/wallpapers-photos.jpg)

The eleven wallpapers come in three groups:

- **Drawn in the theme's colours:** Aurora, Aurora Waves and Aurora Fjord.
- **Quiet scenes:** Aurora Dunes, Aurora Ridges and Aurora Tide. These are desaturated scenes drawn from code, so the
  violet glass stands out instead of blending in. Each shows one place by day (light) and by moonlight (dark).
- **Photographs** from Wikimedia Commons in greens, golds and blues: Aurora Hebgen Lake, Aurora Bear Lake, Aurora
  Abisko, Aurora Øksfjord and Aurora Brofjord. Each photo is graded into a light and a dark version of the same place.
  The light version's brightness is capped so it does not glare.

They are installed in `/usr/share/backgrounds/aurora-theme` and listed in Settings → Appearance. GNOME shows the
picture that matches the system style.

Aurora Waves is the default wallpaper for anyone who has not picked one yet. It is set by a gsettings override,
`50_linux-gnome-aurora-theme.gschema.override`. A wallpaper you picked yourself stays.

## Login screen

The package turns the Aurora login screen on when it is installed or updated. It takes effect the next time the login
screen starts, for example after you log out. Turn it off or on again with:

```bash
sudo gnome-aurora-theme-login disable
```

```bash
sudo gnome-aurora-theme-login enable
```

- `enable` adds one settings file for GDM: `/usr/share/gdm/dconf/95-gnome-aurora-theme`.
- `disable` removes it, and so does removing the package.
- `disable` is remembered in `/var/lib/gnome-aurora-theme/login-off`, so updates do not turn the login screen back on.

The login screen runs as the system user `gdm`, which cannot read your home folder. So while the theme is on, your
session leaves a copy of your wallpaper and your light/dark choice in `/var/lib/gnome-aurora-theme/login`. The package
makes that folder so that anyone can add their own files there, but nobody can list or change someone else's. The
login screen shows the newest copy, and only files owned by the person they are named after.

## Boot splash

The boot splash (Plymouth) lives in the initramfs, so changing it means rebuilding the initramfs. The package only
adds Aurora to the list of splashes, at a lower priority than Ubuntu's own
(`/usr/share/plymouth/themes/aurora`). Nothing changes until you turn it on:

```bash
sudo gnome-aurora-theme-boot enable
```

```bash
sudo gnome-aurora-theme-boot disable
```

```bash
gnome-aurora-theme-boot status
```

`enable` does four things:

1. It notes the splash in use, and whether the system picked it by itself, in
   `/var/lib/gnome-aurora-theme/boot-previous`.
2. It keeps one copy of the running kernel's initramfs as `/boot/initrd.img-VERSION.before-aurora`. The copy is made
   once and never overwritten.
3. It selects Aurora with `update-alternatives`.
4. It runs `update-initramfs -u -k all`.

`disable` puts back exactly the splash you had before and rebuilds again. Removing the package does the same if
Aurora is still selected. Updating the package while Aurora is selected rebuilds the initramfs too.

**If the start ever looks wrong:** the splash cannot stop the computer from starting. Without it, Plymouth shows text.

1. In GRUB (hold Shift or press Esc while the computer starts), press `e`.
2. Delete the word `splash` from the line that starts with `linux`, and start with Ctrl+X.
3. Log in and run `sudo gnome-aurora-theme-boot disable`.

If a rebuilt initramfs itself ever fails, add `.before-aurora` to the end of the `initrd` line in the same editor.
The computer then starts from the saved copy.

## Go back and uninstall

Turn **Aurora Theme** off in the Extensions app. The previous look returns at once, including the dock's colours, the
apps' theme and your icon theme. Do this before you remove the package.

If the desktop does not respond, press Ctrl+Alt+F3, log in on the text console and run:

```bash
gnome-extensions disable gnome-aurora-theme@jgu
```

Then remove the package:

```bash
sudo apt remove linux-gnome-aurora-theme
```

## How it works

- **Shell:** the extension reads the stylesheet of the installed Shell theme (Yaru) and changes only its colours. It
  then adds the glass surfaces on top. No Shell file is replaced. The result is kept in `~/.cache/gnome-aurora-theme`.
- **Dock:** the dock's own colours are saved in `~/.config/gnome-aurora-theme` before they are changed.
- **GTK 4 apps:** `~/.config/gtk-4.0/gtk.css` is moved aside to `~/.config/gnome-aurora-theme/`. A short file takes its
  place and imports the extension's stylesheets.
- **GTK 3 apps:** they get the `Aurora` / `Aurora-dark` theme, which is made in `~/.local/share/themes` from the
  installed Yaru.
- **Icons:** the icon theme is set to Aurora-Icons-Dark or -Light to match the mode. The theme you used before is kept
  in `~/.config/gnome-aurora-theme/icon-theme-before`. It comes back when the extension or the icons switch is turned
  off. If you pick another icon theme yourself, the switch turns off and your choice stays.
- **Snap launchers:** snaps name an icon file instead of an icon, which no icon theme can replace. While the Aurora
  icons are on, such a launcher gets a copy in `~/.local/share/applications` that names the Aurora icon. Each copy is
  marked and is removed again with the icons; a copy you made yourself is never touched.

Everything is put back when the extension is turned off.

## Development

| Command | What it does |
|---|---|
| `packaging/build.sh` | Builds the package into `dist/` |
| `tools/nested/run.sh OUTDIR WALLPAPER` | Opens every surface in an isolated headless GNOME Shell and takes screenshots (`PART=a\|b`, `COLOR_SCHEME=prefer-light`) |
| `python3 icons/tools/build.py` | Builds both Aurora icon themes (see [icons/README.md](icons/README.md)) |
| `python3 tools/boot/make_plymouth.py` | Draws the boot splash images into `plymouth/aurora/` |
| `python3 tools/wallpapers/make_wallpapers.py` | Draws the violet wallpapers into `wallpapers/` |
| `python3 tools/wallpapers/make_scenes.py` | Draws the quiet scenes into `wallpapers/` |
| `python3 tools/wallpapers/make_photos.py --fetch` | Grades the photo wallpapers. `--fetch` downloads the originals, about 25 MB, into `~/.cache/aurora-theme-photos` |

The wallpaper scripts need numpy, scipy and Pillow. Add `--width 960 --sheet --out DIR` for a quick preview sheet.
For the scenes and photos, the sheet shows each pair under a mock Aurora panel and dock.

## Credits

Made by JGu, supported by Claude.

The photo wallpapers keep the licences of their photographs, not the theme's licence. The graded versions of the
CC BY-SA photos are CC BY-SA 4.0 too. The credits are also in `wallpapers/CREDITS` and in the package's copyright file.

| Wallpaper | Photo | Author | Licence |
|---|---|---|---|
| Aurora Hebgen Lake | "Aurora borealis at Earthquake Lake" | Ellen Butler, USDA Forest Service, Northern Region | Public domain |
| Aurora Bear Lake | "The Aurora Borealis or Northern Lights shine above Bear Lake in Alaska" | SSgt Joshua Strang, U.S. Air Force | Public domain |
| Aurora Abisko | "Aurora in Abisko near Torneträsk" | Pavel.shyshkouski | CC BY-SA 4.0 |
| Aurora Øksfjord | "Low sunlight at Øksfjorden in Loppa, Troms og Finnmark, Norway, 2022 August" | Ximonic (Simo Räsänen) | CC BY-SA 4.0 |
| Aurora Brofjord | "Moon and clouds over Brofjorden 2" | W.carter | CC0 |

The theme builds on GNOME Shell and the Yaru theme. Papirus provides the list of app icon names, and its small symbolic
icons are still used for toolbars and panels.

Aurora Theme is unofficial. It is not affiliated with or endorsed by the GNOME Foundation or Canonical. Brand logos
in Aurora Icons belong to their owners and are used only to identify their apps.

## Licence

Freeware, no modifications: you may use the theme and share it unchanged, free of charge. See [LICENSE](LICENSE). The
photo wallpapers keep their own licences (see [Credits](#credits)).
