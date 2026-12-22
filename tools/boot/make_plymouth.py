"""Renders the images of the Aurora boot splash (plymouth/aurora/*.png). Needs google-chrome. Images are drawn at twice the size they have on a
1080-pixel-high screen; the theme's script scales them to the screen.
usage: make_plymouth.py"""
import subprocess, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "plymouth" / "aurora"
RIBBONS = """
    <path d="M38 132 C 62 92, 86 120, 100 78 S 140 46, 162 70" />
    <path d="M44 148 C 70 112, 96 138, 112 98 S 148 72, 166 92" opacity=".72"/>
    <path d="M52 162 C 78 134, 104 154, 122 120 S 154 100, 168 114" opacity=".45"/>"""


def mark_svg(glow=True, size=200):
    """The Aurora mark: three aurora ribbons rising inside a ring, violet to teal."""
    blur = f"""<g filter="url(#g)" opacity=".75" stroke="url(#a)" stroke-width="12" fill="none" stroke-linecap="round">{RIBBONS}</g>""" if glow else ""
    return f"""<svg width="{size}" height="{size}" viewBox="-20 -20 240 240" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="a" x1="0" y1="1" x2="1" y2="0">
      <stop offset="0" stop-color="#8b5cf6"/><stop offset=".55" stop-color="#5b8cf0"/><stop offset="1" stop-color="#22d3c5"/>
    </linearGradient>
    <filter id="g" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="7"/></filter>
  </defs>
  <circle cx="100" cy="100" r="86" fill="none" stroke="url(#a)" stroke-width="5" opacity=".9"/>
  {blur}
  <g stroke="url(#a)" stroke-width="9" fill="none" stroke-linecap="round">{RIBBONS}</g>
</svg>
"""


FONT = "@font-face { font-family: U; src: url('file:///usr/share/fonts/truetype/ubuntu/UbuntuSans[wdth,wght].ttf'); font-weight: 100 800; }"

# name: (width, height, body css, body html); 2x of the size on a 1080p screen
IMAGES = {
    # the mark with its glow: 190 px on screen, the glow reaches past the ring
    "mark": (456, 456, "", mark_svg(size=456)),
    "word": (420, 80, "display:grid;place-items:center", '<div style="font:300 60px U;letter-spacing:24px;padding-left:24px;color:#ecebff">AURORA</div>'),
    "dot": (20, 20, "", '<div style="width:20px;height:20px;border-radius:50%;background:#ecebff"></div>'),
    # the aurora curtains: two layers the script fades into each other; small, blurred, scaled up to the screen
    "aurora-a": (960, 420, "", """<div style="position:absolute;inset:0;filter:blur(40px);background:
        radial-gradient(240px 110px at 24% 46%, rgba(34,211,197,1), transparent 72%),
        radial-gradient(250px 120px at 78% 50%, rgba(139,92,246,1), transparent 72%)"></div>"""),
    "aurora-b": (960, 420, "", """<div style="position:absolute;inset:0;filter:blur(40px);background:
        radial-gradient(300px 120px at 52% 38%, rgba(91,140,240,1), transparent 72%),
        radial-gradient(200px 100px at 12% 30%, rgba(139,92,246,.75), transparent 72%),
        radial-gradient(200px 100px at 90% 34%, rgba(34,211,197,.7), transparent 72%)"></div>"""),
    # the password field: a glass pill, and one bullet
    "entry": (600, 84, "", """<div style="width:600px;height:84px;border-radius:42px;box-sizing:border-box;
        background:rgba(40,30,78,.70);border:2px solid rgba(132,160,236,.45)"></div>"""),
    "bullet": (20, 20, "", '<div style="width:20px;height:20px;border-radius:50%;background:#ecebff"></div>'),
    "lock": (44, 44, "", """<svg width="44" height="44" viewBox="0 0 24 24" fill="none" stroke="#ecebff" stroke-width="2" stroke-linecap="round">
        <rect x="5" y="11" width="14" height="10" rx="2.5" fill="rgba(236,235,255,.15)"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg>"""),
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        for name, (w, h, css, html) in IMAGES.items():
            f = Path(t) / f"{name}.html"
            f.write_text(f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{FONT}
* {{ margin: 0 }} html, body {{ background: transparent }} body {{ width: {w}px; height: {h}px; overflow: hidden; position: relative; {css} }}
</style></head><body>{html}</body></html>""")
            subprocess.run(["google-chrome", "--headless", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={t}/p",
                            "--default-background-color=00000000", f"--window-size={w},{h}",
                            f"--screenshot={OUT}/{name}.png", f.as_uri()], check=True, timeout=90, stderr=subprocess.DEVNULL)
            print(name)


main()
