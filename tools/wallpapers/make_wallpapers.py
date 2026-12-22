#!/usr/bin/env python3
"""Render the Aurora Theme wallpapers: five motifs, each in a light and a dark version.

Everything is drawn from code (no photos), with fixed seeds, so the result is the same on every run.

    python3 tools/wallpapers/make_wallpapers.py                 # 3840x2160 JPEGs into wallpapers/
    python3 tools/wallpapers/make_wallpapers.py --width 960 --out /tmp/x --sheet
"""
import argparse
import os

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

# silk and mist (still drawable below) left the package in 0.5.7, so they are no longer drawn by default
MOTIFS = ("aurora", "waves", "fjord")
TITLES = {"aurora": "Aurora", "waves": "Aurora Waves", "fjord": "Aurora Fjord",
          "silk": "Aurora Silk", "mist": "Aurora Mist"}


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def ramp(t, stops):
    """Map a field t (any shape) through colour stops [(pos, '#rrggbb'), ...] to (..., 3)."""
    pos = [p for p, _ in stops]
    cols = np.array([hexc(c) for _, c in stops])
    t = np.asarray(t, np.float32)
    return np.stack([np.interp(t, pos, cols[:, k]).astype(np.float32) for k in range(3)], -1)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def screen(a, b):
    return 1 - (1 - a) * (1 - b)


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.a = w / h
        self.u = (np.arange(w, dtype=np.float32) / w)[None, :]   # (1, w)
        self.v = (np.arange(h, dtype=np.float32) / h)[:, None]   # (h, 1)

    def blur(self, m, sigma):
        """Gaussian blur with sigma as a fraction of the height, done on a smaller copy."""
        f = max(1, int(sigma * self.h / 6))
        small = m[::f, ::f].astype(np.float32)
        g = gaussian_filter(small, sigma * self.h / f)
        return np.asarray(Image.fromarray(g, "F").resize((self.w, self.h), Image.BILINEAR))

    def glow(self, cx, cy, rx, ry=None):
        ry = rx if ry is None else ry
        return np.exp(-(((self.u - cx) * self.a / rx) ** 2 + ((self.v - cy) / ry) ** 2)).astype(np.float32)


def wave1d(u, seed, freqs, decay=0.7):
    """A smooth 1-D pattern in about [-1, 1] made of a few sines with seeded phases."""
    rng = np.random.default_rng(seed)
    out = np.zeros_like(u)
    total = 0
    for k, f in enumerate(freqs):
        amp = decay ** k * rng.uniform(0.6, 1.0)
        out = out + amp * np.sin(2 * np.pi * f * rng.uniform(0.85, 1.15) * u + rng.uniform(0, 2 * np.pi))
        total += amp
    return out / total


def ridge(u, seed, freqs):
    """Mountain-like peaks in [0, 1]."""
    rng = np.random.default_rng(seed)
    out = np.zeros_like(u)
    total = 0
    for k, f in enumerate(freqs):
        amp = 0.55 ** k
        out = out + amp * (1 - np.abs(np.sin(np.pi * f * u + rng.uniform(0, np.pi)))) ** 1.6
        total += amp
    return out / total


def ribbon(c, base, amp, seed, tall, edge):
    """One aurora curtain: returns (intensity, height-above-the-lower-edge) fields."""
    yc = base + amp * wave1d(c.u, seed, (0.5, 1.1, 1.9, 3.1))
    env = np.clip(0.25 + 0.75 * (0.5 + 0.5 * wave1d(c.u, seed + 1, (0.7, 1.6))), 0, 1)
    d = c.v - yc
    inten = np.where(d < 0, np.exp(np.minimum(d, 0) / tall), np.exp(-(np.maximum(d, 0) / edge) ** 2))
    skew = c.u + 0.03 * np.minimum(d, 0)          # rays lean only a little, like real curtains
    rays = 0.5 + 0.5 * wave1d(skew, seed + 2, (9, 17, 29, 47, 83), decay=0.75)
    inten = inten * env * (0.5 + 0.5 * rays ** 1.2)
    t = np.clip(-d / (tall * 1.4), 0, 1)
    return inten.astype(np.float32), t.astype(np.float32)


def stars(c, seed, density=0.00011, fade_from=0.75):
    rng = np.random.default_rng(seed)
    n = int(density * c.w * c.h)
    img = np.zeros((c.h, c.w), np.float32)
    ys = rng.integers(0, c.h, n)
    xs = rng.integers(0, c.w, n)
    img[ys, xs] = rng.uniform(0, 1, n) ** 3 * 1.6
    img = gaussian_filter(img, max(0.5, 0.6 * c.w / 3840))
    img *= 1 + 2 * (c.w / 3840) ** 2                   # keep the same brightness after the blur at full size
    return img * (1 - smoothstep(fade_from * 0.6, fade_from, c.v))


