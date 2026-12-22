"""Render mock-ups of five Aurora boot splash (Plymouth) concepts and the Aurora session start animation (local preview only).
usage: make_boot.py"""
import base64, subprocess, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
WALL = HERE.parent / "wallpapers"


def uri(p, mime="image/jpeg"):
    return f"data:{mime};base64," + base64.b64encode(Path(p).read_bytes()).decode()


def mark(size, mono=None, glow=True):
    """The Aurora mark: three aurora ribbons rising inside a soft ring."""
    if mono:
        stops = f'<stop offset="0" stop-color="{mono}"/><stop offset="1" stop-color="{mono}"/>'
    else:
        stops = '<stop offset="0" stop-color="#8b5cf6"/><stop offset=".55" stop-color="#5b8cf0"/><stop offset="1" stop-color="#22d3c5"/>'
    g = f'<filter id="g" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="7"/></filter>' if glow else ""
    ribbons = """
      <path d="M38 132 C 62 92, 86 120, 100 78 S 140 46, 162 70" />
      <path d="M44 148 C 70 112, 96 138, 112 98 S 148 72, 166 92" opacity=".72"/>
      <path d="M52 162 C 78 134, 104 154, 122 120 S 154 100, 168 114" opacity=".45"/>"""
    blur = f'<g filter="url(#g)" opacity=".75" stroke="url(#a)" stroke-width="12" fill="none" stroke-linecap="round">{ribbons}</g>' if glow else ""
    return f"""<svg width="{size}" height="{size}" viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg">
  <defs><linearGradient id="a" x1="0" y1="1" x2="1" y2="0">{stops}</linearGradient>{g}</defs>
  <circle cx="100" cy="100" r="86" fill="none" stroke="url(#a)" stroke-width="5" opacity=".9"/>
  {blur}
  <g stroke="url(#a)" stroke-width="9" fill="none" stroke-linecap="round">{ribbons}</g>
</svg>"""


BASE = """
@font-face { font-family: U; src: url('file:///usr/share/fonts/truetype/ubuntu/UbuntuSans[wdth,wght].ttf'); font-weight: 100 800; }
* { box-sizing: border-box; margin: 0 }
body { width: 1920px; height: 1080px; overflow: hidden; font-family: U, sans-serif; position: relative; }
.c { position: absolute; left: 50%; top: 50%; transform: translate(-50%, -58%); display: flex; flex-direction: column; align-items: center; }
.bar { width: 240px; height: 5px; border-radius: 3px; margin-top: 64px; overflow: hidden; }
.bar i { display: block; height: 100%; width: 42%; border-radius: 3px; }
.word { font-size: 30px; font-weight: 300; letter-spacing: 12px; margin-top: 36px; padding-left: 12px; }
.msg { position: absolute; bottom: 70px; width: 100%; text-align: center; font-size: 17px; }
.tag { position: absolute; left: 40px; top: 32px; font-size: 22px; font-weight: 700; padding: 8px 18px; border-radius: 999px;
  background: rgba(255,255,255,.12); color: #fff; border: 1px solid rgba(255,255,255,.25) }
.tag.l { background: rgba(31,26,58,.08); color: #1f1a3a; border-color: rgba(31,26,58,.2) }
"""

