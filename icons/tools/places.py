"""Places icons: folders with an embossed emblem, and the trash.

A folder is a back plane with a tab and a wider front plane, both in the
Aurora gradient, with no rim. The emblem is any glyph from src/glyphs,
pressed into the front plane: a darker shade of the folder, with a light
lip under it, as on macOS. The dark variant is deeper, the light one lighter.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BACK = 'M30 66c0-10 8-18 18-18h52c7 0 12 3 16 8l10 12h84c10 0 18 8 18 18v124c0 10-8 18-18 18H48c-10 0-18-8-18-18Z'
FRONT = 'M22 104c0-10 8-18 18-18h176c10 0 18 8 18 18v102c0 10-8 18-18 18H40c-10 0-18-8-18-18Z'
FRONT_TOP = 'M22 105c0-10 8-18 18-18h176c10 0 18 8 18 18'


def load_places():
    return json.loads((ROOT / 'src' / 'places.json').read_text())


def _grad(gid, colours, x1, y1, x2, y2):
    return (f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'
            f'<stop offset="0" stop-color="{colours[0]}"/><stop offset="1" stop-color="{colours[1]}"/></linearGradient>')


def _emblem(glyph, paint, p, box=(80, 107, 96)):
    """The glyph drawn in one paint, its #CUT shapes knocked out, placed in box (x, y, size)."""
    x, y, size = box
    s = size / 256

    def only(token, fill):
        out = glyph
        for t in ('#MAIN', '#ALT', '#TOP', '#CUT'):
            out = out.replace(t, fill if t in token else 'none')
        return out
    knock = only(('#CUT',), '#000')
    body = f'<g opacity="0.55">{only(("#ALT",), paint)}</g>{only(("#MAIN",), paint)}'
    top = only(('#TOP',), paint)
    return (f'<g transform="translate({x} {y}) scale({s:.4f})">'
            f'<mask id="{p}" maskUnits="userSpaceOnUse" x="0" y="0" width="256" height="256">'
            f'<rect width="256" height="256" fill="#fff"/>{knock}</mask>'
            f'<g mask="url(#{p})">{body}</g>{top}</g>')


def folder(emblem_glyph, variant, places, p='f'):
    c = places['colours'][variant]
    defs = (_grad(f'{p}b', c['back'], 30, 48, 226, 224) + _grad(f'{p}f', c['front'], 22, 86, 234, 224)
            + f'<filter id="{p}s" x="-10%" y="-10%" width="120%" height="130%">'
              f'<feDropShadow dx="0" dy="4" stdDeviation="4" flood-color="#0b0820" flood-opacity="0.28"/></filter>')
    out = (f'<defs>{defs}</defs><g filter="url(#{p}s)"><path d="{BACK}" fill="url(#{p}b)"/>'
           f'<path d="{FRONT}" fill="url(#{p}f)"/></g>'
           f'<path d="{FRONT_TOP}" fill="none" stroke="#fff" stroke-opacity="0.5" stroke-width="2.5"/>')
    if emblem_glyph:
        lip = _emblem(emblem_glyph, '#ffffff', f'{p}l', box=(80, 110, 96))
        mark = _emblem(emblem_glyph, c['emblem'], f'{p}e')
        out += f'<g opacity="{c["lip"]}">{lip}</g><g opacity="{c["depth"]}">{mark}</g>'
    return out


def trash(full, variant, places, p='t'):
    c = places['colours'][variant]
    defs = (_grad(f'{p}b', c['back'], 56, 40, 200, 80) + _grad(f'{p}f', c['front'], 66, 84, 190, 220)
            + f'<filter id="{p}s" x="-10%" y="-10%" width="120%" height="130%">'
              f'<feDropShadow dx="0" dy="4" stdDeviation="4" flood-color="#0b0820" flood-opacity="0.28"/></filter>'
            + f'<mask id="{p}m" maskUnits="userSpaceOnUse" x="0" y="0" width="256" height="256">'
              f'<rect width="256" height="256" fill="#fff"/>'
              f'<path d="M102 108l4 86M128 108v86M154 108l-4 86" stroke="#000" stroke-width="9" stroke-linecap="round"/></mask>')
    lid = ('<g transform="rotate(-14 66 74)">' if full else '<g>') + (
        f'<rect x="54" y="54" width="148" height="22" rx="9" fill="url(#{p}b)"/>'
        f'<path d="M106 54v-6a9 9 0 0 1 9-9h26a9 9 0 0 1 9 9v6" fill="none" stroke="url(#{p}b)" stroke-width="10"/></g>')
    paper = ('<g fill="#fff" opacity="0.92"><path d="M80 90l10-30 30 12 14-24 22 20 18-10 6 32Z"/></g>'
             '<path d="M96 70l20 10M138 58l10 18" stroke="#c9c2ee" stroke-width="4" stroke-linecap="round"/>') if full else ''
    body = (f'<path d="M64 86h128l-11 118a16 16 0 0 1-16 14H91a16 16 0 0 1-16-14Z" fill="url(#{p}f)" mask="url(#{p}m)"/>'
            f'<path d="M64 87h128" stroke="#fff" stroke-opacity="0.5" stroke-width="2.5"/>')
    return f'<defs>{defs}</defs><g filter="url(#{p}s)">{paper}{body}{lid}</g>'