def softclip(img, knee=0.82):
    over = np.maximum(img - knee, 0)
    return np.where(img > knee, knee + (1 - knee) * (1 - np.exp(-over / (1 - knee))), img)


# ---------------------------------------------------------------- motifs

AURORA_DARK = [(0, "#3fe0cf"), (0.28, "#22b8e6"), (0.6, "#6d4dff"), (1, "#c06bff")]
AURORA_LIGHT = [(0, "#4fc8e0"), (0.3, "#6f95fa"), (0.62, "#8f72ff"), (1, "#c98bff")]


def m_aurora(c, dark):
    if dark:
        img = ramp(np.broadcast_to(c.v, (c.h, c.w)), [(0, "#06051a"), (0.55, "#120d31"), (1, "#271b58")])
        img = img + c.glow(0.5, 1.15, 0.9, 0.45)[..., None] * hexc("#6d4dff") * 0.30
        img = img + stars(c, 11)[..., None] * 0.9
        total = np.zeros((c.h, c.w), np.float32)
        for base, amp, seed, tall, s in ((0.52, 0.10, 3, 0.20, 1.0), (0.40, 0.08, 7, 0.16, 0.65),
                                         (0.63, 0.06, 13, 0.12, 0.5)):
            inten, t = ribbon(c, base, amp, seed, tall, 0.018)
            img = img + (inten * s)[..., None] * ramp(t, AURORA_DARK) * 0.95
            total += inten * s
        img = img + c.blur(total, 0.06)[..., None] * hexc("#6d4dff") * 0.35
        return softclip(img)
    img = ramp(np.broadcast_to(c.v, (c.h, c.w)), [(0, "#d6cffb"), (0.55, "#ebe7ff"), (1, "#fbfaff")])
    img = screen(img, c.glow(0.5, 1.1, 0.9, 0.4)[..., None] * hexc("#ffffff") * 0.6)
    for base, amp, seed, tall, s in ((0.52, 0.10, 3, 0.20, 0.85), (0.40, 0.08, 7, 0.16, 0.6),
                                     (0.63, 0.06, 13, 0.12, 0.5)):
        inten, t = ribbon(c, base, amp, seed, tall, 0.018)
        a = np.clip(inten * s, 0, 1)[..., None]
        img = img * (1 - a) + ramp(t, AURORA_LIGHT) * a
    return img


def m_waves(c, dark):
    if dark:
        img = ramp(np.broadcast_to(c.v, (c.h, c.w)), [(0, "#0c0a24"), (0.5, "#1a1442"), (1, "#2c2068")])
        img = img + c.glow(0.78, 0.15, 0.6)[..., None] * hexc("#3a5bd9") * 0.25
        layers = ["#7a5cff", "#5f45e0", "#4933b5", "#36268c", "#251a63", "#160f3e"]
        tint, sh_str, hi = hexc("#22b8e6"), 0.55, 0.45
    else:
        img = ramp(np.broadcast_to(c.v, (c.h, c.w)), [(0, "#f4f2ff"), (1, "#e2dcfd")])
        img = screen(img, c.glow(0.78, 0.15, 0.6)[..., None] * hexc("#ffffff") * 0.7)
        layers = ["#e3dcfe", "#d0c4fc", "#bba9f8", "#a690f2", "#9178ea", "#7c62dd"]
        tint, sh_str, hi = hexc("#9fd8f2"), 0.28, 0.35
    e = 1.0 / c.h
    for i, col in enumerate(layers):
        base = 0.30 + i * 0.115
        y = base + (0.07 + 0.012 * i) * wave1d(c.u, 40 + i, (0.45, 0.9, 1.7), decay=0.55)
        mask = smoothstep(y - e, y + e, c.v)
        shadow = c.blur(mask, 0.025 + 0.004 * i)
        img = img * (1 - sh_str * shadow * (1 - mask))[..., None]
        dd = np.maximum(c.v - y, 0)
        fill = hexc(col) * (1 + hi * np.exp(-dd / 0.035) - 0.22 * np.clip(dd / 0.35, 0, 1))[..., None]
        side = (c.glow(0.05, base, 0.55, 0.25) * 0.35)[..., None]
        fill = fill * (1 - side) + tint * (0.6 + 0.4 * hexc(col)) * side
        img = img * (1 - mask[..., None]) + fill * mask[..., None]
    return np.clip(img, 0, 1)


