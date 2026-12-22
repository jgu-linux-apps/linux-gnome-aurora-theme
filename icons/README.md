# Aurora Icons

An icon theme for the Aurora look on GNOME (JGu Linux Apps series), in two variants:

- **Aurora-Icons-Dark**: a navy tile with a glyph in a violet-cyan family gradient
- **Aurora-Icons-Light**: a tile in the family gradient with a white glyph

No rims. Each icon is drawn once as a one-colour glyph (`src/glyphs`), and `tools/build.py` makes both variants.
Alias names are taken from an installed Papirus, so one glyph answers to every name an app uses.

```bash
python3 tools/build.py      # build/Aurora-Icons-{Dark,Light} and build/preview.html
python3 tools/coverage.py   # which installed apps are covered
python3 tools/sheet.py --from 213  # review sheet of catalog entries from index 213 on, on both Aurora panels
python3 tools/places_sheet.py  # folders and trash on the Aurora window colours -> build/places.png
python3 tools/places_sheet.py build/files.png files  # devices and file types
bash tools/install.sh       # build and install both themes to ~/.local/share/icons
python3 tools/fix-desktop.py  # launchers with an icon file path (snaps): dry run; --apply / --undo
```

Status: 391 app icons, 34 places, 12 devices and 25 file types, 2459 names per theme. See docs/PLAN.md for what is next.
