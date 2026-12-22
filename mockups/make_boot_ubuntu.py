"""Mock-up of the Aurora boot splash with Ubuntu's logo at the bottom, composed from the theme's real images the way
aurora.script places them (local preview only). usage: make_boot_ubuntu.py"""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
PLY = HERE.parent / "plymouth" / "aurora"
LOGO = Path("/usr/share/pixmaps/ubuntu-logo-text-dark.png")
W, H = 1920, 1080


def frame(logo_alpha, a=0.75):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    top, bot = (10, 8, 32), (4, 3, 16)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(round(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
    img = img.convert("RGBA")
    cw, ch = int(W * 1.3), int(H * 0.62)
    for name, op in (("aurora-a", a), ("aurora-b", 1.15 - a)):
        layer = Image.open(PLY / f"{name}.png").resize((cw, ch), Image.BILINEAR)
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * min(op, 1))))
        img.alpha_composite(layer, (int(-W * 0.15), int(-H * 0.06)))

    def put(name, x, y, alpha=1.0, src=None):
        im = Image.open(src or PLY / f"{name}.png").convert("RGBA")
        if src is None:
            im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
        if alpha < 1:
            im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
        img.alpha_composite(im, (int(x(im)), int(y(im))))
        return im

    cy = int(H * 0.44)
    put("mark", lambda i: (W - i.width) / 2, lambda i: cy - i.height / 2)
    word = put("word", lambda i: (W - i.width) / 2, lambda i: cy + 95 + 36)
    dots_y = cy + 95 + 36 + word.height + 50
    for k, op in enumerate((0.25, 0.45, 1, 0.45, 0.25)):
        put("dot", lambda i, k=k: W / 2 + (k - 2) * 24 - i.width / 2, lambda i: dots_y, op)
    if logo_alpha:      # where Ubuntu's own splash puts it: centred, 41 px above the bottom
        put(None, lambda i: (W - i.width) / 2, lambda i: H - 41 - i.height, logo_alpha, src=LOGO)
    return img.convert("RGB")


frame(1.0).save(HERE / "boot-ubuntu-logo.png")
frame(0.55).save(HERE / "boot-ubuntu-logo-soft.png")
print("ok")