def m_fjord(c, dark):
    hz = 0.64
    vv = np.broadcast_to(c.v, (c.h, c.w))
    if dark:
        img = ramp(vv / hz, [(0, "#05041a"), (0.6, "#171239"), (1, "#352775")])
        img = img + stars(c, 21, fade_from=0.6)[..., None] * 0.9
        inten, t = ribbon(c, 0.36, 0.09, 5, 0.17, 0.02)
        img = img + inten[..., None] * ramp(t, AURORA_DARK) * 0.95
        img = img + c.blur(inten, 0.06)[..., None] * hexc("#6d4dff") * 0.35
        far_c, near_c, rim_c, rim_s, water = "#2b2263", "#110d2c", "#8b5cf6", 0.55, ("#0b0920", 0.55)
    else:
        img = ramp(vv / hz, [(0, "#c8bff5"), (0.55, "#e6e0ff"), (1, "#fde8f4")])
        inten, t = ribbon(c, 0.36, 0.09, 5, 0.17, 0.02)
        a = np.clip(inten * 0.7, 0, 1)[..., None]
        img = img * (1 - a) + ramp(t, AURORA_LIGHT) * a
        far_c, near_c, rim_c, rim_s, water = "#a79de0", "#7366c0", "#ffffff", 0.5, ("#d9d2fb", 0.75)
    far = hz - 0.03 - (0.07 + 0.10 * ridge(c.u, 31, (2.2, 5.1, 11.3, 23.0))) * (0.6 + 0.4 * c.glow(0.7, 0, 0.6, 1)[:1])
    near_env = np.maximum(c.glow(0.12, 0, 0.55, 1)[:1], 0.55 * c.glow(0.95, 0, 0.35, 1)[:1])
    near = hz - 0.005 - (0.03 + 0.30 * ridge(c.u, 37, (1.6, 3.9, 8.7, 19.0))) * near_env
    e = 1.0 / c.h
    for y, col, haze in ((far, far_c, 0.18), (near, near_c, 0.0)):
        mask = smoothstep(y - e, y + e, c.v) * (c.v <= hz + e)
        dd = np.maximum(c.v - y, 0)
        fill = hexc(col) * (1 + 0.25 * haze) + 0 * dd[..., None]
        rim = (np.exp(-dd / 0.006) * rim_s * inten.max(0, keepdims=True).clip(0.3, 1))[..., None]
        fill = fill * (1 - rim) + hexc(rim_c) * rim * (0.55 if y is far else 0.8)
        img = img * (1 - mask[..., None]) + fill * mask[..., None]
    # the lake mirrors everything above the horizon, with ripples
    hp = int(hz * c.h)
    rows = np.arange(hp, c.h)
    depth = (rows - hp) / c.h
    src = np.clip(2 * hp - rows, 0, hp - 1)
    xs = np.arange(c.w)
    rng = np.random.default_rng(51)
    ph = rng.uniform(0, 2 * np.pi, 3)
    dx = (0.004 * np.sqrt(depth)[:, None] *
          (np.sin(2 * np.pi * (depth[:, None] ** 0.6) * 140 + ph[0] + 3 * np.sin(6 * np.pi * c.u)) +
           0.5 * np.sin(2 * np.pi * depth[:, None] * 420 + ph[1])))
    xi = np.clip((xs[None, :] + dx * c.w).astype(np.int64), 0, c.w - 1)
    refl = img[src[:, None], xi]
    refl = gaussian_filter(refl, (max(0.5, 2.5 * c.h / 2160), 0.5, 0))
    wc, wk = water
    fade = np.clip(depth / (1 - hz), 0, 1)[:, None, None]
    img[hp:] = refl * wk * (1 - 0.35 * fade) + hexc(wc) * (1 - wk * (1 - 0.35 * fade))
    shore = np.exp(-np.abs(c.v - hz) / 0.0025)[..., None]
    img = img * (1 - 0.5 * shore) + hexc(near_c) * 0.5 * shore
    return np.clip(img, 0, 1)


