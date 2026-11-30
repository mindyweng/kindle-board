"""Render the Kindle whiteboard for given dates.

Usage: python render/render.py [--date YYYY-MM-DD] [--days N] [--out board] [--no-weather]
Writes <out>/YYYY-MM-DD-am.png (question) and -pm.png (answer) for each day,
plus <out>/default.png. Weather comes from Open-Meteo (San Jose, °F).
"""
import argparse, datetime, json, os, sys, urllib.request
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.dirname(__file__))
from design import *
from illus import cloud, desert, cake, maths, bubbles

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TZ = ZoneInfo("America/Los_Angeles")
LAT, LON = 37.3382, -121.8863
ILL = {"octopus": octopus, "moon": moon, "bee": bee, "giraffe": giraffe, "bird": bird, "clock": clock,
       "sky": sky, "cloud": cloud, "desert": desert, "cake": cake, "maths": maths, "bubbles": bubbles}

SANS_L=lambda s:F("NotoSansCJK-Regular.ttc",s); MED_L=lambda s:F("NotoSansCJK-Medium.ttc",s)
BOLD_L=lambda s:F("NotoSansCJK-Bold.ttc",s); BLACK_L=lambda s:F("NotoSansCJK-Black.ttc",s)

# ---------------- content ----------------
def content_for(date, pool):
    start = datetime.date.fromisoformat(pool["start"])
    n = (date - start).days
    d = dict(pool["days"][n % len(pool["days"])])
    d["quote"] = pool["quotes"][n % len(pool["quotes"])]
    return d

# ---------------- weather ----------------
def fetch_weather(dates):
    url = ("https://api.open-meteo.com/v1/forecast?latitude=%s&longitude=%s"
           "&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max"
           "&temperature_unit=fahrenheit&timezone=America%%2FLos_Angeles&forecast_days=7") % (LAT, LON)
    try:
        with urllib.request.urlopen(url, timeout=20) as r:
            d = json.load(r)["daily"]
    except Exception as e:
        print("weather unavailable:", e); return {}
    out = {}
    for i, day in enumerate(d["time"]):
        out[day] = dict(code=d["weather_code"][i], hi=round(d["temperature_2m_max"][i]),
                        lo=round(d["temperature_2m_min"][i]), rain=d["precipitation_probability_max"][i] or 0)
    return out

def kind(code):
    if code in (0, 1): return "sun"
    if code == 2: return "partly"
    if code == 3: return "cloud"
    if code in (45, 48): return "fog"
    if 71 <= code <= 77 or code in (85, 86): return "snow"
    if code >= 95: return "storm"
    return "rain"

LABEL = {"sun": "Sunny", "partly": "Partly cloudy", "cloud": "Cloudy", "fog": "Foggy",
         "snow": "Snowy", "storm": "Stormy", "rain": "Rainy"}

def tip(w):
    if w["rain"] >= 50 or kind(w["code"]) in ("rain", "storm"): return "Bring an umbrella!"
    if w["lo"] < 45: return "Wear a warm coat!"
    if w["lo"] < 55: return "Bring a jacket!"
    if w["hi"] >= 85: return "Drink lots of water!"
    return "Have a great day!"

def wicon(c, k, x, y, s):
    cx, cy = x + s/2, y + s/2
    def sun(cx, cy, r):
        for i in range(8):
            a = i/8*2*math.pi
            c.line([(cx+r*1.35*math.cos(a), cy+r*1.35*math.sin(a)), (cx+r*1.75*math.cos(a), cy+r*1.75*math.sin(a))], r*.22)
        c.ell(cx, cy, r, fill=INK)
    def cl(cx, cy, r, fill=255):
        for bx, by, br in [(-.55,.15,.5),(0,-.15,.7),(.6,.15,.5)]:
            c.ell(cx+bx*r, cy+by*r, br*r, fill=fill, outline=INK, width=r*.12)
        c.rect(cx-1.05*r, cy+.1*r, cx+1.1*r, cy+.65*r, r=.3*r, fill=fill, outline=INK, width=r*.12)
        c.rect(cx-.95*r, cy+.02*r, cx+1.0*r, cy+.53*r, fill=fill)
    if k == "sun": sun(cx, cy, s*.24)
    elif k == "partly": sun(cx+s*.14, cy-s*.14, s*.16); cl(cx-s*.05, cy+s*.1, s*.26)
    elif k == "cloud": cl(cx, cy, s*.32, fill=LIGHT)
    elif k == "fog":
        for i in range(3): c.line([(x+s*.12, y+s*(.35+i*.17)), (x+s*.88, y+s*(.35+i*.17))], s*.07, fill=DARK if i%2 else INK)
    elif k == "snow":
        cl(cx, cy-s*.12, s*.27)
        for dx in (-.2, 0, .2): c.ell(cx+dx*s, cy+s*.32, s*.04, fill=INK)
    else:
        cl(cx, cy-s*.12, s*.27, fill=LIGHT)
        for dx in (-.2, 0, .2): c.line([(cx+dx*s, cy+s*.22), (cx+dx*s-s*.05, cy+s*.38)], s*.05)
        if k == "storm": c.poly([(cx, cy+s*.1), (cx-s*.08, cy+s*.3), (cx, cy+s*.3), (cx-s*.06, cy+s*.46), (cx+s*.1, cy+s*.24), (cx+s*.02, cy+s*.24)], fill=INK)

