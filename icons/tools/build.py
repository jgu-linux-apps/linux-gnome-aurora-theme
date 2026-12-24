#!/usr/bin/env python3
"""Build the Aurora icon themes (dark and light) from one-colour glyphs.

A glyph is an SVG fragment on a 256 grid with three paint tokens:
  #MAIN  the glyph itself
  #ALT   a second plane behind it, in a lighter tone (depth without a rim)
  #CUT   a knockout: it becomes a hole in the glyph, so the tile shows through
  #TOP   drawn over the knockouts, in the glyph paint
The same glyph gives both variants:
  dark   navy tile, glyph in the family gradient
  light  tile in the family gradient, white glyph
There is no rim in either.
"""
import argparse
import sys
import json
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'src'
PAPIRUS_APPS = Path('/usr/share/icons/Papirus/64x64/apps')

sys.path.insert(0, str(Path(__file__).resolve().parent))
from places import load_places, folder, trash, device, document, load_json  # noqa: E402
import longtail  # noqa: E402

THEMES = {
    'dark': ('Aurora-Icons-Dark', 'Aurora icons for the dark Aurora theme'),
    'light': ('Aurora-Icons-Light', 'Aurora icons for the light Aurora theme'),
}


def gradient(gid, colours, x1, y1, x2, y2):
    n = len(colours)
    stops = ''.join(
        f'<stop offset="{i / (n - 1):.3f}" stop-color="{c}"/>' for i, c in enumerate(colours))
    return (f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" '
            f'x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{stops}</linearGradient>')


def squircle(x0=14, y0=12, size=228, n=5.0, steps=256):
    """A superellipse tile, the continuous corner of macOS icons."""
    import math
    a = size / 2
    cx, cy = x0 + a, y0 + a
    pts = []
    for i in range(steps):
        t = 2 * math.pi * i / steps
        c, s = math.cos(t), math.sin(t)
        x = cx + a * math.copysign(abs(c) ** (2 / n), c)
        y = cy + a * math.copysign(abs(s) ** (2 / n), s)
        pts.append(f'{x:.1f} {y:.1f}')
    return 'M' + 'L'.join(pts) + 'Z'


TILE = squircle()

# how much depth each variant gets: kept quiet on purpose
DEPTH = {
    'dark': {'tile_shadow': 0.30, 'sheen': 0.08, 'glyph_shadow': ('#000000', 0.45), 'alt': 0.45, 'deep': ('#1a1238', 0.34)},
    'light': {'tile_shadow': 0.20, 'sheen': 0.24, 'glyph_shadow': (None, 0.40), 'alt': 0.55, 'deep': ('#1a1238', 0.20)},
}


