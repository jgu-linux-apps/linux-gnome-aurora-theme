#!/usr/bin/env python3
"""Render a review sheet of catalog icons on the Aurora panel colours.

  tools/sheet.py --from 216 --out build/batch.png
Each icon is shown at 96, 48 and 24 px, dark variant on the dark panel
and light variant on the light panel, with its first name under it.
"""
import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import compose, load, accent_of, ROOT  # noqa: E402

BACKS = (('dark', '#1e173c', '#ecebff'), ('light', '#c0b4e6', '#1f1a3a'))
COLS = 10
CELL_W, CELL_H = 150, 190


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--from', dest='start', type=int, default=0, help='first catalog index')
    ap.add_argument('--to', dest='end', type=int, default=None, help='one past the last index')
    ap.add_argument('--out', type=Path, default=ROOT / 'build' / 'batch.png')
    ap.add_argument('--longtail', type=int, default=0, metavar='N',
                    help='instead of the catalog: N long-tail icons (monograms and category glyphs), picked at random')
    args = ap.parse_args()
    palette, catalog, glyphs = load()
    icons = catalog[args.start:args.end]
    if args.longtail:
        import random
        import longtail
        from build import PAPIRUS_APPS
        letters = longtail.load_letters()
        taken = {n for ic in catalog for n in ic['names']}
        items = longtail.plan(PAPIRUS_APPS, taken)
        random.seed(7)
        icons = []
        for names, kind, value, family in random.sample(items, min(args.longtail, len(items))):
            key = value if kind == 'glyph' else f'letter-{value}'
            glyphs.setdefault(key, longtail.letter_glyph(value, letters) if kind == 'letter' else glyphs[value])
            icons.append({'glyph': key, 'family': family, 'names': names})
    rows = (len(icons) + COLS - 1) // COLS
    block = rows * CELL_H + 20
    parts = []
    for b, (variant, bg, fg) in enumerate(BACKS):
        y0 = b * block
        parts.append(f'<rect x="0" y="{y0}" width="{COLS * CELL_W}" height="{block}" fill="{bg}"/>')
        for i, ic in enumerate(icons):
            x = (i % COLS) * CELL_W + 10
            y = y0 + (i // COLS) * CELL_H + 14
            fam = palette['families'][ic['family']]
            for size, dx, dy in ((96, 0, 0), (48, 100, 0), (24, 100, 56)):
                inner = compose(glyphs[ic['glyph']], fam, variant, palette,
                                prefix=f'{variant}{i}s{size}', accent=accent_of(ic, palette))
                parts.append(f'<svg x="{x + dx}" y="{y + dy}" width="{size}" height="{size}" '
                             f'viewBox="0 0 256 256">{inner}</svg>')
            label = ic['names'][0].split('.')[-1][:20]
            parts.append(f'<text x="{x}" y="{y + 122}" fill="{fg}" font-family="sans-serif" '
                         f'font-size="12">{label}</text>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{COLS * CELL_W}" height="{2 * block}">'
           + ''.join(parts) + '</svg>')
    tmp = args.out.with_suffix('.svg')
    tmp.write_text(svg)
    subprocess.run(['rsvg-convert', '-o', str(args.out), str(tmp)], check=True)
    tmp.unlink()
    print(f'{len(icons)} icons -> {args.out}')


if __name__ == '__main__':
    main()
