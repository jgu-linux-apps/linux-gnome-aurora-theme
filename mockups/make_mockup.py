"""Render mock-ups of the Aurora panel, calendar and quick settings (local preview only)."""
import base64, os, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
WALL = Path(sys.argv[1])
ROOTS = [Path("/usr/share/icons/Yaru/scalable"), Path("/usr/share/icons/Adwaita/symbolic")]
missing = set()

def uri(p, mime):
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()

def ic(names, size=20):
    for n in names.split("|"):
        for r in ROOTS:
            hit = next(iter(r.rglob(f"{n}-symbolic.svg")), None)
            if hit:
                return f'<i class="ic" style="width:{size}px;height:{size}px;-webkit-mask-image:url({uri(hit, "image/svg+xml")})"></i>'
    missing.add(names)
    return f'<i style="width:{size}px"></i>'

def cal():
    days = [30] + list(range(1, 32)) + list(range(1, 11))
    out = "".join(f'<b class="h">{d}</b>' for d in "PWŚCPSN")
    for i, d in enumerate(days):
        dim = i == 0 or i > 31 or i % 7 > 4
        out += f'<b class="{"dim" if dim else ""}{" today" if i == 21 else ""}">{d:02d}</b>'
    return out

def tog(icon, title, sub="", on=False, menu=False):
    s = f"<small>{sub}</small>" if sub else ""
    m = f'<span class="more">{ic("go-next|pan-end", 16)}</span>' if menu else ""
    return f'<div class="tog {"on" if on else ""}"><span class="main">{ic(icon)}<span class="tx">{title}{s}</span></span>{m}</div>'

def slider(icon, v):
    return f'<div class="sl">{ic(icon)}<div class="tr"><div class="fi" style="width:{v}%"></div><div class="kn" style="left:{v}%"></div></div></div>'

