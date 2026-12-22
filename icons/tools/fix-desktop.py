#!/usr/bin/env python3
"""Let the Aurora icons reach apps whose launcher names an icon file instead of an icon name.

Snaps (and a few others) write Icon=/snap/<name>/.../icon.png, which no icon theme can replace.
This puts a copy of such a launcher in ~/.local/share/applications with Icon=<theme name>;
GNOME prefers the user's copy. Each copy carries a marker line, so --undo removes exactly those.

  fix-desktop.py           show what would change (default, changes nothing)
  fix-desktop.py --apply   write the copies
  fix-desktop.py --undo    remove the copies this tool wrote
"""
import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
THEME = ROOT / 'build' / 'Aurora-Icons-Dark' / 'scalable' / 'apps'
USER_APPS = Path.home() / '.local/share/applications'
SOURCES = [Path('/var/lib/snapd/desktop/applications'), Path('/usr/share/applications'),
           Path('/var/lib/flatpak/exports/share/applications')]
MARK = '# made by aurora-icons fix-desktop; original Icon='

# launcher file -> icon name, where the snap's own name is not the icon name
NAMES = {
    'brave_brave': 'brave-browser',
    'inkscape_inkscape': 'org.inkscape.Inkscape',
    'libreoffice_libreoffice': 'libreoffice-startcenter',
    'libreoffice_writer': 'libreoffice-writer',
    'libreoffice_calc': 'libreoffice-calc',
    'libreoffice_impress': 'libreoffice-impress',
    'libreoffice_draw': 'libreoffice-draw',
    'libreoffice_base': 'libreoffice-base',
    'libreoffice_math': 'libreoffice-math',
    'firmware-updater_firmware-updater-app': 'firmware-updater',
}


def icon_name(desktop: Path, icon: str):
    """The theme icon for a launcher, or None if the theme has none."""
    stem = desktop.stem
    candidates = [NAMES.get(stem), stem.split('_')[0]]
    m = re.match(r'/snap/([^/]+)/', icon)
    if m:
        candidates.append(m.group(1))
    for c in candidates:
        if c and (THEME / f'{c}.svg').exists():
            return c
    return None


def plan():
    seen = set()
    for d in SOURCES:
        for f in sorted(d.glob('*.desktop')) if d.is_dir() else []:
            if f.name in seen:
                continue
            seen.add(f.name)
            text = f.read_text(errors='replace')
            m = re.search(r'^Icon=(/.*)$', text, re.M)
            if not m:
                continue
            name = icon_name(f, m.group(1))
            yield f, m.group(1), name


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = ap.add_mutually_exclusive_group()
    g.add_argument('--apply', action='store_true')
    g.add_argument('--undo', action='store_true')
    args = ap.parse_args()

    if args.undo:
        for f in sorted(USER_APPS.glob('*.desktop')):
            if MARK in f.read_text(errors='replace'):
                f.unlink()
                print(f'removed {f}')
        return

    for src, old, name in plan():
        dest = USER_APPS / src.name
        if name is None:
            print(f'skip   {src.name:52} no Aurora icon yet ({old})')
            continue
        if dest.exists() and MARK not in dest.read_text(errors='replace'):
            print(f'skip   {src.name:52} you already have your own copy in {USER_APPS}')
            continue
        if not args.apply:
            print(f'would  {src.name:52} Icon={name}')
            continue
        text = src.read_text(errors='replace')
        text = re.sub(r'^Icon=/.*$', f'Icon={name}', text, flags=re.M)
        text = re.sub(r'^\[Desktop Entry\]$', f'[Desktop Entry]\n{MARK}{old}', text, count=1, flags=re.M)
        USER_APPS.mkdir(parents=True, exist_ok=True)
        dest.write_text(text)
        print(f'wrote  {dest}  Icon={name}')
    if not args.apply:
        print('\nNothing changed. Run with --apply to write the copies, --undo to take them away.')


if __name__ == '__main__':
    main()
