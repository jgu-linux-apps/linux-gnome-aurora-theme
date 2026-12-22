#!/usr/bin/env python3
"""Render the Aurora "scene" wallpapers: quiet, desaturated, photo-like landscapes and textures.

Unlike the violet motifs in make_wallpapers.py, these stay neutral (sand, slate, fog, stone), so the violet
glass of the Shell stands out on them instead of blending in. Each scene is one place in two lights: day for
the light style, night for the dark style. Everything is drawn from code with fixed seeds (no photos).

    python3 tools/wallpapers/make_scenes.py                       # 3840x2160 JPEGs into wallpapers/
    python3 tools/wallpapers/make_scenes.py --width 1920 --out /tmp/x --sheet
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_wallpapers import Canvas, finish, hexc, ramp, screen, smoothstep, wave1d  # noqa: E402

# slate and pines (still drawable below) left the package in 0.5.7, so they are no longer drawn by default
SCENES = ("dunes", "ridges", "tide")
TITLES = {"dunes": "Aurora Dunes", "ridges": "Aurora Ridges", "tide": "Aurora Tide",
          "slate": "Aurora Slate", "pines": "Aurora Pines"}


# ---------------------------------------------------------------- noise

def fbm2(c, seed, cells, octaves=5, pers=0.5, sx=1.0, sy=1.0):
    """2-D value noise (bicubic-upsampled white noise), about unit variance. sx/sy stretch it."""
    rng = np.random.default_rng(seed)
    out = np.zeros((c.h, c.w), np.float32)
    amp, tot = 1.0, 0.0
    for k in range(octaves):
        f = cells * 2 ** k
        ny, nx = max(2, int(round(f * sy))) + 2, max(2, int(round(f * c.a * sx))) + 2
        r = rng.standard_normal((ny, nx)).astype(np.float32)
        out += amp * np.asarray(Image.fromarray(r, "F").resize((c.w, c.h), Image.BICUBIC))
        tot += amp * amp
        amp *= pers
    return out / np.sqrt(tot) / 0.8


def fbm1(c, seed, cells, octaves=6, pers=0.55):
    """1-D value noise across the width, shape (1, w), about unit variance."""
    rng = np.random.default_rng(seed)
    out = np.zeros(c.w, np.float32)
    amp, tot = 1.0, 0.0
    for k in range(octaves):
        n = max(2, int(round(cells * 2 ** k))) + 2
        r = rng.standard_normal((1, n)).astype(np.float32)
        out += amp * np.asarray(Image.fromarray(r, "F").resize((c.w, 1), Image.BICUBIC))[0]
        tot += amp * amp
        amp *= pers
    return (out / np.sqrt(tot) / 0.8)[None, :]


def mix(a, b, t):
    t = np.asarray(t, np.float32)
    if t.ndim == 2:
        t = t[..., None]
    return a * (1 - t) + b * t


def sky(c, top, mid, low, hz):
    return ramp(np.broadcast_to(c.v, (c.h, c.w)) / hz, [(0, top), (0.65, mid), (1, low)])


def night_stars(c, seed, n_per_mpx=90, below=0.4):
    """Few, faint stars: the dark scenes are moonlit, not starry."""
    rng = np.random.default_rng(seed)
    n = int(n_per_mpx * c.w * c.h / 1e6)
    img = np.zeros((c.h, c.w), np.float32)
    img[rng.integers(0, c.h, n), rng.integers(0, c.w, n)] = rng.uniform(0.2, 1, n) ** 2
    img = gaussian_filter(img, max(0.5, 0.7 * c.w / 3840)) * (1 + 2 * (c.w / 3840) ** 2)
    return img * (1 - smoothstep(below * 0.5, below, c.v))


# ---------------------------------------------------------------- scenes

def s_dunes(c, dark):
    """Wind-carved sand dunes: crisp crests, sunlit windward slopes, shaded slip faces."""
    hz = 0.40
    V = np.broadcast_to(c.v, (c.h, c.w))
    U = np.broadcast_to(c.u, (c.h, c.w))
    if dark:
        img = sky(c, "#06080c", "#10141b", "#252b35", hz)
        img = screen(img, c.glow(0.74, 0.16, 0.30)[..., None] * hexc("#5a6577") * 0.35)
        img = img + night_stars(c, 7)[..., None] * 0.55
        lit, shade, haze = hexc("#4f5662"), hexc("#14171d"), hexc("#232831")
    else:
        img = sky(c, "#c3ccd4", "#dfe0dd", "#eee6da", hz)
        img = screen(img, c.glow(0.74, 0.30, 0.45)[..., None] * hexc("#fff8ec") * 0.45)
        lit, shade, haze = hexc("#dcc6a7"), hexc("#9c8673"), hexc("#ebe2d6")
    d = np.maximum(V - hz, 1e-3)
    Z = 0.11 / d                                   # depth along the ground
    X = (U - 0.5) * c.a * Z
    phase = (3.0 * Z + 0.32 * X + 0.55 * wave1d(0.45 * X + 0.08 * Z, 61, (0.6, 1.3, 2.3), 0.6)
             + 0.18 * wave1d(1.1 * X - 0.3 * Z, 67, (1.0, 2.2), 0.6)).astype(np.float32)
    p = phase % 1.0
    gy, gx = np.gradient(phase)
    gp = np.abs(gy) + np.abs(gx) + 1e-5            # phase change per pixel, for anti-aliasing
    a = 0.70                                       # the crest: windward 0..a, slip face a..1
    crest = smoothstep(a - 1.2 * gp, a + 1.2 * gp, p)
    litf = smoothstep(0.0, 0.16, p) * (1 - crest)
    bright = 0.62 + 0.38 * (p / a) ** 1.4
    lee = 1 + 0.35 * ((p - a) / (1 - a)) * crest   # a little bounce light at the foot of the slip face
    rip = 0.035 * np.sin(2 * np.pi * (phase * 13 + 0.6 * wave1d(3 * X, 71, (1.0, 2.0)))) * np.exp(-1.2 * Z)
    grain = 0.012 * fbm2(c, 73, 160, 2)
    ground = mix(shade * lee[..., None], lit * (bright + rip)[..., None], litf) * (1 + grain)[..., None]
    detail = 1 - smoothstep(0.06, 0.35, gp)        # far away, crests blur into an average tone
    avg = 0.55 * lit + 0.45 * shade
    ground = mix(avg + 0 * ground, ground, detail)
    fog = 1 - np.exp(-np.maximum(Z - 0.19, 0) * 0.45)
    ground = mix(ground, haze, fog)
    e = 1.0 / c.h
    img = mix(img, ground, smoothstep(hz - e, hz + e, V))
    return np.clip(img, 0, 1)


def ridge_layers(c, img, layers, fog_col, fog_k, seed, line):
    """Draw silhouettes far to near; after each one, fog settles in its lower part."""
    V = np.broadcast_to(c.v, (c.h, c.w))
    e = 1.0 / c.h
    for i, (base, amp, col, cells) in enumerate(layers):
        y = line(i, base, amp, cells)
        mask = smoothstep(y - e, y + e, V)
        img = mix(img, np.broadcast_to(hexc(col), img.shape), mask)
        fog = smoothstep(base - 0.10, base + 0.10, V) * fog_k[i]
        img = mix(img, np.broadcast_to(fog_col, img.shape), fog)
    return img


def s_ridges(c, dark):
    """Mountain ranges fading into valley fog, one behind the other."""
    if dark:
        img = sky(c, "#07090c", "#121620", "#232933", 0.55)
        img = screen(img, c.glow(0.30, 0.20, 0.035)[..., None] * hexc("#c3cad6") * 0.85)
        img = screen(img, c.glow(0.30, 0.20, 0.45)[..., None] * hexc("#3d4656") * 0.35)
        img = img + night_stars(c, 17, below=0.35)[..., None] * 0.5
        cols = ["#2b313b", "#232831", "#1c2028", "#161a20", "#111418", "#0b0d10", "#070809"]
        fog_col = hexc("#2a303a")
    else:
        img = sky(c, "#cdd4da", "#e4e6e6", "#efece6", 0.55)
        img = screen(img, c.glow(0.30, 0.26, 0.40)[..., None] * hexc("#fffaf0") * 0.5)
        cols = ["#cfd3d6", "#bcc2c7", "#a7aeb5", "#8f97a0", "#77808a", "#5c646e", "#414851"]
        fog_col = hexc("#eceae5")
    layers = [(0.44 + 0.08 * i, 0.06 + 0.012 * i, cols[i], 1.6 + 0.35 * i) for i in range(len(cols))]

    def line(i, base, amp, cells):
        n = fbm1(c, 300 + i, cells, octaves=7, pers=0.55)
        return base - amp * (0.55 + 0.3 * n + 0.12 * np.abs(fbm1(c, 350 + i, cells * 3, 4, 0.5)))
    return np.clip(ridge_layers(c, img, layers, fog_col, [0.45, 0.42, 0.40, 0.36, 0.3, 0.22, 0.1], 0, line), 0, 1)


def s_tide(c, dark):
    """A calm sea, long exposure: streaked clouds, a headland, light on the water."""
    hz = 0.58
    V = np.broadcast_to(c.v, (c.h, c.w))
    sx, sy = 0.74, 0.30
    clouds = fbm2(c, 81, 1.2, 6, 0.55, sx=0.35, sy=2.2)
    cmask = smoothstep(-0.1, 1.1, clouds) * smoothstep(0.02, 0.25, V) * (1 - smoothstep(hz - 0.2, hz - 0.02, V))
    if dark:
        img = sky(c, "#080a0e", "#141922", "#2a313c", hz)
        glow = c.glow(sx, sy, 0.06)
        img = screen(img, c.glow(sx, sy, 0.35)[..., None] * hexc("#3e4758") * 0.45)
        img = mix(img, hexc("#1a1f27"), cmask * 0.75)
        img = screen(img, glow[..., None] * hexc("#c9d0db") * 0.9)
        img = img + night_stars(c, 27, below=0.3)[..., None] * 0.45 * (1 - cmask[..., None])
        sea_far, sea_near, land, path_c = hexc("#262c36"), hexc("#07090c"), hexc("#090b0e"), hexc("#a8b1be")
    else:
        img = sky(c, "#b9c3cb", "#d9dcdc", "#ece8e1", hz)
        glow = c.glow(sx, sy, 0.10)
        img = screen(img, c.glow(sx, sy, 0.45)[..., None] * hexc("#fff6e6") * 0.5)
        img = mix(img, hexc("#c9ccce"), cmask * 0.6)
        img = screen(img, glow[..., None] * hexc("#fffaf1") * 0.7)
        sea_far, sea_near, land, path_c = hexc("#cdd1d1"), hexc("#7d8890"), hexc("#69717a"), hexc("#fbf7ef")
    # sea: sky reflected, blurred into streaks, darker towards the viewer
    hp = int(hz * c.h)
    rows = np.arange(hp, c.h)
    depth = (rows - hp) / (c.h - hp)
    src = np.clip(2 * hp - rows, 0, hp - 1)
    refl = gaussian_filter(img[src], (max(1, 6 * c.h / 2160), max(1, 40 * c.w / 3840), 0))
    base = mix(sea_far[None, None, :], sea_near[None, None, :], (depth ** 0.7)[:, None])
    streak = fbm2(Canvas(c.w, c.h - hp), 91, 2.0, 6, 0.6, sx=0.06, sy=5)
    sea = mix(base, refl, 0.35 * (1 - depth[:, None] ** 0.5)) * (1 + 0.05 * streak)[..., None]
    path = np.exp(-((c.u - sx) * c.a / (0.035 + 0.10 * depth[:, None])) ** 2)
    sparkle = np.clip(streak * 0.8 + 0.4, 0, 1) ** 3
    sea = sea + (path * sparkle * (0.75 - 0.55 * depth[:, None]))[..., None] * path_c * (0.6 if dark else 0.45)
    img[hp:] = sea
    # the headland on the left, a faint far cape on the right
    e = 1.0 / c.h
    for (envx, height, col, k, seed) in (((0.62, 0.0), 0.035, sea_far * 0.5 + land * 0.5 if dark else
                                          sea_far * 0.25 + land * 0.75, 0.5, 401),
                                         ((0.0, 0.42), 0.17, land, 1.0, 403)):
        lo, hi = envx
        env = smoothstep(hi, lo, c.u) if hi > lo else smoothstep(lo, 1.0, c.u)
        n = fbm1(c, seed, 3, 7, 0.55)
        y = hz - height * env ** 1.3 * (0.85 + 0.15 * np.tanh(n))
        mask = smoothstep(y - e, y + e, V) * (V <= hz + e)
        img = mix(img, np.broadcast_to(col, img.shape), mask * k)
    shore = np.exp(-np.abs(c.v - hz) / 0.002) * 0.25
    img = mix(img, np.broadcast_to(sea_far, img.shape), shore)
    return np.clip(img, 0, 1)


def s_slate(c, dark):
    """Polished stone: a cloudy base with fine veins, lit softly from the top left."""
    f1 = fbm2(c, 501, 1.0, 6, 0.5)
    f2 = fbm2(c, 503, 4.0, 5, 0.5)
    U, V = c.u * c.a, c.v
    g = 0.55 * U + 0.35 * V + 0.16 * f1 + 0.008 * f2
    dist = np.abs(((g * 1.7) % 1.0) - 0.5)
    thin = np.exp(-dist / 0.006) * (0.35 + 0.65 * smoothstep(-0.6, 0.8, fbm2(c, 505, 0.8, 3)))
    g2 = 0.2 * U - 0.6 * V + 0.35 * f2 + 0.1 * f1
    dist2 = np.abs(((g2 * 2.3) % 1.0) - 0.5)
    hair = np.exp(-dist2 / 0.0025) * smoothstep(-0.2, 1.2, fbm2(c, 507, 1.0, 3))
    cloud = 0.5 + 0.14 * f1 + 0.02 * f2
    height = cloud + 0.15 * thin
    gy, gx = np.gradient(gaussian_filter(height, max(1, 2 * c.h / 2160)))
    light = np.clip(1 - (gx + gy) * 0.012 * c.h, 0.97, 1.03)
    vign = 1 - 0.25 * smoothstep(0.4, 1.1, np.sqrt(((c.u - 0.45) * 1.3) ** 2 + (c.v - 0.4) ** 2) * 1.4)
    sheen = c.glow(0.28, 0.18, 0.9, 0.6) * 0.12
    if dark:
        base = ramp(np.clip(cloud, 0, 1), [(0, "#0d0e10"), (0.5, "#1b1d21"), (1, "#2c2f34")])
        img = base * light[..., None]
        img = mix(img, hexc("#4d5259"), np.clip(thin * 0.5, 0, 1))
        img = mix(img, hexc("#80858c"), np.clip(hair * 0.35, 0, 1))
        img = screen(img * vign[..., None], sheen[..., None] * hexc("#9aa3b0"))
    else:
        base = ramp(np.clip(cloud, 0, 1), [(0, "#bdb7ae"), (0.5, "#d6d1c9"), (1, "#e7e3dc")])
        img = base * light[..., None]
        img = mix(img, hexc("#f1eee9"), np.clip(thin * 0.45, 0, 1))
        img = mix(img, hexc("#9d978e"), np.clip(hair * 0.35, 0, 1))
        img = screen(img * (0.6 + 0.4 * vign)[..., None], sheen[..., None] * hexc("#ffffff"))
    return np.clip(img, 0, 1)


def s_pines(c, dark):
    """Rows of spruce on rolling hills, sinking into fog."""
    if dark:
        img = sky(c, "#07090a", "#121618", "#22282b", 0.5)
        img = screen(img, c.glow(0.68, 0.15, 0.07)[..., None] * hexc("#b9c1c4") * 0.8)
        img = screen(img, c.glow(0.68, 0.15, 0.40)[..., None] * hexc("#3a4447") * 0.4)
        cols = ["#262d30", "#1e2427", "#171c1e", "#111416", "#0b0d0e", "#060707"]
        fog_col = hexc("#283033")
    else:
        img = sky(c, "#cfd5d5", "#e3e6e4", "#eceee9", 0.5)
        img = screen(img, c.glow(0.68, 0.22, 0.4)[..., None] * hexc("#fffbf2") * 0.4)
        cols = ["#c7cdca", "#b0b8b4", "#97a09b", "#7b8580", "#5c6661", "#3b443f"]
        fog_col = hexc("#e8ebe8")
    layers = [(0.46 + 0.09 * i, 0.03 + 0.012 * i, cols[i], 1.2 + 0.3 * i) for i in range(len(cols))]
    xs_px = np.arange(c.w, dtype=np.float32)[None, :] / c.h        # x in height units

    def line(i, base, amp, cells):
        rng = np.random.default_rng(700 + i)
        hill = base - amp * (0.5 + 0.5 * np.tanh(fbm1(c, 710 + i, cells, 5, 0.5)))
        scale = 0.025 + 0.022 * i ** 1.35                           # nearer rows have taller trees
        n = int(c.a / (scale * 0.22)) + 4
        tx = np.sort(rng.uniform(-0.05, c.a + 0.05, n)).astype(np.float32)[:, None]
        th = (scale * rng.uniform(0.55, 1.15, n)).astype(np.float32)[:, None]
        slim = rng.uniform(0.20, 0.27, n).astype(np.float32)[:, None]
        tiers = rng.uniform(5, 9, n).astype(np.float32)[:, None]
        ground_at = hill[0, np.clip((tx[:, 0] * c.h).astype(int), 0, c.w - 1)][:, None]
        tip = ground_at - th
        best = np.full((1, c.w), 9.0, np.float32)
        for s in range(0, n, 64):                                   # chunks keep memory small at 4K
            du = np.abs(xs_px - tx[s:s + 64])
            r = du / (slim[s:s + 64] * th[s:s + 64])                # 0 at the trunk, 1 at the widest branch
            saw = (r * tiers[s:s + 64]) % 1.0
            y = tip[s:s + 64] + th[s:s + 64] * r * (0.86 + 0.22 * saw)
            y = np.where(r < 1.0, y, 9.0)
            best = np.minimum(best, y.min(0, keepdims=True))
        return np.minimum(best, hill)
    return np.clip(ridge_layers(c, img, layers, fog_col, [0.5, 0.45, 0.4, 0.32, 0.22, 0.0], 0, line), 0, 1)


DRAW = {"dunes": s_dunes, "ridges": s_ridges, "tide": s_tide, "slate": s_slate, "pines": s_pines}


# ---------------------------------------------------------------- preview sheet with an Aurora panel and dock

def font(size, bold=False):
    for p in ("/usr/share/fonts/truetype/ubuntu/Ubuntu%s.ttf" % ("-B" if bold else "-R"),
              "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if bold else "")):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def glass(im, box, radius, dark):
    """Blur what is under box and lay the Aurora glass tint over it, like the Shell does."""
    x0, y0, x1, y1 = box
    region = im.crop(box).filter(ImageFilter.GaussianBlur(14))
    tint = Image.new("RGB", region.size, (24, 20, 52) if dark else (246, 244, 255))
    region = Image.blend(region, tint, 0.58 if dark else 0.62)
    mask = Image.new("L", region.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1), radius, fill=255)
    im.paste(region, (x0, y0), mask)
    ImageDraw.Draw(im).rounded_rectangle(box, radius, outline=(150, 130, 255) if dark else (205, 196, 245), width=1)


def mock(im, dark):
    im = im.copy()
    w, h = im.size
    s = w / 960
    d = ImageDraw.Draw(im)
    fg = (236, 232, 255) if dark else (40, 30, 80)
    glass(im, (int(6 * s), int(5 * s), w - int(6 * s), int(29 * s)), int(9 * s), dark)
    d = ImageDraw.Draw(im)
    d.text((int(18 * s), int(10 * s)), "Activities", fill=fg, font=font(int(11 * s), True))
    t = "Tue 22 Dec  14:05"
    f = font(int(11 * s), True)
    d.text(((w - d.textlength(t, font=f)) / 2, int(10 * s)), t, fill=fg, font=f)
    for k in range(3):
        cx = w - int((20 + 16 * k) * s)
        d.ellipse((cx - 4 * s, 17 * s - 4 * s, cx + 4 * s, 17 * s + 4 * s), outline=fg, width=max(1, int(1.4 * s)))
    dw, dh = int(380 * s), int(50 * s)
    box = ((w - dw) // 2, h - dh - int(10 * s), (w + dw) // 2, h - int(10 * s))
    glass(im, box, int(16 * s), dark)
    d = ImageDraw.Draw(im)
    icons = [(124, 92, 255), (34, 184, 230), (63, 224, 207), (240, 170, 70), (230, 90, 120), (120, 200, 110),
             (90, 120, 240)]
    for k, col in enumerate(icons):
        cx = box[0] + int((34 + k * 52) * s)
        cy = (box[1] + box[3]) // 2
        d.rounded_rectangle((cx - 17 * s, cy - 17 * s, cx + 17 * s, cy + 17 * s), int(9 * s), fill=col)
    return im


def sheet(pairs, path, title):
    tw, th = 960, 540
    pad, head = 24, 40
    W = 2 * tw + 3 * pad
    H = head + len(pairs) * (th + head) + pad
    out = Image.new("RGB", (W, H), (34, 34, 38))
    d = ImageDraw.Draw(out)
    d.text((pad, 10), title, fill=(230, 230, 235), font=font(20, True))
    for r, (name, light, dark) in enumerate(pairs):
        y = head + r * (th + head)
        d.text((pad, y + 10), f"{r + 1}. {name}", fill=(230, 230, 235), font=font(18, True))
        d.text((pad + tw + pad, y + 10), "dark", fill=(160, 160, 170), font=font(15))
        d.text((pad + tw - 40, y + 10), "light", fill=(160, 160, 170), font=font(15))
        out.paste(mock(light.resize((tw, th), Image.LANCZOS), False), (pad, y + head - 6))
        out.paste(mock(dark.resize((tw, th), Image.LANCZOS), True), (2 * pad + tw, y + head - 6))
    out.save(path, quality=90)
    print(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--width", type=int, default=3840)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "..", "wallpapers"))
    ap.add_argument("--only", nargs="*", choices=SCENES)
    ap.add_argument("--sheet", action="store_true", help="also write sheet.jpg: every pair under a mock panel and dock")
    args = ap.parse_args()
    w = args.width
    h = w * 9 // 16
    os.makedirs(args.out, exist_ok=True)
    pairs = []
    for i, name in enumerate(args.only or SCENES):
        ims = {}
        for j, mode in enumerate(("light", "dark")):
            c = Canvas(w, h)
            ims[mode] = finish(DRAW[name](c, mode == "dark").astype(np.float32), 200 + 10 * i + j)
            path = os.path.join(args.out, f"aurora-{name}-{mode}.jpg")
            ims[mode].save(path, quality=92, subsampling=0, optimize=True)
            print(path)
        pairs.append((TITLES[name], ims["light"], ims["dark"]))
    if args.sheet:
        sheet(pairs, os.path.join(args.out, "sheet.jpg"), "Aurora Theme: scene wallpapers (light | dark)")


if __name__ == "__main__":
    main()
