#!/usr/bin/env python3
"""Render the Aurora Theme promo poster from nested-session screenshots (tools/nested/run.sh).

    python3 mockups/make_poster.py SHOTS_DIR OUT.png

SHOTS_DIR holds the run folders: shell-dark-a, shell-light-a, apps-dark, apps-light, lock-dark, lock-light
(each with shots/). Wallpapers come from wallpapers/, icons from the installed Aurora icon themes.
Never feed it shots that show a Wi-Fi name, a person's photo or name: the lock screen is cut above the avatar.
"""
import io
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter

ROOT = Path(__file__).resolve().parent.parent
SHOTS = Path(sys.argv[1])
OUT = Path(sys.argv[2])
W, H = 2400, 2880
FONT = '/usr/share/fonts/truetype/ubuntu/UbuntuSans[wdth,wght].ttf'

LIGHT_A, LIGHT_B = np.array([246, 243, 255]), np.array([222, 213, 252])
DARK_A, DARK_B = np.array([30, 20, 70]), np.array([10, 8, 30])
NAVY = (27, 22, 54)


def font(size, weight='Regular'):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_name(weight)
    except (OSError, ValueError):
        pass
    return f


def background():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    # the seam runs from the top right to the bottom left, a little wavy: light above, dark below
    d = (x / W) * 0.55 + (y / H) - 0.62 + 0.035 * np.sin(x / W * 5.2 + 0.6)
    t = np.clip((d + 0.16) / 0.32, 0, 1)
    t = t * t * (3 - 2 * t)
    light = LIGHT_A + (LIGHT_B - LIGHT_A) * (y / H)[..., None]
    dark = DARK_A + (DARK_B - DARK_A) * (y / H)[..., None]
    img = light * (1 - t[..., None]) + dark * t[..., None]
    # aurora glow along the seam
    glow = np.zeros((H, W, 3), np.float32)
    rng = np.random.default_rng(7)
    for i in range(16):
        cx = rng.uniform(-0.1, 1.1) * W
        cy = (0.62 - 0.55 * cx / W - 0.035 * np.sin(cx / W * 5.2 + 0.6)) * H + rng.uniform(-120, 120)
        col = np.array([139, 92, 246]) if i % 3 else np.array([34, 184, 230])
        r = rng.uniform(180, 380)
        glow += col * (0.42 * np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * r * r)))[..., None]
    img = img + glow * (0.35 + 0.65 * t[..., None])
    img += rng.normal(0, 1.2, img.shape)          # a little grain against banding
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)), t


def rounded(img, radius):
    mask = Image.new('L', img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, img.width - 1, img.height - 1), radius, fill=255)
    out = img.convert('RGBA')
    out.putalpha(mask)
    return out


