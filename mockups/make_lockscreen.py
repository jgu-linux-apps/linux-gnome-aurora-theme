"""Render mock-ups of the Aurora lock screen, dark and light, clock and password states (local preview only)."""
import base64, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
WALL = Path(sys.argv[1])
TAG = sys.argv[2] if len(sys.argv) > 2 else ""
ROOTS = [Path("/usr/share/icons/Yaru/scalable"), Path("/usr/share/icons/Adwaita/symbolic")]


def uri(p, mime):
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


def ic(names, size=18):
    for n in names.split("|"):
        for r in ROOTS:
            hit = next(iter(r.rglob(f"{n}-symbolic.svg")), None)
            if hit:
                return f'<i class="ic" style="width:{size}px;height:{size}px;-webkit-mask-image:url({uri(hit, "image/svg+xml")})"></i>'
    return f'<i style="width:{size}px"></i>'


def page(dark, prompt):
    v = dict(
        text="#ecebff", sub="rgba(236,235,255,.72)", glass="rgba(40,30,78,.46)", rim="rgba(124,160,255,.28)",
        card="rgba(40,30,78,.52)", shade="rgba(10,6,30,.45)", dim="rgba(8,6,24,.28)", smoke="rgba(10,7,28,.34)", entry="rgba(255,255,255,.10)",
        clock="linear-gradient(180deg,rgba(255,255,255,.97) 0%,rgba(226,220,255,.90) 55%,rgba(190,226,255,.86) 100%)",
    ) if dark else dict(
        text="#1f1a3a", sub="rgba(31,26,58,.70)", glass="rgba(226,219,246,.62)", rim="rgba(255,255,255,.65)",
        card="rgba(230,225,247,.70)", shade="rgba(40,30,90,.22)", dim="rgba(214,205,240,.18)", smoke="rgba(30,22,64,.22)", entry="rgba(255,255,255,.55)",
        clock="linear-gradient(180deg,rgba(255,255,255,.98) 0%,rgba(244,240,255,.94) 55%,rgba(226,238,255,.92) 100%)",
    )
    blur = "blur(26px) saturate(1.15)" if prompt else "none"
    notes = "" if prompt else f"""
  <div class="notes">
    <div class="note"><span class="app">{ic("mail-unread|mail-message-new", 16)}</span><div><b>iCloud Mail</b> <small>teraz</small><p>2 nowe wiadomości</p></div></div>
    <div class="note"><span class="app">{ic("x-office-calendar|calendar", 16)}</span><div><b>Kalendarz</b> <small>9:30</small><p>Spotkanie z zespołem za 15 minut</p></div></div>
  </div>"""
    bottom = f"""
  <div class="who">
    <div class="avatar">J</div>
    <div class="name">Jarek</div>
    <div class="entry"><span>Wpisz hasło</span><span class="go">{ic("go-next|pan-end", 16)}</span></div>
    <div class="hint">{ic("input-keyboard", 14)} PL · Anuluj</div>
  </div>""" if prompt else """
  <div class="who">
    <div class="avatar small">J</div>
    <div class="hint">Kliknij lub naciśnij klawisz, aby odblokować</div>
  </div>"""
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: U; src: url('file:///usr/share/fonts/truetype/ubuntu/UbuntuSans[wdth,wght].ttf'); font-weight: 100 800; }}
* {{ box-sizing: border-box; margin: 0 }}
body {{ width: 1920px; height: 1080px; overflow: hidden; font-family: U, sans-serif; color: {v['text']};
  background: url({uri(WALL, 'image/jpeg')}) center/cover; }}
.veil {{ position: absolute; inset: 0; backdrop-filter: {blur}; background: {v['dim'] if prompt else v['smoke']};
  background-image: {'linear-gradient(180deg, rgba(0,0,0,.18), transparent 35%, transparent 70%, rgba(0,0,0,.22))' if dark else 'linear-gradient(180deg, rgba(40,30,90,.10), transparent 35%)'}; }}
