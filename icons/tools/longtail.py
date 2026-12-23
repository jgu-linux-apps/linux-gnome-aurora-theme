"""The long tail: an Aurora icon for every Papirus app icon that catalog.json does not draw.

A Papirus icon is one real file with many names (symlinks). Each such group gets
  a glyph of src/longtail.json, when one of the words of its names matches a rule, or else
  an Aurora monogram: the first letter of its name, in a colour picked from the name (games: the games colour).
"""
import json
import os
import re
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'src'
# reverse-DNS parts and desktop prefixes that say nothing about the app
SKIP = {'org', 'com', 'net', 'io', 'de', 'fr', 'it', 'eu', 'me', 'app', 'apps', 'dev', 'github', 'gitlab', 'sourceforge',
        'kde', 'gnome', 'xfce', 'xfce4', 'mate', 'cinnamon', 'cs', 'lxqt', 'lxde', 'budgie', 'elementary', 'desktop',
        'client', 'linux', 'qt', 'gtk', 'icon', 'logo', 'distributor', 'appimagekit', 'flathub', 'x', 'the'}
FAMILIES = ['aurora', 'teal', 'ocean', 'mint', 'dusk', 'ember', 'rose', 'gold', 'violet']


def words(name):
    name = re.sub(r'([a-z])([A-Z])', r'\1 \2', name)
    return [w for w in re.split(r'[^A-Za-z0-9]+', name.lower()) if w]


def letter(names):
    """The letter of a group: from its most readable name (no reverse-DNS, no Steam number)."""
    def score(n):
        # the name itself breaks ties: a set's order changes with Python's hash seed, so the build would not repeat
        return (n.startswith(('steam_icon_', 'lutris_')), n.count('.'), len(n), n)
    for n in sorted(names, key=score):
        for w in words(n.replace('distributor-logo-', '')):
            if w not in SKIP and not w.isdigit() or (w.isdigit() and len(w) < 3 and w != '0' * len(w)):
                return w[0].upper()
            if w.isdigit() and len(w) < 3:
                return w[0]
    return None


def groups(papirus_apps):
    by_file = {}
    for f in papirus_apps.iterdir():
        if f.suffix == '.svg':
            by_file.setdefault(os.path.realpath(f), set()).add(f.stem)
    return [by_file[k] for k in sorted(by_file)]


def plan(papirus_apps, taken):
    """Return (names, kind, value, family) for every Papirus group with no name taken yet.

    kind is 'glyph' (value: a glyph name) or 'letter' (value: one character)."""
    cfg = json.loads((SRC / 'longtail.json').read_text())
    rules = [(set(r['words']), r['glyph'], r['family']) for r in cfg['rules']]
    games = cfg['games']
    fixed = cfg.get('names', {})
    out = []
    for names in groups(papirus_apps):
        if names & taken:
            continue
        ordered = sorted(names, key=lambda n: (n.count('.'), n.startswith(('steam_icon_', 'lutris_')), n))
        hit = next((fixed[n] for n in ordered if n in fixed), None)
        if hit:
            out.append((ordered, 'glyph', hit[0], hit[1]))
            continue
        if any(n.startswith(tuple(games['prefixes'])) for n in names):
            ch = letter(names) or 'G'
            out.append((ordered, 'letter', ch, games['family']))
            continue
        ws = {w for n in names for w in words(n)} - SKIP
        rule = next(((g, f) for ws_rule, g, f in rules if ws & ws_rule), None)
        if rule:
            out.append((ordered, 'glyph', rule[0], rule[1]))
            continue
        ch = letter(names) or 'A'
        fam = FAMILIES[zlib.crc32(ordered[0].encode()) % len(FAMILIES)]
        out.append((ordered, 'letter', ch, fam))
    return out


def letter_glyph(ch, letters):
    return f'<path d="{letters[ch]}" fill="#MAIN"/>'


def load_letters():
    return json.loads((SRC / 'letters.json').read_text())['letters']
