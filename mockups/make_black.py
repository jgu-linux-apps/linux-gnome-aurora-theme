"""Compare the current Aurora dark palette with black proposals: panel, menu, Quick Settings, calendar, dock, app window.
Local preview only. Usage: python3 make_black.py WALLPAPER.jpg OUT.png"""
import base64, os, subprocess, sys, tempfile
from pathlib import Path

WALL, OUT = Path(sys.argv[1]), Path(sys.argv[2])
MODE = sys.argv[3] if len(sys.argv) > 3 else "shades"
AURORA = dict(fill="linear-gradient(90deg,#8b5cf6,#22b8e6)", today="linear-gradient(135deg,#a855f7,#22d3ee)", on="#fff")
ROOTS = [Path("/usr/share/icons/Yaru/scalable"), Path("/usr/share/icons/Adwaita/symbolic")]

VARIANTS = [
    ("Obecny ciemny (navy‑violet)", dict(text="#ecebff", t2="rgba(236,235,255,.68)", glass="rgba(40,30,78,.70)", panel="rgba(40,30,78,.30)",
        rim="rgba(124,160,255,.22)", card="rgba(255,255,255,.065)", cardRim="rgba(255,255,255,.08)", select="rgba(76,104,188,.34)",
        win="rgba(40,31,76,.92)", side="rgba(30,23,60,.55)", dock="rgba(40,30,78,.55)")),
    ("A · Grafit (jak macOS)", dict(text="#f2f2f7", t2="rgba(242,242,247,.66)", glass="rgba(30,30,33,.72)", panel="rgba(28,28,31,.30)",
        rim="rgba(255,255,255,.13)", card="rgba(255,255,255,.07)", cardRim="rgba(255,255,255,.08)", select="rgba(76,104,188,.38)",
        win="rgba(32,32,35,.94)", side="rgba(22,22,25,.60)", dock="rgba(30,30,33,.55)")),
    ("B · Prawie czarny (OLED)", dict(text="#f5f5f7", t2="rgba(245,245,247,.62)", glass="rgba(8,8,10,.84)", panel="rgba(0,0,0,.50)",
        rim="rgba(255,255,255,.10)", card="rgba(255,255,255,.06)", cardRim="rgba(255,255,255,.07)", select="rgba(76,104,188,.40)",
        win="rgba(10,10,12,.97)", side="rgba(0,0,0,.55)", dock="rgba(6,6,8,.70)")),
]

BLACK = VARIANTS[2][1]
ACCENTS = [
    ("Niebieski (jak macOS)", dict(fill="#0a84ff", today="#0a84ff", on="#fff", select="rgba(10,132,255,.32)")),
    ("Grafit / srebrny", dict(fill="#d8d8de", today="#e5e5ea", on="#111", select="rgba(255,255,255,.13)")),
    ("Zorza (zielony → morski)", dict(fill="linear-gradient(90deg,#30d158,#14b8a6)", today="linear-gradient(135deg,#30d158,#14b8a6)", on="#04140c", select="rgba(48,209,88,.24)")),
    ("Bursztyn", dict(fill="#ff9f0a", today="#ff9f0a", on="#1a1000", select="rgba(255,159,10,.26)")),
]
if MODE == "accents":
    VARIANTS = [(f"B · {t}", {**BLACK, **a}) for t, a in ACCENTS]
VARIANTS = [(t, {**AURORA, **p}) for t, p in VARIANTS]

def uri(p, mime):
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()

def ic(names, size=18):
    for n in names.split("|"):
        for r in ROOTS:
            hit = next(iter(r.rglob(f"{n}-symbolic.svg")), None)
            if hit:
                return f'<i class="ic" style="width:{size}px;height:{size}px;-webkit-mask-image:url({uri(hit, "image/svg+xml")})"></i>'
    return f'<i style="width:{size}px"></i>'