def page(accent):
    aurora = accent == "aurora"
    fill = "linear-gradient(90deg,#8b5cf6,#22b8e6)" if aurora else "#0073e5"
    today = "linear-gradient(135deg,#a855f7,#22d3ee)" if aurora else "#0073e5"
    wx = "".join(f"<span>{t}{ic('weather-overcast|weather-clouds', 32)}<b>{d}°</b></span>"
                 for t, d in zip(("21:00", "22:00", "23:00", "00:00", "01:00"), (5, 4, 4, 4, 4)))
    return f"""<!doctype html><meta charset=utf-8><style>
*{{box-sizing:border-box;margin:0}} body{{width:1920px;height:1080px;overflow:hidden;color:#ecebff;
font:16px "Ubuntu Sans",Ubuntu,sans-serif;background:url({uri(WALL, "image/jpeg")}) center/cover}}
.ic{{display:inline-block;flex:none;background:currentColor;-webkit-mask-size:contain;-webkit-mask-repeat:no-repeat;-webkit-mask-position:center}}
.glass{{position:absolute;background:linear-gradient(135deg,rgba(40,30,78,.70),rgba(12,20,40,.68));
 backdrop-filter:blur(24px);border:1px solid rgba(124,160,255,.22)}}
.panel{{left:0;top:0;width:1920px;height:36px;border-width:0 0 1px;background:linear-gradient(90deg,rgba(40,30,78,.70),rgba(26,25,59,.70));display:flex;align-items:center;
 justify-content:space-between;padding:0 18px;font-weight:700;font-size:15px}}
.panel span{{display:flex;gap:12px;align-items:center}} .panel .c{{position:absolute;left:0;right:0;justify-content:center}}
.dot{{width:34px;height:9px;border-radius:9px;background:#ecebff}} .dot.s{{width:9px;opacity:.5}}
.menu{{border-radius:22px;box-shadow:0 12px 34px rgba(0,0,0,.45);top:44px}}
.cal{{left:553px;width:814px;height:740px;display:flex}}
.msg{{width:482px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;font-size:22px;color:rgba(236,235,255,.5);
 border-right:1px solid rgba(255,255,255,.08);margin:11px 0}}
.side{{flex:1;padding:24px 14px 14px}} .day{{color:rgba(236,235,255,.68);font-weight:700;padding-left:10px}} .date{{font-size:22px;padding-left:10px;color:rgba(236,235,255,.8)}}
.mon{{display:flex;justify-content:space-between;padding:30px 13px 14px;font-weight:500}}
.grid{{display:grid;grid-template-columns:repeat(7,43px);justify-content:center;font-size:13px}}
.grid b{{font-weight:500;width:39px;height:39px;margin:2px;display:grid;place-items:center;border-radius:99px}} .grid .h{{color:rgba(236,235,255,.55);height:30px}} .dim{{color:rgba(236,235,255,.45)}}
.today{{background:{today};color:#fff;font-weight:700!important}}
.card{{background:rgba(255,255,255,.045);border:1px solid rgba(255,255,255,.08);border-radius:15px;padding:13px;margin-top:14px;line-height:31px}}
.card>div{{display:flex;justify-content:space-between}} .f2{{color:rgba(236,235,255,.68)}} .card small{{color:rgba(236,235,255,.46);margin-left:8px}}
.wx span{{display:flex;flex-direction:column;align-items:center;font-size:13px}} .wx b{{font-size:16px}}
.qs{{right:8px;width:434px;padding:18px}} .top{{display:flex;gap:12px;margin-bottom:12px}} .btn{{height:39px;min-width:39px;border-radius:99px;display:flex;gap:8px;align-items:center;justify-content:center;
 background:rgba(255,255,255,.075);border:1px solid rgba(255,255,255,.08)}}
.sl{{display:flex;align-items:center;gap:16px;height:41px;padding:0 6px}} .tr{{flex:1;height:4px;border-radius:9px;background:rgba(255,255,255,.14);position:relative}}
.fi{{height:4px;border-radius:9px;background:{fill}}} .kn{{position:absolute;top:-6px;width:16px;height:16px;margin-left:-8px;border-radius:99px;background:#ecebff}}
.tg{{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:8px}} .tog{{height:52px;border-radius:15px;background:rgba(255,255,255,.075);border:1px solid rgba(255,255,255,.08);display:flex;overflow:hidden}}
.tog.on{{background:{fill};color:#fff;border-color:transparent}} .main{{flex:1;display:flex;align-items:center;gap:10px;padding-left:13px;font-weight:500;white-space:nowrap}} .tx small{{display:block;font-size:13px;font-weight:400;opacity:.85}}
.more{{width:39px;display:grid;place-items:center;border-left:1px solid rgba(255,255,255,.18);background:rgba(255,255,255,.07)}}
</style>
<div class="glass panel"><span><i class="dot"></i><i class="dot s"></i><i class="dot s"></i></span><span class="c">21 gru 21:07</span>
<span>{ic("network-wireless-signal-excellent",18)}{ic("audio-volume-high",18)}{ic("battery-level-100-charging|battery-full-charging",18)}97%</span></div>
<div class="glass menu cal"><div class="msg">{ic("notifications|preferences-system-notifications|notification",84)}Brak powiadomień</div><div class="side">
<div class="day">poniedziałek</div><div class="date">21 grudnia 2026</div><div class="mon">{ic("go-previous|pan-start",16)}grudzień{ic("go-next|pan-end",16)}</div>
<div class="grid">{cal()}</div>
<div class="card"><div class="f2">Zegar światowy</div><div>Kijów<span><b>21:07</b><small>+1</small></span></div><div>Kos<span><b>21:07</b><small>+1</small></span></div></div>
<div class="card"><div class="f2">Pogoda<span>Gdańsk</span></div><div class="wx">{wx}</div></div></div></div>
<div class="glass menu qs"><div class="top"><span class="btn" style="padding:0 14px">{ic("battery-level-100-charging|battery-full-charging")}97%</span><span style="flex:1"></span>
{"".join(f'<span class="btn">{ic(i,18)}</span>' for i in ("screenshooter|applets-screenshooter|camera-photo","emblem-system|preferences-system","system-lock-screen","system-shutdown"))}</div>
{slider("audio-volume-high",81)}{slider("audio-input-microphone|audio-input-microphone-high",26)}{slider("display-brightness",98)}
<div class="tg">{tog("network-wireless-signal-excellent","Wi-Fi","Sieć domowa",1,1)}{tog("network-cellular-signal-none|network-cellular-offline","Połączenie","iPhone",0,1)}
{tog("bluetooth-active|bluetooth","Bluetooth","iPhone",1,1)}{tog("power-profile-balanced","Tryb zasilania","Zrównoważony",0,1)}
{tog("night-light","Nocne światło")}{tog("dark-mode|weather-clear-night","Styl ciemny",on=1)}
{tog("notifications-disabled","Nie przeszkadzać")}{tog("keyboard-brightness|input-keyboard","Klawiatura",on=1,menu=1)}
{tog("airplane-mode","Tryb samolotowy")}{tog("input-touchpad|input-mouse","Touchpad","Mouse only",0,1)}</div></div>"""

for name in ("blue", "aurora"):
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as t:
        f = Path(t) / "m.html"; f.write_text(page(name))
        subprocess.run(["google-chrome", "--headless", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={t}/p", "--window-size=1920,1080",
                        f"--screenshot={HERE}/panel-{name}.png", f.as_uri()], check=True, timeout=90, stderr=subprocess.DEVNULL)
print("missing icons:", missing)
