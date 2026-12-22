# Aurora Icons

An icon theme for the Aurora look on GNOME (JGu Linux Apps series), in two variants:

- **Aurora-Icons-Dark**: a navy tile with a glyph in a violet-cyan family gradient
- **Aurora-Icons-Light**: a tile in the family gradient with a white glyph

No rims. Every app icon of Papirus's list (8300+ names) has an Aurora icon:

- **432 drawn icons**: GNOME, GNOME Circle, Ubuntu and popular apps, brands drawn like the original but in the Aurora style
- **about 540 category icons** for the rest of the generic tools (editors, players, settings, terminals…), picked by the
  words in their names (`src/longtail.json`)
- **about 2800 Aurora monograms** (the first letter of the name, Ubuntu Sans Bold, on the Aurora tile) for every other
  app and game, so nothing falls back to another theme's look
- folders and the trash, devices and file types in the colours of the Aurora folders

![Apps](docs/preview-apps.png)
![Monograms and category icons](docs/preview-longtail.png)
![Folders](docs/preview-places.png)
![Devices and file types](docs/preview-files.png)

Each icon is drawn once as a one-colour glyph (`src/glyphs`), and `tools/build.py` makes both variants.
Alias names are taken from an installed Papirus, so one glyph answers to every name an app uses.

```bash
python3 tools/build.py      # build/Aurora-Icons-{Dark,Light} and build/preview.html
python3 tools/coverage.py   # which installed apps are covered
python3 tools/sheet.py --from 213  # review sheet of catalog entries from index 213 on, on both Aurora panels
python3 tools/sheet.py --longtail 60  # 60 random long-tail icons (monograms and category icons)
python3 tools/letters.py    # only when the monogram font changes: letters -> src/letters.json
python3 tools/places_sheet.py  # folders and trash on the Aurora window colours -> build/places.png
python3 tools/places_sheet.py build/files.png files  # devices and file types
bash tools/install.sh       # build and install both themes to ~/.local/share/icons
python3 tools/fix-desktop.py  # launchers with an icon file path (snaps): dry run; --apply / --undo
```

Status: complete. 432 drawn app icons, 3355 long-tail app icons, 34 places, 12 devices and 25 file types: 9191 names
per theme. Papirus stays in `Inherits` only for the small symbolic, action and status icons of toolbars and panels.
Shipped in the `linux-gnome-aurora-theme` package; the Aurora Theme extension switches Dark/Light with the mode.
See docs/PLAN.md.