# --- devices and file types ------------------------------------------------

METAL = ['#f4f2fc', '#bdb7d9']
SCREEN = ['#2b2160', '#0f1a3a']
PAPER = {'dark': ['#efebfd', '#d3ccf0'], 'light': ['#ffffff', '#ece7fb']}


def load_json(name):
    return json.loads((ROOT / 'src' / name).read_text())


def device(shape, variant, places, p='d'):
    """An object (disk, phone, printer…) from src/devices in the folder colours, with no rim."""
    c = places['colours'][variant]
    src = (ROOT / 'src' / 'devices' / f'{shape}.svg').read_text()
    defs = (_grad(f'{p}b', c['front'], 30, 40, 226, 224) + _grad(f'{p}k', c['back'], 30, 40, 226, 224)
            + _grad(f'{p}m', METAL, 128, 40, 128, 224) + _grad(f'{p}c', SCREEN, 60, 40, 200, 200)
            + _grad(f'{p}p', PAPER['light'], 128, 30, 128, 230)
            + f'<filter id="{p}s" x="-10%" y="-10%" width="120%" height="130%">'
              f'<feDropShadow dx="0" dy="4" stdDeviation="4" flood-color="#0b0820" flood-opacity="0.28"/></filter>')
    for token, paint in (('#BODY', f'url(#{p}b)'), ('#DARK', f'url(#{p}k)'), ('#METAL', f'url(#{p}m)'),
                         ('#SCREEN', f'url(#{p}c)'), ('#PAPER', f'url(#{p}p)'), ('#HI', '#ffffff'),
                         ('#INK', c['emblem']), ('#LED', '#7ff5ff')):
        src = src.replace(token, paint)
    return f'<defs>{defs}</defs><g filter="url(#{p}s)">{src}</g>'


PAGE = 'M62 26h90l54 54v136a16 16 0 0 1-16 16H62a16 16 0 0 1-16-16V42a16 16 0 0 1 16-16Z'
FOLD = 'M152 26v40a14 14 0 0 0 14 14h40Z'
BAND = 'M46 192h160v24a16 16 0 0 1-16 16H62a16 16 0 0 1-16-16Z'
BAND_THIN = 'M46 208h160v8a16 16 0 0 1-16 16H62a16 16 0 0 1-16-16Z'


def document(glyph, family, variant, p='m', colours=None, band='full', box=(74, 72, 104)):
    """A paper page with a folded corner, an emblem in the family gradient and a band at the foot.

    colours: a type's own {'light': [...], 'dark': [...]} gradient. The page is light in both variants, so the dark
    one is the deeper pair, not a paler one. band 'thin' leaves room for a larger emblem in box (x, y, size)."""
    fam = colours[variant] if colours else family['light']
    defs = (_grad(f'{p}p', PAPER[variant], 128, 26, 128, 232) + _grad(f'{p}g', [fam[0], fam[-1]], 60, 60, 200, 232)
            + f'<filter id="{p}s" x="-10%" y="-10%" width="120%" height="130%">'
              f'<feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#0b0820" flood-opacity="0.30"/></filter>')
    out = (f'<defs>{defs}</defs><g filter="url(#{p}s)"><path d="{PAGE}" fill="url(#{p}p)"/></g>'
           f'<path d="{BAND_THIN if band == "thin" else BAND}" fill="url(#{p}g)"/>'
           f'<path d="{FOLD}" fill="url(#{p}g)" opacity="0.55"/>')
    if glyph:
        out += _emblem(glyph, f'url(#{p}g)', f'{p}e', box=tuple(box))
    return out
