#!/usr/bin/env python3
"""Render places icons on the Aurora window colours.

  tools/places_sheet.py [out.png] [places|files]
places: folders and trash; files: devices and file types.
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import load, ROOT  # noqa: E402
from places import load_places, folder, trash, device, document, load_json  # noqa: E402

BACKS = (('dark', '#1b1636', '#ecebff'), ('light', '#e2dbf6', '#1f1a3a'))


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'build' / 'places.png'
    places = load_places()
    _, _, glyphs = load()
    items = [(f['names'][0], lambda v, p, f=f: folder(glyphs.get(f['emblem']), v, places, p)) for f in places['folders']]
    items += [('user-trash', lambda v, p: trash(False, v, places, p)), ('user-trash-full', lambda v, p: trash(True, v, places, p))]
    what = sys.argv[2] if len(sys.argv) > 2 else 'places'
    if what == 'files':
        palette = load()[0]
        items = [(d['names'][0], lambda v, p, d=d: device(d['shape'], v, places, p)) for d in load_json('devices.json')['devices']]
        items += [(t['key'], lambda v, p, t=t: document(glyphs.get(t['glyph']), palette['families'][t['family']], v, p,
                                                            colours=t.get('colours'), band=t.get('band', 'full'),
                                                            box=t.get('box', (74, 72, 104))))
                  for t in load_json('mimetypes.json')['types']]
    cols, cw, ch = 10, 150, 170
    rows = (len(items) + cols - 1) // cols
    block = rows * ch + 16
    parts = []
    for b, (variant, bg, fg) in enumerate(BACKS):
        y0 = b * block
        parts.append(f'<rect y="{y0}" width="{cols * cw}" height="{block}" fill="{bg}"/>')
        for i, (name, make) in enumerate(items):
            x, y = (i % cols) * cw + 10, y0 + (i // cols) * ch + 12
            for size, dx, dy in ((96, 0, 0), (48, 100, 0), (24, 100, 56), (16, 128, 60)):
                parts.append(f'<svg x="{x + dx}" y="{y + dy}" width="{size}" height="{size}" viewBox="0 0 256 256">'
                             f'{make(variant, f"{variant}{i}s{size}")}</svg>')
            parts.append(f'<text x="{x}" y="{y + 120}" fill="{fg}" font-family="sans-serif" font-size="12">{name[:20]}</text>')
    svg = out.with_suffix('.svg')
    svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{cols * cw}" height="{2 * block}">{"".join(parts)}</svg>')
    subprocess.run(['rsvg-convert', '-o', str(out), str(svg)], check=True)
    svg.unlink()
    print(f'{len(items)} places -> {out}')


if __name__ == '__main__':
    main()
