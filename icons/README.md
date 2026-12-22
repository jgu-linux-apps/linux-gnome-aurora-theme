# Aurora Icons

An icon theme for the Aurora look on GNOME (JGu Linux Apps series), in two variants:

- **Aurora-Icons-Dark**: a navy tile with a glyph in a violet-cyan family gradient
- **Aurora-Icons-Light**: a tile in the family gradient with a white glyph

No rims. Each icon is drawn once as a one-colour glyph (`src/glyphs`), and `tools/build.py` makes both variants.
Alias names are taken from an installed Papirus, so one glyph answers to every name an app uses.

```bash
python3 tools/build.py      # build/Aurora-Icons-{Dark,Light} and build/preview.html
python3 tools/coverage.py   # which installed apps are covered
python3 tools/fix-desktop.py  # launchers with an icon file path (snaps): dry run; --apply / --undo
```

Status: stage 1 drawn (87 glyphs, 607 names), see `docs/PLAN.md`. Not installed anywhere yet.