def app_icon(name):
    for base in ("/usr/share/icons/Aurora-Icons-Dark", "/usr/share/icons/Papirus-Dark"):
        hit = next(iter(Path(base).rglob(f"{name}.svg")), None) if Path(base).exists() else None
        if hit:
            return f'<img src="{uri(hit, "image/svg+xml")}">'
    return '<b class="ph"></b>'

def cal():
    out = "".join(f'<b class="h">{d}</b>' for d in "PWŚCPSN")
    days = [30] + list(range(1, 32)) + [1, 2, 3]
    for i, d in enumerate(days):
        out += f'<b class="{"dim" if i == 0 or i > 31 else ""}{" today" if i == 22 else ""}">{d}</b>'
    return out

def col(title, p):
    fill = "var(--fill)"
    togs = "".join(f'<div class="tog{" on" if on else ""}">{ic(i)}<span>{t}</span></div>' for i, t, on in
                   (("network-wireless-signal-excellent", "Wi‑Fi", 1), ("bluetooth-active|bluetooth", "Bluetooth", 1),
                    ("night-light", "Nocne światło", 0), ("dark-mode|weather-clear-night", "Styl ciemny", 1)))
    dock = "".join(app_icon(n) for n in ("org.gnome.Nautilus", "firefox", "org.gnome.Settings", "org.gnome.Calculator", "org.gnome.TextEditor", "org.gnome.Ptyxis|org.gnome.Terminal".split("|")[0]))
    rows = "".join(f'<div class="row{" sel" if i == 1 else ""}">{ic(n)}<span>{t}</span></div>' for i, (n, t) in
                   enumerate((("user-home", "Katalog domowy"), ("folder-documents", "Dokumenty"), ("folder-download", "Pobrane"), ("folder-pictures", "Obrazy"), ("folder-music", "Muzyka"))))
    files = "".join(f'<div class="file">{app_icon("folder")}<small>{n}</small></div>' for n in ("Projekty", "Pulpit", "Wideo", "Szablony", "Publiczny", "snap"))
    v = ";".join(f"--{k}:{val}" for k, val in p.items())
    return f"""<section style="{v}"><h2>{title}</h2>
<div class="g panel"><span>{ic("view-app-grid|view-grid")} Aktywności</span><span>22 gru 21:07</span><span>{ic("network-wireless-signal-excellent",16)}{ic("audio-volume-high",16)}{ic("battery-full-charging|battery-level-100-charging",16)}</span></div>
<div class="g qs"><div class="sl">{ic("audio-volume-high")}<div class="tr"><div style="width:70%;background:{fill}"></div></div></div>
<div class="sl">{ic("display-brightness")}<div class="tr"><div style="width:90%;background:{fill}"></div></div></div>
<div class="tg">{togs}</div><div class="menu"><div class="mi">Ustawienia</div><div class="mi sel">Zablokuj ekran</div><div class="mi">Wyłącz…</div></div></div>
<div class="g calp"><div class="t2">wtorek</div><div class="big">22 grudnia 2026</div><div class="grid">{cal()}</div>
<div class="card"><span class="t2">Kijów</span><b>22:07</b></div></div>
<div class="g win"><div class="hb"><span class="side-h">Pliki</span><span class="ttl">Dokumenty</span><span class="wc">{ic("window-minimize",14)}{ic("window-close",14)}</span></div>
<div class="body"><div class="sb">{rows}</div><div class="files">{files}</div></div></div>
<div class="g dock">{dock}</div></section>"""