def compose(glyph, family, variant, palette, prefix='', accent=None):
    """Return the inner SVG (defs and shapes) of one icon.

    Layers, back to front: soft tile shadow, squircle tile, top sheen,
    then the glyph with a small drop shadow: #ALT (a lighter second plane), #LAND (a darker shade on the
    #ALT plane only, such as land on a globe), #MAIN, #DEEP (the same shade over both, for details such
    as an eye), #TOP.
    accent: another family for the #ALT plane, for brands with two colours (Firefox: fox and globe).
    """
    p = prefix
    d = DEPTH[variant]
    if variant == 'dark':
        tile = gradient(f'{p}t', palette['tile_dark'], 128, 12, 128, 240)
        paint = gradient(f'{p}g', family['dark'], 70, 40, 186, 216)
        shadow_colour = d['glyph_shadow'][0]
    else:
        tile = gradient(f'{p}t', family['light'], 60, 12, 196, 240)
        paint = gradient(f'{p}g', palette['glyph_light'], 128, 48, 128, 208)
        shadow_colour = family['light'][-1]
    g = f'url(#{p}g)'
    if accent:
        paint += gradient(f'{p}a', accent[variant], 70, 40, 186, 216)

    def layer(token):
        out = glyph
        fill = f'url(#{p}a)' if token == '#ALT' and accent else d['deep'][0] if token in ('#DEEP', '#LAND') else g
        for t in ('#MAIN', '#ALT', '#TOP', '#CUT', '#DEEP', '#LAND'):
            out = out.replace(t, fill if t == token else 'none')
        return out

    knock = glyph.replace('#CUT', '#000')
    for t in ('#MAIN', '#ALT', '#TOP', '#DEEP', '#LAND'):
        knock = knock.replace(t, 'none')
    alt = (layer('#ALT') if accent else f'<g opacity="{d["alt"]}">{layer("#ALT")}</g>') if '#ALT' in glyph else ''
    top = layer('#TOP') if '#TOP' in glyph else ''
    land = f'<g opacity="{d["deep"][1]}">{layer("#LAND")}</g>' if '#LAND' in glyph else ''
    deep = f'<g opacity="{d["deep"][1]}">{layer("#DEEP")}</g>' if '#DEEP' in glyph else ''
    return (f'<defs>{tile}{paint}'
            f'<linearGradient id="{p}s" x1="0" y1="12" x2="0" y2="170" gradientUnits="userSpaceOnUse">'
            f'<stop offset="0" stop-color="#fff" stop-opacity="{d["sheen"]}"/>'
            f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<filter id="{p}ts" x="-10%" y="-10%" width="120%" height="125%">'
            f'<feDropShadow dx="0" dy="4" stdDeviation="4" flood-color="#000" flood-opacity="{d["tile_shadow"]}"/></filter>'
            f'<filter id="{p}gs" x="-20%" y="-20%" width="140%" height="150%">'
            f'<feDropShadow dx="0" dy="5" stdDeviation="5" flood-color="{shadow_colour}" '
            f'flood-opacity="{d["glyph_shadow"][1]}"/></filter>'
            f'<mask id="{p}k" maskUnits="userSpaceOnUse" x="0" y="0" width="256" height="256">'
            f'<rect width="256" height="256" fill="#fff"/>{knock}</mask></defs>'
            f'<path d="{TILE}" fill="url(#{p}t)" filter="url(#{p}ts)"/>'
            f'<path d="{TILE}" fill="url(#{p}s)"/>'
            f'<g filter="url(#{p}gs)"><g mask="url(#{p}k)">{alt}{land}{layer("#MAIN")}{deep}</g>{top}</g>')


def accent_of(icon, palette):
    return palette['families'][icon['accent']] if icon.get('accent') else None


def svg(inner, size=256):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" '
            f'width="{size}" height="{size}">{inner}</svg>\n')


def papirus_aliases():
    """Map each real Papirus app icon to every name that links to it."""
    groups = {}
    if not PAPIRUS_APPS.is_dir():
        return {}
    for f in PAPIRUS_APPS.iterdir():
        if f.suffix == '.svg':
            groups.setdefault(os.path.realpath(f), set()).add(f.stem)
    by_name = {}
    for names in groups.values():
        for n in names:
            by_name[n] = names
    return by_name


def load():
    palette = json.loads((SRC / 'families.json').read_text())
    catalog = json.loads((SRC / 'catalog.json').read_text())['icons']
    glyphs = {f.stem: f.read_text() for f in (SRC / 'glyphs').glob('*.svg')}
    return palette, catalog, glyphs


def build(out, use_papirus):
    palette, catalog, glyphs = load()
    aliases = papirus_aliases() if use_papirus else {}
    stats = {'icons': len(catalog), 'names': 0}
    for variant, (name, comment) in THEMES.items():
        theme = out / name
        if theme.exists():
            shutil.rmtree(theme)
        apps = theme / 'scalable' / 'apps'
        apps.mkdir(parents=True)
        (theme / 'index.theme').write_text(
            f'[Icon Theme]\nName={name}\nComment={comment}\n'
            f'Inherits={"Papirus-Dark" if variant == "dark" else "Papirus-Light"},Adwaita,hicolor\n'
            'Directories=scalable/apps,scalable/places,scalable/devices,scalable/mimetypes\n\n'
            '[scalable/apps]\nSize=256\nMinSize=8\nMaxSize=512\nType=Scalable\nContext=Applications\n\n'
            '[scalable/places]\nSize=256\nMinSize=8\nMaxSize=512\nType=Scalable\nContext=Places\n\n'
            '[scalable/devices]\nSize=256\nMinSize=8\nMaxSize=512\nType=Scalable\nContext=Devices\n\n'
            '[scalable/mimetypes]\nSize=256\nMinSize=8\nMaxSize=512\nType=Scalable\nContext=MimeTypes\n')
        # names written in the catalog win over Papirus aliases of another icon
        declared = {n for icon in catalog for n in icon['names']}
        taken = set()
        for icon in catalog:
            first = icon['names'][0]
            fam = palette['families'][icon['family']]
            (apps / f'{first}.svg').write_text(svg(compose(glyphs[icon['glyph']], fam, variant, palette, accent=accent_of(icon, palette))))
            taken.add(first)
            names = set(icon['names'])
            for n in icon['names']:
                # Papirus links some Steam games to the Steam logo: a game keeps its own picture
                names |= {a for a in aliases.get(n, set()) - declared if not a.startswith('steam_icon_')}
            for n in sorted(names - taken):
                (apps / f'{n}.svg').symlink_to(f'{first}.svg')
                taken.add(n)
        stats['places'] = write_places(theme / 'scalable' / 'places', variant, glyphs, taken)
        stats['devices'] = write_devices(theme / 'scalable' / 'devices', variant, taken)
        stats['mimetypes'], stats['mime_names'] = write_mimetypes(theme / 'scalable' / 'mimetypes', variant, palette, glyphs, taken, use_papirus)
        stats['longtail'], stats['letters'] = write_longtail(apps, variant, palette, glyphs, taken) if use_papirus else (0, 0)
        stats['names'] = len(taken)
    return stats