CONCEPTS = {
    # 1. Calm macOS-like: deep navy, glowing mark, thin bar.
    "1-glow": f"""<style>{BASE}
body {{ background: radial-gradient(1100px 700px at 50% 46%, #1d1847 0%, #0d0b22 55%, #06050f 100%); }}
.bar {{ background: rgba(236,235,255,.14) }} .bar i {{ background: linear-gradient(90deg, #8b5cf6, #22d3c5) }}
</style><div class="tag">1 · Poświata</div>
<div class="c">{mark(220)}<div class="bar"><i></i></div></div>""",
    # 2. The Aurora Waves dark wallpaper, dimmed, with a glass card.
    "2-glass": f"""<style>{BASE}
body {{ background: url({uri(WALL / 'aurora-waves-dark.jpg')}) center/cover; }}
body::before {{ content: ''; position: absolute; inset: 0; background: rgba(8,6,24,.45); backdrop-filter: blur(18px); }}
.card {{ position: absolute; left: 50%; top: 50%; transform: translate(-50%, -54%); width: 420px; height: 400px; border-radius: 36px;
  background: rgba(40,30,78,.55); border: 1px solid rgba(132,160,236,.40); box-shadow: 0 30px 80px rgba(0,0,0,.45);
  display: flex; flex-direction: column; align-items: center; justify-content: center; color: #ecebff }}
.bar {{ margin-top: 48px; background: rgba(236,235,255,.16) }} .bar i {{ background: linear-gradient(90deg, #8b5cf6, #22b8e6) }}
.word {{ margin-top: 26px; font-size: 24px }}
</style><div class="tag">2 · Szkło na tapecie</div>
<div class="card">{mark(170)}<div class="word">AURORA</div><div class="bar"><i></i></div></div>""",
    # 3. Pure black, like a Mac: white mark, white bar.
    "3-black": f"""<style>{BASE}
body {{ background: #000; }}
.bar {{ width: 200px; height: 4px; background: rgba(255,255,255,.22) }} .bar i {{ background: #f2f2f7; width: 55% }}
</style><div class="tag">3 · Czerń jak w Macu</div>
<div class="c">{mark(190, mono='#f2f2f7', glow=False)}<div class="bar"><i></i></div></div>""",
    # 4. Aurora curtains moving across the top, dotted spinner.
    "4-curtains": f"""<style>{BASE}
body {{ background: linear-gradient(180deg, #0a0820 0%, #07061a 60%, #040310 100%); }}
.cur {{ position: absolute; inset: -10% -10% 30% -10%; filter: blur(60px); opacity: .85;
  background:
    radial-gradient(600px 260px at 22% 30%, rgba(34,211,197,.55), transparent 70%),
    radial-gradient(700px 300px at 52% 22%, rgba(91,140,240,.55), transparent 70%),
    radial-gradient(600px 280px at 80% 34%, rgba(139,92,246,.60), transparent 70%); }}
.dots {{ display: flex; gap: 14px; margin-top: 60px }}
.dots b {{ width: 10px; height: 10px; border-radius: 50%; background: #ecebff }}
.word {{ color: #ecebff }}
</style><div class="cur"></div><div class="tag">4 · Zorza na niebie</div>
<div class="c">{mark(190)}<div class="word">AURORA</div>
<div class="dots"><b style="opacity:.25"></b><b style="opacity:.45"></b><b style="opacity:1"></b><b style="opacity:.45"></b><b style="opacity:.25"></b></div></div>""",
    # 5. Light mode: Aurora Waves light, pastel.
    "5-light": f"""<style>{BASE}
body {{ background: url({uri(WALL / 'aurora-waves-light.jpg')}) center/cover; }}
body::before {{ content: ''; position: absolute; inset: 0; background: rgba(236,232,250,.55); backdrop-filter: blur(22px); }}
.bar {{ background: rgba(31,26,58,.14) }} .bar i {{ background: linear-gradient(90deg, #7c4ddf, #1aa6d6) }}
.msg {{ color: rgba(31,26,58,.6) }}
</style><div class="tag l">5 · Jasny</div>
<div class="c">{mark(220, glow=False)}<div class="bar"><i></i></div></div>""",
}

# B: session start animation, four frames from login to desktop.
FRAMES = [("0,0 s", 0, 1.0, 0.0), ("0,25 s", .55, 1.08, .35), ("0,5 s", .3, 1.03, .8), ("0,8 s", 0, 1.0, 1.0)]


