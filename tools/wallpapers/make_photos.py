#!/usr/bin/env python3
"""Render the Aurora photo wallpapers: real photographs from Wikimedia Commons, each graded into a light and a dark
version of the same place.

Every photo here is public domain, CC0 or CC BY-SA, so it may ship in the package (credits in README.md and in the
package's copyright file; the graded versions of CC BY-SA photos are CC BY-SA too). A night photo keeps its night for
the dark style and is lifted into a soft, hazy dawn for the light style; a day photo keeps its day (brightness capped,
so it does not glare) and is turned into a cool night for the dark style. Greens, golds and blues, never violet, so
the violet glass of the Shell stands out on them.

The originals are not in the repository: --fetch downloads them (about 25 MB) into the cache folder.

    python3 tools/wallpapers/make_photos.py --fetch               # 3840x2160 JPEGs into wallpapers/
    python3 tools/wallpapers/make_photos.py --width 1920 --out /tmp/x --sheet
"""
import argparse
import os
import sys
import time
import urllib.request

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_scenes import sheet  # noqa: E402

COMMONS = "https://upload.wikimedia.org/wikipedia/commons/"
# name: title, Commons file path, credit, licence, kind (night/day), vertical crop focus (0 top .. 1 bottom)
PHOTOS = {
    "hebgen": ("Aurora Hebgen Lake",
               "4/42/Aurora_borealis_at_Earthquake_Lake_May_10_2024_Hebgen_Lake_RD_CGNF_USDA_FS_photo_by_Ellen_Butler"
               "_DSC_7719_%2854147742447%29.jpg",
               "Ellen Butler, USDA Forest Service, Northern Region", "Public domain", "night", 0.45),
    "bearlake": ("Aurora Bear Lake",
                 "6/63/The_Aurora_Borealis_or_Northern_Lights_shine_above_Bear_Lake_in_Alaska_050910-F-MS415-009.jpg",
                 "SSgt Joshua Strang, U.S. Air Force", "Public domain", "night", 0.5),
    "abisko": ("Aurora Abisko", "a/a6/Aurora_in_Abisko_near_Tornetr%C3%A4sk.jpg",
               "Pavel.shyshkouski", "CC BY-SA 4.0", "night", 0.5),
    "oksfjord": ("Aurora Øksfjord",
                 "7/7f/Low_sunlight_at_%C3%98ksfjorden_in_Loppa%2C_Troms_og_Finnmark%2C_Norway%2C_2022_August.jpg",
                 "Ximonic (Simo Räsänen)", "CC BY-SA 4.0", "day", 0.5),
    "brofjord": ("Aurora Brofjord", "8/8c/Moon_and_clouds_over_Brofjorden_2.jpg",
                 "W.carter", "CC0", "dusk", 0.5),
}
CACHE = os.path.join(os.path.expanduser("~"), ".cache", "aurora-theme-photos")
LUMA = np.array([0.2126, 0.7152, 0.0722], np.float32)


def fetch(name):
    path = os.path.join(CACHE, name + ".jpg")
    if os.path.exists(path):
        return path
    os.makedirs(CACHE, exist_ok=True)
    req = urllib.request.Request(COMMONS + PHOTOS[name][1], headers={"User-Agent": "aurora-theme-wallpapers/1.0"})
    for k in range(5):
        try:
            data = urllib.request.urlopen(req, timeout=120).read()
            break
        except OSError as e:
            print(name, e, file=sys.stderr)
            time.sleep(10 * (k + 1))
    else:
        raise SystemExit(f"could not download {name}")
    with open(path + ".part", "wb") as f:
        f.write(data)
    os.replace(path + ".part", path)
    return path


def crop(im, w, h, focus):
    r = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    x = (im.width - w) // 2
    y = int((im.height - h) * focus)
    return np.asarray(im.crop((x, y, x + w, y + h)), np.float32) / 255


def luma(a):
    return a @ LUMA


def saturate(a, s):
    y = luma(a)[..., None]
    return y + (a - y) * s


def to_mean(a, target, only_down=False):
    """Scale towards a mean luminance (in linear-ish gain), the cap that keeps a light version from glaring."""
    m = float(luma(a).mean())
    if only_down and m <= target:
        return a
    return a * (target / max(m, 1e-4))


def night_light(a):
    """A night photo as a soft dawn: smooth the sensor noise, open the shadows, a cool haze, less colour."""
    a = gaussian_filter(a, sigma=(1.2, 1.2, 0))
    a = np.clip(a, 0, 1) ** 0.6                         # open the shadows; the aurora keeps its colour
    a = a * 0.88 + np.array([0.80, 0.83, 0.86], np.float32) * 0.12
    a = saturate(a, 0.85)
    return np.clip(to_mean(a, 0.44), 0, 0.92)


def night_dark(a):
    a = saturate(a, 1.05)
    return to_mean(a, 0.20, only_down=True)


def day_light(a):
    return to_mean(a, 0.52, only_down=True)


def day_dark(a, strength=1.0):
    """Day for night: less colour, a cool blue cast, darker mid-tones; the brightest lights still glow."""
    a = saturate(a, 0.70)
    a = a * np.array([0.62, 0.74, 1.0], np.float32)
    a = np.clip(a, 0, 1) ** (1 + 0.35 * strength)
    return to_mean(a, 0.17)


def grade(a, kind):
    if kind == "night":
        return night_light(a), night_dark(a)
    if kind == "dusk":        # already blue hour: the light one a little lifted, the dark one deeper
        lit = to_mean(1 - (1 - a) ** 1.4, 0.40)
        return lit, day_dark(a, 0.6)
    return day_light(a), day_dark(a)


def img(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--width", type=int, default=3840)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "..", "wallpapers"))
    ap.add_argument("--only", nargs="*", choices=PHOTOS)
    ap.add_argument("--fetch", action="store_true", help=f"download missing originals into {CACHE}")
    ap.add_argument("--sheet", action="store_true", help="also write sheet.jpg: every pair under a mock panel and dock")
    args = ap.parse_args()
    w = args.width
    h = w * 9 // 16
    os.makedirs(args.out, exist_ok=True)
    pairs = []
    for name in args.only or PHOTOS:
        title, _, _, _, kind, focus = PHOTOS[name]
        src = fetch(name) if args.fetch else os.path.join(CACHE, name + ".jpg")
        if not os.path.exists(src):
            raise SystemExit(f"missing {src}: run with --fetch")
        a = crop(Image.open(src).convert("RGB"), w, h, focus)
        ims = dict(zip(("light", "dark"), map(img, grade(a, kind))))
        for mode, im in ims.items():
            path = os.path.join(args.out, f"aurora-{name}-{mode}.jpg")
            im.save(path, quality=92, subsampling=0, optimize=True)
            print(path)
        pairs.append((title, ims["light"], ims["dark"]))
    if args.sheet:
        sheet(pairs, os.path.join(args.out, "sheet.jpg"), "Aurora Theme: photo wallpapers (light | dark)")


if __name__ == "__main__":
    main()