# ---------------- layout ----------------
def wrapw(c, t, f, maxw):
    lines, cur = [], ""
    for w in t.split(" "):
        nxt = (cur + " " + w).strip()
        if cur and c.tw(nxt, f) > maxw: lines.append(cur); cur = w
        else: cur = nxt
    lines.append(cur); return lines

def para(c, x, y, t, f, maxw, lh, fill=INK, draw=True):
    for ln in wrapw(c, t, f, maxw):
        if draw: c.text(x, y, ln, f, fill)
        y += lh
    return y

def quote(c, y, lines, size, sq=True):
    for ln in lines: c.center(y, ln, SERIF(size)); y += int(size*1.38)
    if sq: squiggle(c, W/2-130, W/2+130, y+int(size*.25), amp=9, waves=4, w=6, fill=MID); y += int(size*.6)
    return y

def fit_quote(c, y0, y1, lines, sizes=(104,92,80,70,60,52,46,40), sq=True):
    for s in sizes:
        h = len(lines)*int(s*1.38) + (int(s*.6) if sq else 0)
        if h <= y1 - y0: return quote(c, y0 + (y1-y0-h)/2, lines, s, sq)
    return y0

def header(c, date, w):
    halftone(c, W-60, 40, 330, step=28, maxr=12, fill=MID)
    num = str(date.day); f = BLACK_L(210); c.text(M-8, 30, num, f)
    nx = M + c.tw(num, f) + 34
    c.text(nx, 100, date.strftime("%B").upper(), BOLD_L(42))
    c.text(nx, 160, date.strftime("%A"), SANS_L(46), fill=DARK)
    for i in range(7):
        x = M + 12 + i*58
        if i == date.weekday(): c.ell(x, 355, 17, fill=INK)
        else: c.ell(x, 355, 9, fill=MID if i < 5 else LIGHT)
    if w:
        # weather badge: white pill over the halftone, top-right
        bx0, by0, bx1, by1 = W-M-470, 230, W-M+20, 380
        c.rect(bx0, by0, bx1, by1, r=44, fill=255, outline=INK, width=5)
        wicon(c, kind(w["code"]), bx0+18, by0+14, 122)
        t = f"{w['hi']}°/{w['lo']}°"; c.text(bx0+158, by0+12, t, BLACK_L(54))
        c.text(bx0+160, by0+88, tip(w), MED_L(30), fill=DARK)

def chip_l(c, x, y, t, inv=True, size=32): return chip(c, x, y, t, size=size, inv=inv)
def card(c, y0, h): c.rect(M-20, y0, W-M+20, y0+h, r=48, fill=LIGHT)

def mission(c, y, t):
    w = chip_l(c, M, y-4, "MISSION", inv=False, size=28)
    return para(c, M+w+22, y, t, SANS_L(38), W-2*M-w-22, 54, DARK)