def anim():
    wall = uri(WALL / "aurora-waves-dark.jpg")
    cells = ""
    for label, glow, scale, desk in FRAMES:
        cells += f"""<div class="f"><div class="scr">
  <div class="desk" style="opacity:{desk};transform:scale({1 + (1 - desk) * .06})"><div class="panel" style="transform:translateY({(desk - 1) * 30}px)"></div><div class="dock" style="transform:translateY({(1 - desk) * 40}px)"></div></div>
  <div class="lg" style="opacity:{1 - desk if label != '0,0 s' else 1};transform:scale({scale})">{mark(110)}</div>
  <div class="halo" style="opacity:{glow}"></div></div><div class="cap">{label}</div></div>"""
    return f"""<style>{BASE}
body {{ background: #0d0b22; color: #ecebff; }}
h1 {{ position: absolute; top: 60px; width: 100%; text-align: center; font-weight: 600; font-size: 40px }}
p.s {{ position: absolute; top: 120px; width: 100%; text-align: center; font-size: 22px; color: rgba(236,235,255,.7) }}
.row {{ position: absolute; top: 260px; left: 80px; right: 80px; display: flex; gap: 40px; justify-content: center }}
.f {{ text-align: center }}
.scr {{ width: 400px; height: 225px; border-radius: 14px; overflow: hidden; position: relative; border: 1px solid rgba(132,160,236,.35);
  background: radial-gradient(400px 260px at 50% 46%, #1d1847, #06050f) }}
.desk {{ position: absolute; inset: 0; background: url({wall}) center/cover; }}
.panel {{ position: absolute; top: 0; left: 0; right: 0; height: 12px; background: rgba(40,30,78,.7) }}
.dock {{ position: absolute; bottom: 8px; left: 30%; right: 30%; height: 22px; border-radius: 8px; background: rgba(40,30,78,.6); border: 1px solid rgba(132,160,236,.4) }}
.lg {{ position: absolute; left: 50%; top: 50%; margin: -55px 0 0 -55px }}
.halo {{ position: absolute; inset: 0; background: radial-gradient(260px 160px at 50% 50%, rgba(139,92,246,.55), rgba(34,211,197,.15) 60%, transparent 80%) }}
.cap {{ margin-top: 16px; font-size: 22px; font-weight: 600 }}
.notes {{ position: absolute; top: 620px; left: 260px; right: 260px; font-size: 24px; line-height: 1.6; color: rgba(236,235,255,.85) }}
</style>
<h1>B · Animacja startu sesji Aurora</h1>
<p class="s">Po zalogowaniu, zamiast zwykłego „przybliżenia” GNOME</p>
<div class="row">{cells}</div>
<div class="notes">• Znak Aurora z ekranu rozruchu zostaje na chwilę na środku i rozbłyska fioletowo-turkusową poświatą.<br>
• Pulpit wyłania się spod niej: lekkie przybliżenie 106% → 100% i rozjaśnienie.<br>
• Górny pasek zsuwa się z góry, dok wjeżdża od dołu. Całość trwa ok. 0,8 s.<br>
• Wyłączenie rozszerzenia przywraca zwykłą animację GNOME.</div>"""


def shot(html, name, t):
    f = Path(t) / f"{name}.html"
    f.write_text(f'<!DOCTYPE html><html><head><meta charset="utf-8"></head><body>{html}</body></html>')
    subprocess.run(["google-chrome", "--headless", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={t}/p",
                    "--window-size=1920,1080", f"--screenshot={HERE}/{name}.png", f.as_uri()],
                   check=True, timeout=90, stderr=subprocess.DEVNULL)
    print(name)


with tempfile.TemporaryDirectory() as t:
    for key, html in CONCEPTS.items():
        shot(html, f"boot-{key}", t)
    shot(anim(), "boot-start-animation", t)
    imgs = "".join(f'<img src="{uri(HERE / f"boot-{k}.png", "image/png")}">' for k in CONCEPTS)
    shot(f"""<style>body{{margin:0;background:#111;width:1920px;height:1080px;display:grid;grid-template-columns:repeat(3,1fr);gap:12px;padding:12px;box-sizing:border-box;align-content:center}}
img{{width:100%;border-radius:8px}}</style>{imgs}""", "boot-sheet", t)