.ic {{ display: inline-block; background: currentColor; -webkit-mask-size: contain; -webkit-mask-repeat: no-repeat; -webkit-mask-position: center; vertical-align: middle }}
.status {{ position: absolute; top: 18px; right: 26px; display: flex; gap: 16px; align-items: center; font-size: 17px; font-weight: 500;
  color: #fff; text-shadow: 0 1px 6px rgba(0,0,0,.35) }}
.status .ic {{ filter: drop-shadow(0 1px 3px rgba(0,0,0,.35)) }}
.top {{ position: absolute; top: 96px; width: 100%; text-align: center }}
.date {{ font-size: 30px; font-weight: 560; color: #fff; text-shadow: 0 1px 10px rgba(0,0,0,.30); letter-spacing: .2px }}
.clock {{ font-size: 210px; font-weight: 640; line-height: 1; margin-top: 4px; letter-spacing: -4px; font-variation-settings: 'wdth' 92;
  background: {v['clock']}; -webkit-background-clip: text; color: transparent;
  filter: drop-shadow(0 2px 18px rgba(20,10,60,.30)) drop-shadow(0 0 1px rgba(255,255,255,.6)); }}
.notes {{ position: absolute; top: 470px; left: 50%; transform: translateX(-50%); width: 420px; display: flex; flex-direction: column; gap: 10px }}
.note {{ display: flex; gap: 12px; align-items: flex-start; padding: 14px 16px; border-radius: 20px; background: {v['card']};
  border: 1px solid {v['rim']}; backdrop-filter: blur(24px) saturate(1.2); box-shadow: 0 4px 14px {v['shade']} }}
.note b {{ font-size: 15px; font-weight: 640 }} .note small {{ font-size: 13px; color: {v['sub']}; margin-left: 4px }}
.note p {{ font-size: 15px; color: {v['sub']}; margin-top: 2px }}
.app {{ width: 32px; height: 32px; border-radius: 9px; display: grid; place-items: center; color: #fff; flex: none;
  background: linear-gradient(135deg, #8b5cf6, #22b8e6) }}
.who {{ position: absolute; bottom: 70px; width: 100%; display: flex; flex-direction: column; align-items: center; gap: 12px }}
.avatar {{ width: 128px; height: 128px; border-radius: 50%; display: grid; place-items: center; font-size: 56px; font-weight: 600; color: #fff;
  background: linear-gradient(135deg, #6d4dff, #22b8e6); box-shadow: 0 4px 16px rgba(20,10,60,.35) }}
.avatar.small {{ width: 96px; height: 96px; font-size: 42px }}
.name {{ font-size: 21px; font-weight: 600; color: #fff; text-shadow: 0 1px 8px rgba(0,0,0,.35) }}
.entry {{ width: 290px; height: 42px; border-radius: 21px; display: flex; align-items: center; justify-content: space-between;
  padding: 0 6px 0 18px; font-size: 15px; color: {v['sub']}; background: {v['glass']}; border: 1px solid {v['rim']};
  backdrop-filter: blur(24px) saturate(1.2); box-shadow: 0 4px 14px {v['shade']}, inset 0 1px 0 rgba(255,255,255,{'.10' if dark else '.6'}) }}
.go {{ width: 30px; height: 30px; border-radius: 50%; display: grid; place-items: center; color: #fff; background: linear-gradient(135deg, #8b5cf6, #22b8e6) }}
.hint {{ font-size: 14px; font-weight: 500; color: rgba(255,255,255,.88); text-shadow: 0 1px 6px rgba(0,0,0,.4) }}
</style></head><body><div class="veil"></div>
  <div class="status">PL {ic("network-wireless-signal-excellent|network-wireless", 18)} {ic("battery-level-90-charging|battery-full-charging", 20)} 97%</div>
  <div class="top"><div class="date">wtorek, 22 grudnia</div><div class="clock">10:41</div></div>{notes}{bottom}
</body></html>"""


with tempfile.TemporaryDirectory() as t:
    for dark in (True, False):
        for prompt in (False, True):
            name = f"lock{TAG}-{'dark' if dark else 'light'}-{'password' if prompt else 'clock'}"
            f = Path(t) / f"{name}.html"
            f.write_text(page(dark, prompt))
            subprocess.run(["google-chrome", "--headless", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={t}/p",
                            "--window-size=1920,1080", f"--screenshot={HERE}/{name}.png", f.as_uri()],
                           check=True, timeout=90, stderr=subprocess.DEVNULL)
            print(name)