html = f"""<!doctype html><meta charset=utf-8><style>
*{{box-sizing:border-box;margin:0}} body{{width:{640*len(VARIANTS)}px;height:1080px;overflow:hidden;display:flex;background:#000;font:14px "Ubuntu Sans",Ubuntu,sans-serif}}
section{{position:relative;width:640px;height:1080px;overflow:hidden;color:var(--text);background:url({uri(WALL, "image/jpeg")}) center/cover;border-right:2px solid #000}}
h2{{position:absolute;left:0;right:0;bottom:12px;text-align:center;font-size:20px;color:#fff;text-shadow:0 1px 6px #000}}
.ic{{display:inline-block;flex:none;background:currentColor;-webkit-mask-size:contain;-webkit-mask-repeat:no-repeat;-webkit-mask-position:center}}
.g{{position:absolute;background:var(--glass);backdrop-filter:blur(26px) saturate(1.4);border:1px solid var(--rim);box-shadow:0 12px 34px rgba(0,0,0,.45);border-radius:18px}}
.panel{{left:0;top:0;width:640px;height:32px;border-radius:0;border-width:0 0 1px;background:var(--panel);backdrop-filter:blur(30px) saturate(1.5) brightness(1.08);box-shadow:none;
 display:flex;justify-content:space-between;align-items:center;padding:0 14px;font-weight:700}}
.panel span{{display:flex;gap:8px;align-items:center}}
.qs{{right:8px;top:40px;width:300px;padding:14px}}
.sl{{display:flex;gap:12px;align-items:center;height:32px}} .tr{{flex:1;height:4px;border-radius:9px;background:rgba(255,255,255,.14)}} .tr div{{height:4px;border-radius:9px}}
.tg{{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:8px 0}} .tog{{height:42px;border-radius:13px;background:var(--card);border:1px solid var(--cardRim);display:flex;align-items:center;gap:8px;padding-left:10px;font-weight:500;font-size:13px}}
.tog.on{{background:var(--fill);color:var(--on);border-color:transparent}}
.menu{{border-top:1px solid var(--cardRim);padding-top:6px}} .mi{{padding:7px 10px;border-radius:9px}} .sel{{background:var(--select)}}
.calp{{left:12px;top:40px;width:300px;padding:14px}} .t2{{color:var(--t2);font-weight:600}} .big{{font-size:18px;margin-bottom:8px}}
.grid{{display:grid;grid-template-columns:repeat(7,1fr);font-size:12px;text-align:center}} .grid b{{font-weight:500;height:30px;display:grid;place-items:center;border-radius:99px}}
.grid .h,.dim{{color:var(--t2)}} .today{{background:var(--today);color:var(--on)}}
.card{{margin-top:8px;background:var(--card);border:1px solid var(--cardRim);border-radius:12px;padding:10px;display:flex;justify-content:space-between}}
.win{{left:40px;top:470px;width:560px;height:440px;background:var(--win);border-radius:14px;overflow:hidden;padding:0}}
.hb{{height:44px;display:flex;align-items:center;border-bottom:1px solid var(--cardRim)}} .side-h{{width:170px;padding-left:16px;font-weight:700;height:100%;display:flex;align-items:center;background:var(--side)}}
.ttl{{flex:1;text-align:center;font-weight:700}} .wc{{display:flex;gap:14px;padding-right:14px}}
.body{{display:flex;height:396px}} .sb{{width:170px;background:var(--side);padding:8px}} .row{{display:flex;gap:10px;align-items:center;padding:8px;border-radius:8px}}
.files{{flex:1;display:grid;grid-template-columns:repeat(4,1fr);align-content:start;padding:14px;gap:12px}} .file{{display:flex;flex-direction:column;align-items:center;gap:4px}} .file img{{width:56px}}
.dock{{left:50%;transform:translateX(-50%);bottom:52px;display:flex;gap:10px;padding:8px;background:var(--dock);border-radius:20px}} .dock img{{width:48px;height:48px}} .ph{{width:48px;height:48px;border-radius:12px;background:#555}}
</style>{"".join(col(t, p) for t, p in VARIANTS)}"""

with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as t:
    f = Path(t) / "m.html"; f.write_text(html)
    subprocess.run(["google-chrome", "--headless", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={t}/p", f"--window-size={640*len(VARIANTS)},1080",
                    f"--screenshot={OUT}", f.as_uri()], check=True, timeout=90, stderr=subprocess.DEVNULL)
print(OUT)
