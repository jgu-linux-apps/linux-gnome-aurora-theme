#!/usr/bin/env python3
"""Mockup: the Aurora home folders in a Files window, light and dark, variant A (current) and B (closer to macOS)."""
import copy
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from build import load  # noqa: E402
from places import load_places, folder, trash  # noqa: E402

FOLDERS = [('user-home', 'home', 'Katalog domowy'), ('user-desktop', 'monitor', 'Pulpit'),
           ('folder-documents', 'page-lines', 'Dokumenty'), ('folder-download', 'download', 'Pobrane'),
           ('folder-music', 'note', 'Muzyka'), ('folder-pictures', 'picture', 'Obrazy'),
           ('folder-videos', 'film', 'Wideo'), ('folder-projects', 'code-brackets', 'Projekty'),
           ('folder-templates', 'layers', 'Szablony'), ('folder-publicshare', 'person', 'Publiczny'),
           ('folder', None, 'macOS-wspolny'), ('trash', None, 'Kosz')]
SIDEBAR = ['Katalog domowy', 'Ostatnio używane', 'Ulubione', 'Sieć', 'Kosz', '', 'Dokumenty', 'Muzyka',
           'Obrazy', 'Wideo', 'Projekty', 'Pobrane']
WINDOW = {  # Aurora GTK colours (extension/gtk/colors-*.css)
    'light': {'bg': '#e2dbf6', 'side': '#d8d0f0', 'head': '#d4cbef', 'fg': '#1f1a3a', 'dim': '#5b5480', 'sel': '#c6bce9', 'desk': '#b9acdf'},
    'dark': {'bg': '#1b1636', 'side': '#201a3e', 'head': '#231c44', 'fg': '#ecebff', 'dim': '#a49fc8', 'sel': '#2e2658', 'desk': '#0f0c22'},
}
B_COLOURS = {
    'dark': {'back': ['#5a63e0', '#3f86d8'], 'front': ['#8a96ff', '#62a9f4'], 'emblem': '#1b2266', 'lip': 0.16, 'depth': 0.55},
    'light': {'back': ['#7d86f0', '#5d9ee8'], 'front': ['#a8b2ff', '#80bdf9'], 'emblem': '#2a3591', 'lip': 0.42, 'depth': 0.62},
}
W, H = 820, 560


def window(x, y, variant, places, glyphs, title, p):
    c = WINDOW[variant]
    out = [f'<g transform="translate({x} {y})">',
           f'<rect width="{W}" height="{H}" rx="14" fill="{c["bg"]}"/>',
           f'<path d="M14 0h196v{H}H14a14 14 0 0 1-14-14V14A14 14 0 0 1 14 0Z" fill="{c["side"]}"/>',
           f'<text x="105" y="34" text-anchor="middle" font-size="15" font-weight="700" fill="{c["fg"]}">Pliki</text>',
           f'<rect x="226" y="14" width="420" height="32" rx="9" fill="{c["head"]}"/>',
           f'<text x="246" y="35" font-size="14" font-weight="600" fill="{c["fg"]}">⌂  Katalog domowy</text>']
    for i, cl in enumerate(('#ff6b6b', '#ffd166', '#5ad17a')):
        out.append(f'<circle cx="{W - 70 + i * 22}" cy="30" r="7" fill="{c["dim"]}" opacity="0.45"/>')
    yy = 70
    for i, s in enumerate(SIDEBAR):
        if not s:
            out.append(f'<rect x="16" y="{yy + 2}" width="178" height="1" fill="{c["dim"]}" opacity="0.3"/>')
            yy += 14
            continue
        if i == 0:
            out.append(f'<rect x="10" y="{yy - 18}" width="190" height="30" rx="8" fill="{c["sel"]}"/>')
        out.append(f'<text x="28" y="{yy + 2}" font-size="14" fill="{c["fg"]}">{s}</text>')
        yy += 34
    out.append(f'<text x="226" y="{H - 16}" font-size="12" fill="{c["dim"]}">{title}</text>')
    gx, gy, cw, ch = 236, 66, 146, 152
    for i, (name, emblem, label) in enumerate(FOLDERS):
        cx, cy = gx + (i % 4) * cw, gy + (i // 4) * ch
        if i == 0:
            out.append(f'<rect x="{cx - 4}" y="{cy - 4}" width="{cw - 14}" height="{ch - 10}" rx="12" fill="{c["sel"]}"/>')
        inner = trash(False, variant, places, f'{p}{i}') if name == 'trash' else folder(glyphs.get(emblem), variant, places, f'{p}{i}')
        out.append(f'<svg x="{cx + 11}" y="{cy}" width="110" height="110" viewBox="0 0 256 256">{inner}</svg>')
        out.append(f'<text x="{cx + 66}" y="{cy + 126}" text-anchor="middle" font-size="13" fill="{c["fg"]}">{label}</text>')
    out.append('</g>')
    return ''.join(out)


def main():
    _, _, glyphs = load()
    a = load_places()
    b = copy.deepcopy(a)
    b['colours'] = B_COLOURS
    pad = 36
    total_w, total_h = 2 * W + 3 * pad, 2 * H + 3 * pad + 60
    parts = [f'<rect width="{total_w}" height="{total_h}" fill="#8f82c9"/>',
             f'<rect y="{total_h // 2 + 18}" width="{total_w}" height="{total_h // 2}" fill="#14102a"/>']
    rows = (('A — obecna Aurora (gradient fiolet → cyjan)', a, 'a'), ('B — bliżej macOS (spokojny barwinek, jeden ton)', b, 'b'))
    for r, (title, places, key) in enumerate(rows):
        for col, variant in enumerate(('light', 'dark')):
            x = pad + col * (W + pad)
            y = pad + 30 + r * (H + pad + 30)
            parts.append(window(x, y, variant, places, glyphs,
                                f'{title} · motyw {"jasny" if variant == "light" else "ciemny"}', f'{key}{variant}'))
        parts.append(f'<text x="{pad}" y="{pad + 18 + r * (H + pad + 30)}" font-size="18" font-weight="700" '
                     f'fill="{"#1f1a3a" if r == 0 else "#ecebff"}">{title}</text>')
    out = ROOT / 'build' / 'mockup-home-folders.png'
    svg = out.with_suffix('.svg')
    svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="{total_h}" '
                   f'font-family="Cantarell, sans-serif">{"".join(parts)}</svg>')
    subprocess.run(['rsvg-convert', '-o', str(out), str(svg)], check=True)
    svg.unlink()
    print(out)


if __name__ == '__main__':
    main()