def riddle_box(c, y, q, a=None):
    tw = W-2*M-170
    qf = BOLD_L(42) if a is None else MED_L(36); ql = 60 if a is None else 52
    qh = para(c, 0, 0, q, qf, tw, ql, draw=False)
    h = max(170, 44+qh+(70 if a else 0)+44)
    c.rect(M-20, y, W-M+20, y+h, r=40, fill=255, outline=INK, width=5)
    halftone(c, W-M-40, y+h-30, 110, step=22, maxr=8, fill=LIGHT)
    cx, cy = W-M-60, y+h/2; c.ell(cx, cy, 48, fill=INK); c.center(cy-46, "?", BLACK_L(64), fill=255, cx=cx)
    chip_l(c, M+10, y-26, "RIDDLE", size=28)
    yy = para(c, M+10, y+44, q, qf, tw, ql, INK if a is None else DARK)
    if a: c.text(M+10, yy+6, a, BLACK_L(50))
    return y+h+34

def press_hint(c, y):
    t = "Press the power button for the answer"; f = MED_L(32); w = c.tw(t, f)+120
    x = (W-w)/2; c.rect(x, y, x+w, y+64, r=32, fill=INK)
    c.ell(x+42, y+32, 15, outline=255, width=4); c.rect(x+39, y+12, x+45, y+30, fill=255)
    c.text(x+76, y+10, t, f, fill=255); return y+96

def am(date, d, w):
    c = C(); header(c, date, w)
    chip_l(c, M, 440, d["topic"]); y = 520
    qf = BLACK_L(60); th = para(c, 0, 0, d["q"], qf, W-2*M-320, 78, draw=False)
    h = max(320, th+100); card(c, y, h)
    ILL[d["ill"]](c, W-M-260, y+(h-250)/2, 250)
    para(c, M+20, y+(h-th)/2-8, d["q"], qf, W-2*M-320, 78)
    y = mission(c, y+h+44, d["mission"]) + 40
    y = riddle_box(c, y, d["riddle"][0])
    y = press_hint(c, y)
    fit_quote(c, y, H-60, d["quote"])
    return c.out()

def pm(date, d, w, nxt):
    c = C(); header(c, date, w)
    cw = chip_l(c, M, 440, "ANSWER"); c.text(M+cw+22, 446, d["topic"], BOLD_L(34)); y = 520
    qh = para(c, 0, 0, d["q"], MED_L(36), W-2*M-300, 50, draw=False)
    ah = para(c, 0, 0, d["a"], BOLD_L(48), W-2*M-60, 66, draw=False)
    top = max(qh+40, 240); h = 50+top+ah+40; card(c, y, h)
    ILL[d["ill"]](c, W-M-240, y+30, 220)
    para(c, M+20, y+50, d["q"], MED_L(36), W-2*M-300, 50, DARK)
    para(c, M+20, y+50+top, d["a"], BOLD_L(48), W-2*M-60, 66)
    y = riddle_box(c, y+h+56, d["riddle"][0], d["riddle"][1])
    fit_quote(c, y, 1450, d["quote"], sizes=(80,70,60,52,46,40), sq=False)
    c.line([(M, 1470), (W-M, 1470)], 3, fill=MID)
    c.text(M, 1508, f"Tomorrow: {nxt['topic'].title()}", MED_L(38), fill=DARK)
    ILL[nxt["ill"]](c, W-M-120, 1490, 120)
    return c.out()

def default_img():
    c = C(); halftone(c, W/2, H/2-60, 520, step=34, maxr=15, fill=LIGHT)
    quote(c, 650, ["Be kind.", "You are loved."], 120)
    return c.out()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=datetime.datetime.now(TZ).date().isoformat())
    ap.add_argument("--days", type=int, default=2)
    ap.add_argument("--out", default=os.path.join(ROOT, "board"))
    ap.add_argument("--no-weather", action="store_true")
    a = ap.parse_args()
    pool = json.load(open(os.path.join(ROOT, "content", "pool.json")))
    start = datetime.date.fromisoformat(a.date)
    dates = [start + datetime.timedelta(days=i) for i in range(a.days)]
    weather = {} if a.no_weather else fetch_weather(dates)
    os.makedirs(a.out, exist_ok=True)
    for dt in dates:
        s = dt.isoformat(); d = content_for(dt, pool); nxt = content_for(dt + datetime.timedelta(days=1), pool)
        w = weather.get(s)
        am(dt, d, w).save(f"{a.out}/{s}-am.png"); pm(dt, d, w, nxt).save(f"{a.out}/{s}-pm.png")
        print("rendered", s, "weather" if w else "no weather")
    default_img().save(f"{a.out}/default.png")

if __name__ == "__main__":
    main()