def paste_card(canvas, img, xy, radius=26, shadow=40, rim=(255, 255, 255, 70)):
    card = rounded(img, radius)
    sh = Image.new('RGBA', (card.width + 2 * shadow, card.height + 2 * shadow), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((shadow, shadow + 14, shadow + card.width, shadow + card.height + 14),
                                         radius, fill=(8, 4, 30, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(shadow / 2))
    canvas.alpha_composite(sh, (xy[0] - shadow, xy[1] - shadow))
    canvas.alpha_composite(card, xy)
    ImageDraw.Draw(canvas).rounded_rectangle((xy[0], xy[1], xy[0] + card.width - 1, xy[1] + card.height - 1),
                                             radius, outline=rim, width=2)


def glass(canvas, box, radius, dark):
    x0, y0, x1, y1 = box
    region = canvas.crop(box).filter(ImageFilter.GaussianBlur(24))
    tint = Image.new('RGBA', region.size, (24, 16, 60, 120) if dark else (255, 255, 255, 120))
    region.alpha_composite(tint)
    paste = rounded(region.convert('RGB'), radius)
    canvas.alpha_composite(paste, (x0, y0))
    ImageDraw.Draw(canvas).rounded_rectangle(box, radius, outline=(255, 255, 255, 60 if dark else 160), width=2)


def shot(run, name, crop=None, size=None):
    img = Image.open(SHOTS / run / 'shots' / f'{name}.png').convert('RGB')
    if crop:
        img = img.crop(crop)
    if size:
        img = img.resize(size, Image.LANCZOS)
    return img


def icon(theme, name, size):
    svg = Path(f'/usr/share/icons/{theme}/scalable/apps/{name}.svg')
    png = subprocess.run(['rsvg-convert', '-w', str(size), '-h', str(size), str(svg)], capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(png)).convert('RGBA')


def pill(draw, xy, text, f, dark):
    x, y = xy
    w = draw.textlength(text, font=f) + 44
    h = f.size + 26
    draw.rounded_rectangle((x, y, x + w, y + h), h // 2, fill=(30, 22, 70, 170) if dark else (255, 255, 255, 190),
                           outline=(255, 255, 255, 70) if dark else (139, 92, 246, 90), width=2)
    draw.text((x + 22, y + 11), text, font=f, fill=(255, 255, 255) if dark else NAVY)
    return x + w


def main():
    bg, t = background()
    canvas = bg.convert('RGBA')
    d = ImageDraw.Draw(canvas)

    # header, on the light side
    d.text((120, 110), 'Aurora Theme', font=font(150, 'Bold'), fill=NAVY)
    d.text((126, 285), 'for GNOME Shell', font=font(64, 'Medium'), fill=(90, 70, 170))
    d.text((126, 380), 'Blurred glass for the whole desktop, in light and dark, always in sync.',
           font=font(40), fill=(60, 50, 110))
    x = 126
    for chip in ['Top bar & menus', 'Quick Settings', 'Lock & login screen', 'GTK apps', 'Icons', 'Wallpapers']:
        x = pill(d, (x, 465), chip, font(30, 'Medium'), False) + 16

    # hero: the same desktop, light and dark
    hero = (1120, 630)
    paste_card(canvas, shot('shell-light-a', '03-calendar-notification', size=hero), (110, 600))
    paste_card(canvas, shot('shell-dark-a', '03-calendar-notification', size=hero), (1170, 860))
    d.text((150, 1260), 'Light', font=font(44, 'Bold'), fill=NAVY)
    d.text((2195, 800), 'Dark', font=font(44, 'Bold'), fill=(255, 255, 255))

    # three surfaces
    row_y, tile = 1640, (680, 383)
    tiles = [
        (shot('lock-dark', '01-lock-clock', crop=(470, 100, 1450, 651), size=tile), 'Lock screen'),
        (shot('apps-light', '02-files-menu', size=tile), 'Apps in Aurora'),
        (shot('apps-dark', '02-files-menu', size=tile), 'Menus with real blur'),
    ]
    for i, (img, label) in enumerate(tiles):
        x = 150 + i * 730
        paste_card(canvas, img, (x, row_y), radius=22, shadow=30)
        lx = x + 20
        pill(d, (lx, row_y + tile[1] + 22), label, font(32, 'Medium'), True)

    # icons
    iy = 2180
    glass(canvas, (150, iy, 2250, iy + 360), 34, True)
    d = ImageDraw.Draw(canvas)
    d.text((200, iy + 36), 'Aurora Icons', font=font(52, 'Bold'), fill=(255, 255, 255))
    d.text((200, iy + 104), 'Over 8,000 app names, in a light and a dark set', font=font(32), fill=(210, 200, 255))
    names = ['org.gnome.Nautilus', 'org.gnome.Settings', 'org.gnome.Calendar', 'org.gnome.Weather', 'org.gnome.Maps',
             'org.gnome.Music', 'org.gnome.Epiphany', 'org.gnome.TextEditor', 'org.gnome.Ptyxis', 'org.gnome.Loupe',
             'org.gnome.Software', 'org.gnome.clocks', 'org.gnome.Calculator', 'firefox']
    for i, n in enumerate(names[:7]):
        canvas.alpha_composite(icon('Aurora-Icons-Dark', n, 118), (950 + i * 184, iy + 40))
    for i, n in enumerate(names[7:]):
        canvas.alpha_composite(icon('Aurora-Icons-Light', n, 118), (950 + i * 184, iy + 196))
    d.text((200, iy + 226), 'Dark set, top row', font=font(30, 'Medium'), fill=(210, 200, 255))
    d.text((200, iy + 276), 'Light set, bottom row', font=font(30, 'Medium'), fill=(210, 200, 255))

    # wallpapers, each a light/dark pair cut on the diagonal
    wy, ww, wh = 2620, 300, 169
    d = ImageDraw.Draw(canvas)
    d.text((150, wy - 6), 'Five wallpapers', font=font(44, 'Bold'), fill=(255, 255, 255))
    d.text((150, wy + 52), 'each switches with the style', font=font(30), fill=(210, 200, 255))
    yy, xx = np.mgrid[0:wh, 0:ww]
    cut = Image.fromarray(((xx / ww + yy / wh) > 1.0).astype(np.uint8) * 255)
    for i, m in enumerate(['aurora', 'waves', 'fjord', 'silk', 'mist']):
        light = Image.open(ROOT / 'wallpapers' / f'aurora-{m}-light.jpg').convert('RGB').resize((ww, wh), Image.LANCZOS)
        dark = Image.open(ROOT / 'wallpapers' / f'aurora-{m}-dark.jpg').convert('RGB').resize((ww, wh), Image.LANCZOS)
        light.paste(dark, (0, 0), cut)
        paste_card(canvas, light, (660 + i * 322, wy - 20), radius=18, shadow=22)

    d = ImageDraw.Draw(canvas)
    foot = 'GNOME 51  ·  Ubuntu 26.10  ·  Wayland  ·  JGu Linux Apps'
    f = font(30, 'Medium')
    d.text(((W - d.textlength(foot, font=f)) / 2, H - 90), foot, font=f, fill=(200, 190, 255))
    canvas.convert('RGB').save(OUT, quality=95)
    print(OUT)


main()