def write_longtail(apps, variant, palette, glyphs, taken):
    """Every Papirus app icon still missing: a category glyph or an Aurora monogram (see tools/longtail.py)."""
    letters = longtail.load_letters()
    count = mono = 0
    for names, kind, value, family in longtail.plan(PAPIRUS_APPS, taken):
        glyph = glyphs[value] if kind == 'glyph' else longtail.letter_glyph(value, letters)
        inner = compose(glyph, palette['families'][family], variant, palette)
        names = [n for n in names if n not in taken]
        (apps / f'{names[0]}.svg').write_text(svg(inner))
        for n in names[1:]:
            (apps / f'{n}.svg').symlink_to(f'{names[0]}.svg')
        taken.update(names)
        count += 1
        mono += kind == 'letter'
    return count, mono


def write_group(where, items, taken):
    """Write (names, inner svg) pairs: the first free name is a file, the rest link to it."""
    count = 0
    for names, inner in items:
        names = [n for n in dict.fromkeys(names) if n not in taken]
        if not names:
            continue
        (where / f'{names[0]}.svg').write_text(svg(inner))
        for n in names[1:]:
            (where / f'{n}.svg').symlink_to(f'{names[0]}.svg')
        taken.update(names)
        count += 1
    return count


def write_devices(where, variant, taken):
    where.mkdir(parents=True)
    places = load_places()
    items = [(d['names'], device(d['shape'], variant, places)) for d in load_json('devices.json')['devices']]
    return write_group(where, items, taken)


def papirus_mimetypes():
    d = PAPIRUS_APPS.parent / 'mimetypes'
    return sorted(f.stem for f in d.iterdir() if f.suffix == '.svg') if d.is_dir() else []


def write_mimetypes(where, variant, palette, glyphs, taken, use_papirus):
    """File types: generic names, plus every Papirus mimetype name sorted into a type by regex."""
    import re
    where.mkdir(parents=True)
    types = load_json('mimetypes.json')['types']
    names = {t['key']: list(t['names']) for t in types}
    for n in (papirus_mimetypes() if use_papirus else []):
        for t in types:
            if any(re.search(m, n) for m in t['match']):
                names[t['key']].append(n)
                break
    items = [(names[t['key']], document(glyphs.get(t['glyph']), palette['families'][t['family']], variant,
                                        colours=t.get('colours'), band=t.get('band', 'full'),
                                        box=t.get('box', (74, 72, 104)))) for t in types]
    before = len(taken)
    count = write_group(where, items, taken)
    return count, len(taken) - before


def write_places(where, variant, glyphs, taken):
    """Folders and the trash; a name already used by an app icon stays with the app."""
    where.mkdir(parents=True)
    places = load_places()
    items = [(f['names'], folder(glyphs.get(f['emblem']), variant, places)) for f in places['folders']]
    items += [(places['trash']['empty'], trash(False, variant, places)),
              (places['trash']['full'], trash(True, variant, places))]
    count = 0
    for names, inner in items:
        names = [n for n in names if n not in taken]
        if not names:
            continue
        (where / f'{names[0]}.svg').write_text(svg(inner))
        for n in names[1:]:
            (where / f'{n}.svg').symlink_to(f'{names[0]}.svg')
        taken.update(names)
        count += 1
    return count


# --- preview --------------------------------------------------------------

BACKS = [
    ('Ciemny pasek górny', 'dark', '#1e173c'),
    ('Ciemny przegląd / dok', 'dark', 'linear-gradient(180deg,#17122e,#0a1222)'),
    ('Jasny pasek górny', 'light', '#c0b4e6'),
    ('Jasne okno / dok', 'light', '#e2dbf6'),
]
SIZES = [16, 24, 32, 48, 96]