def m_silk(c, dark):
    U, V = c.u * c.a, c.v
    warp = (0.22 * np.sin(1.3 * U + 0.5) + 0.16 * np.sin(2.1 * V - 0.9 * U + 1.3) +
            0.08 * np.sin(3.3 * U + 2.7 * V))
    f = 0.55 * U + 0.85 * V + warp                   # flowing bands across the screen
    depth = 0.6 + 0.4 * np.sin(1.7 * U - 1.1 * V + 0.8)
    hf = ((np.sin(2 * np.pi * 1.9 * f) + 0.3 * np.sin(2 * np.pi * 4.1 * f + 1.0)) * depth).astype(np.float32)
    gy, gx = np.gradient(hf)
    k = 0.05 * c.h
    n = np.stack([-gx * k, -gy * k, np.ones_like(hf)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    L = np.array([-0.45, -0.55, 0.70], np.float32)
    L /= np.linalg.norm(L)
    Hv = L + np.array([0, 0, 1], np.float32)
    Hv /= np.linalg.norm(Hv)
    diff = np.clip(n @ L, 0, 1)
    spec = np.clip(n @ Hv, 0, 1) ** 60
    t = np.clip(0.5 + 0.38 * hf + 0.25 * (c.u - 0.5), 0, 1)
    if dark:
        base = ramp(t, [(0, "#0d0a26"), (0.35, "#2a1d6a"), (0.7, "#5b3fe0"), (1, "#3f6fe8")])
        img = base * (0.25 + 0.95 * diff)[..., None] + spec[..., None] * hexc("#d9ccff") * 0.55
        vign = 1 - 0.35 * smoothstep(0.35, 1.0, np.sqrt(((c.u - 0.5) * 1.2) ** 2 + (c.v - 0.5) ** 2) * 1.3)
        img = img * vign[..., None]
    else:
        base = ramp(t, [(0, "#f3efff"), (0.4, "#ddd3fe"), (0.75, "#bba8fb"), (1, "#a9c6f6")])
        img = base * (0.72 + 0.34 * diff)[..., None] + spec[..., None] * 0.35
    return np.clip(img, 0, 1)


def m_mist(c, dark):
    t = np.clip(c.u * 0.55 + c.v * 0.45, 0, 1)
    if dark:
        img = ramp(t, [(0, "#0e0b26"), (0.5, "#1a1540"), (1, "#231953")])
        for (cx, cy, r, col, s) in ((0.12, 0.98, 0.75, "#6d4dff", 0.55), (0.92, 0.08, 0.6, "#3a5bd9", 0.35),
                                    (0.88, 0.9, 0.3, "#22b8e6", 0.18), (0.45, 0.35, 0.5, "#8b5cf6", 0.12)):
            img = screen(img, c.glow(cx, cy, r)[..., None] * hexc(col) * s)
    else:
        img = ramp(t, [(0, "#f7f5ff"), (1, "#ebe6ff")])
        for (cx, cy, r, col, s) in ((0.12, 0.98, 0.75, "#b9a4ff", 0.55), (0.92, 0.08, 0.6, "#b4c9ff", 0.5),
                                    (0.88, 0.9, 0.3, "#9fdcf2", 0.35), (0.45, 0.35, 0.5, "#f2cdee", 0.3)):
            a = c.glow(cx, cy, r)[..., None] * s
            img = img * (1 - a) + hexc(col) * a
    return np.clip(img, 0, 1)


DRAW = {"aurora": m_aurora, "waves": m_waves, "fjord": m_fjord, "silk": m_silk, "mist": m_mist}


def finish(img, seed):
    rng = np.random.default_rng(seed)
    h, w, _ = img.shape
    img = img + rng.normal(0, 0.006, (h, w, 1)).astype(np.float32)
    img = img + rng.uniform(-0.5, 0.5, (h, w, 3)).astype(np.float32) / 255
    return Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--width", type=int, default=3840)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "..", "wallpapers"))
    ap.add_argument("--only", nargs="*", choices=MOTIFS)
    ap.add_argument("--sheet", action="store_true", help="also write sheet.jpg with every wallpaper")
    args = ap.parse_args()
    w = args.width
    h = w * 9 // 16
    os.makedirs(args.out, exist_ok=True)
    made = []
    for i, name in enumerate(args.only or MOTIFS):
        for j, mode in enumerate(("light", "dark")):
            c = Canvas(w, h)
            im = finish(DRAW[name](c, mode == "dark").astype(np.float32), 100 + 10 * i + j)
            path = os.path.join(args.out, f"aurora-{name}-{mode}.jpg")
            im.save(path, quality=92, subsampling=0, optimize=True)
            made.append(im)
            print(path)
    if args.sheet:
        tw, th = 640, 360
        sheet = Image.new("RGB", (2 * tw + 30, len(made) // 2 * (th + 10) + 10), "#808080")
        for k, im in enumerate(made):
            sheet.paste(im.resize((tw, th), Image.LANCZOS), (10 + (k % 2) * (tw + 10), 10 + (k // 2) * (th + 10)))
        sheet.save(os.path.join(args.out, "sheet.jpg"), quality=90)


if __name__ == "__main__":
    main()
