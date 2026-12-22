#!/usr/bin/env python3
"""Show where each app in the GNOME app grid really gets its icon from.

Walks the launchers the way GNOME does (user copies first, subfolders such as wine/ included,
NoDisplay, Hidden, OnlyShowIn and NotShowIn respected) and asks GTK, with the installed Aurora
theme, which file it would draw. Groups:
  aurora   drawn by us
  path     Icon= is a file path: no icon theme can reach it (see fix-desktop.py)
  papirus  falls back to Papirus: not drawn yet
  own      the app's own icon (hicolor, pixmaps): JGu Linux Apps stay like this
  none     nothing found
"""
import argparse
import configparser
import os
import warnings
from pathlib import Path

warnings.filterwarnings('ignore')
import gi  # noqa: E402
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk  # noqa: E402

DIRS = [Path(os.environ.get('XDG_DATA_HOME', Path.home() / '.local/share'))]
DIRS += [Path(p) for p in os.environ.get('XDG_DATA_DIRS', '/usr/local/share:/usr/share').split(':') if p]
DESKTOP = 'GNOME'


def launchers():
    seen = set()
    for base in DIRS:
        apps = base / 'applications'
        if not apps.is_dir():
            continue
        for f in sorted(apps.rglob('*.desktop')):
            ident = str(f.relative_to(apps)).replace('/', '-')
            if ident in seen:
                continue
            seen.add(ident)
            cp = configparser.RawConfigParser(strict=False, interpolation=None)
            try:
                cp.read(f, encoding='utf-8')
                e = cp['Desktop Entry']
            except (KeyError, configparser.Error, UnicodeDecodeError):
                continue
            if e.get('Type', 'Application') != 'Application':
                continue
            if e.get('NoDisplay', '').lower() == 'true' or e.get('Hidden', '').lower() == 'true':
                continue
            only = [x for x in e.get('OnlyShowIn', '').split(';') if x]
            if only and DESKTOP not in only:
                continue
            if DESKTOP in e.get('NotShowIn', '').split(';'):
                continue
            yield e.get('Name', f.stem), e.get('Icon', ''), f


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--theme', default='Aurora-Icons-Light')
    ap.add_argument('-v', action='store_true', help='list the apps drawn by us too')
    args = ap.parse_args()
    theme = Gtk.IconTheme.new()
    theme.set_custom_theme(args.theme)
    groups = {}
    for name, icon, f in launchers():
        if not icon:
            kind, where = 'none', ''
        elif icon.startswith('/'):
            kind, where = 'path', icon
        else:
            info = theme.lookup_icon(icon, 64, 0)
            where = info.get_filename() if info else ''
            if f'/{args.theme}/' in where:
                kind = 'aurora'
            elif '/Papirus' in where:
                kind = 'papirus'
            elif where:
                kind = 'own'
            else:
                kind = 'none'
        groups.setdefault(kind, []).append((name, icon, f, where))
    for k in ('aurora', 'path', 'papirus', 'own', 'none'):
        rows = sorted(groups.get(k, []), key=lambda r: r[0].lower())
        print(f'## {k}: {len(rows)}')
        if k != 'aurora' or args.v:
            for name, icon, f, where in rows:
                print(f'  {name:38.38} {icon:44.44} {f}')


if __name__ == '__main__':
    main()