# A few icons of the JGu Linux Apps, shown beside the new ones to check they belong together.
REFERENCE = [
    ('linux-system-care-check/src/data/icons/app-{v}.svg', 'System Care'),
    ('linux-python-learning/data/icons/app-{v}.svg', 'Python'),
    ('linux-icloud-notes/src/data/icons/app-{v}.svg', 'iCloud Notes'),
    ('linux-macos-qemu/src/data/icons/app-{v}.svg', 'macOS QEMU'),
]


def preview(out):
    palette, catalog, glyphs = load()
    projects = ROOT.parent

    def icon_html(icon, variant, size, i):
        fam = palette['families'][icon['family']]
        inner = compose(glyphs[icon['glyph']], fam, variant, palette, prefix=f'{variant}{size}i{i}', accent=accent_of(icon, palette))
        return f'<span title="{icon["names"][0]}">{svg(inner, size)}</span>'

    rows = []
    for title, variant, bg in BACKS:
        fg = '#ecebff' if variant == 'dark' else '#1f1a3a'
        block = [f'<section style="background:{bg};color:{fg}"><h2>{title} — wariant {variant}</h2>']
        for size in SIZES:
            icons = ''.join(icon_html(ic, variant, size, i) for i, ic in enumerate(catalog))
            block.append(f'<div class="row"><b>{size}px</b>{icons}</div>')
        refs = ''
        for path, label in REFERENCE:
            f = projects / path.format(v=variant)
            if f.exists():
                refs += f'<figure><img src="file://{f}" width="64" height="64"><figcaption>{label}</figcaption></figure>'
        mine = ''.join(
            f'<figure>{icon_html(ic, variant, 64, f"r{i}")}<figcaption>{ic["names"][0].split(".")[-1]}</figcaption></figure>'
            for i, ic in enumerate(catalog[:8]))
        block.append(f'<div class="row ref"><b>obok JGu</b>{refs}{mine}</div></section>')
        rows.append(''.join(block))
    html = ('<!DOCTYPE html><html lang="pl"><meta charset="utf-8"><title>Aurora Icons – podgląd</title>'
            '<style>body{margin:0;font:13px system-ui,sans-serif}section{padding:16px 20px}'
            'h2{font-size:14px;margin:0 0 10px;font-weight:600}.row{display:flex;flex-wrap:wrap;gap:8px;'
            'align-items:center;margin:6px 0}.row b{width:70px;font-weight:500;opacity:.7}'
            'figure{margin:0 6px;text-align:center}figcaption{font-size:11px;opacity:.75}'
            '.ref{margin-top:14px}</style>' + ''.join(rows) + '</html>\n')
    (out / 'preview.html').write_text(html)

    # the same as one SVG sheet, for rsvg-convert
    cell, pad = 0, 12
    parts, y = [], 0
    for title, variant, bg in BACKS:
        colour = bg if bg.startswith('#') else '#120e26'
        height = sum(s + pad for s in SIZES) + pad
        parts.append(f'<rect x="0" y="{y}" width="{W_SHEET}" height="{height}" fill="{colour}"/>')
        yy = y + pad
        for size in SIZES:
            x = pad
            for i, ic in enumerate(catalog):
                fam = palette['families'][ic['family']]
                inner = compose(glyphs[ic['glyph']], fam, variant, palette, prefix=f's{variant}{size}i{i}y{y}', accent=accent_of(ic, palette))
                parts.append(f'<svg x="{x}" y="{yy}" width="{size}" height="{size}" viewBox="0 0 256 256">{inner}</svg>')
                x += max(size, 16) + 8
            yy += size + pad
        y += height
    (out / 'sheet.svg').write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W_SHEET}" height="{y}">{"".join(parts)}</svg>\n')


W_SHEET = 3400


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--out', type=Path, default=ROOT / 'build')
    ap.add_argument('--no-papirus', action='store_true', help='do not add alias names from Papirus')
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    stats = build(args.out, not args.no_papirus)
    preview(args.out)
    print(f"{stats['icons']} app icons, {stats['longtail']} long-tail app icons ({stats['letters']} monograms), {stats['places']} places, {stats['devices']} devices, "
          f"{stats['mimetypes']} file types ({stats['mime_names']} names), {stats['names']} names per theme -> {args.out}")


if __name__ == '__main__':
    main()
