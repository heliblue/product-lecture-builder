# 핫팩 쉬운 버전 시안(일회성, 운영자 OK 전)
import json
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
HERE = Path(__file__).parent; F = HERE.parents[2] / "tools" / "fonts"
HEAVY = str(F / "BlackHanSans-Regular.ttf"); BODY = str(F / "Pretendard-Bold.otf")
W, H = 1080, 1350; RED = (229, 57, 53); INK = (25, 25, 25); GRAY = (150, 150, 150); PAPER = (250, 247, 240)
cards = json.load(open(HERE / "script.json"))["cards"]; N = len(cards)
for c in cards:
    for k in ("line", "punch"): c[k] = c[k].replace("·", ", ").replace("℃", "도")
def font(p, s): return ImageFont.truetype(p, s)
def fit(d, s, p, size, maxw, mins=44):
    while size > mins and d.textlength(s, font=font(p, size)) > maxw: size -= 4
    return font(p, size)
def ctext(d, y, s, f, fill, cx=W / 2): d.text((cx - d.textlength(s, font=f) / 2, y), s, font=f, fill=fill)
def wrap(d, s, f, maxw):
    out, line = [], ""
    for w in s.split(" "):
        t = (line + " " + w).strip()
        if d.textlength(t, font=f) > maxw and line: out.append(line); line = w
        else: line = t
    return out + [line]
def adband(d):
    d.rectangle([80, 40, 640, 102], fill=INK); d.text((98, 50), "광고 | 쿠팡 파트너스 수수료 받음", font=font(BODY, 36), fill="white")
def base(card, ad=True):
    c = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(c)
    ctext(d, 960, card["line"], fit(d, card["line"], BODY, 72, W - 120), INK)
    ctext(d, 1065, card["punch"], fit(d, card["punch"], HEAVY, 100, W - 100), RED)
    sf = font(BODY, 28); y = 1235
    for l in wrap(d, card["source"], sf, W - 100)[:1]: ctext(d, y, l, sf, GRAY); y += 34
    d.text((W - 140, 50), f"{card['n']}/{N}", font=font(BODY, 30), fill=GRAY)
    if ad: adband(d)
    return c, d
def capsule(d, cx, cy, w, h, red_left=True, lw=6):
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2; r = min(w, h) * 0.4
    d.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=PAPER, outline=INK, width=lw)
    a, b = x0 + w / 3, x0 + 2 * w / 3
    if red_left:
        m = Image.new("L", (W, H), 0); md = ImageDraw.Draw(m); md.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=255)
        md.rectangle([a, 0, W, H], fill=0); d._image.paste(RED, mask=m)
        d.rounded_rectangle([x0, y0, x1, y1], radius=r, outline=INK, width=lw)
    for x in (a, b): d.line([x, y0 + lw, x, y1 - lw], fill=INK, width=max(3, lw - 1))
def report(d, stamp, marks, rows=6):
    d.rectangle([240, 170, 840, 860 if rows == 6 else 480], fill=PAPER, outline=INK, width=5)
    for i in range(rows):
        y = 290 + i * 95; d.line([400, y, 780, y], fill=INK, width=3)
        cx, cy = 340, y - 22; d.ellipse([cx - 25, cy - 25, cx + 25, cy + 25], fill="white", outline=INK, width=4)
        if marks[i] == "v": d.line([cx - 13, cy, cx - 3, cy + 12, cx + 15, cy - 12], fill=INK, width=6)
        elif marks[i] == "-": d.line([cx - 13, cy, cx + 13, cy], fill=INK, width=6)
    d.ellipse([635, 145, 805, 315], fill="white", outline=RED, width=8)
    f = fit(d, stamp, HEAVY, 60, 140); ctext(d, 230 - f.size * 0.6, stamp, f, RED, 720)
def hotpack(d, x0, y0, x1, y1, lw=6, label=None):
    d.rounded_rectangle([x0, y0, x1, y1], radius=min(60, (x1 - x0) // 6), fill=PAPER, outline=INK, width=lw)
    zig = [(x, y0 + 30 + (12 if k % 2 else 0)) for k, x in enumerate(range(x0 + 30, x1 - 29, 24))]
    d.line(zig, fill=INK, width=max(2, lw - 2))
def thermo(d, fill_to=None):
    d.rounded_rectangle([500, 180, 580, 800], radius=40, fill=PAPER, outline=INK, width=6)
    d.ellipse([455, 765, 625, 935], fill=RED if fill_to else PAPER, outline=INK, width=6)
    if fill_to: d.rectangle([512, fill_to, 568, 800], fill=RED); d.ellipse([455, 765, 625, 935], fill=RED, outline=INK, width=6); d.rectangle([512, fill_to, 568, 790], fill=RED)
def draw(card, d):
    p = card["pic"]
    if p == "pack":
        hotpack(d, 300, 230, 780, 860); d.rectangle([370, 520, 710, 660], outline=INK, width=4); ctext(d, 532, "10시간", font(HEAVY, 80), INK); d.line([400, 685, 680, 685], fill=RED, width=14)
    elif p == "thermo40":
        thermo(d, 480); d.line([580, 480, 620, 480], fill=INK, width=4); d.text((640, 440), "40도", font=font(HEAVY, 64), fill=INK)
    elif p == "thermo70":
        thermo(d)
        d.line([440, 240, 640, 240], fill=RED, width=12); d.text((660, 200), "70도", font=font(HEAVY, 64), fill=RED)
    elif p == "shirt":
        d.polygon([(330, 260), (450, 210), (540, 260), (630, 210), (750, 260), (860, 400), (770, 460), (740, 420), (740, 860), (340, 860), (340, 420), (310, 460), (220, 400)], fill=PAPER, outline=INK, width=6)
        d.rounded_rectangle([460, 480, 620, 680], radius=24, fill=RED, outline=INK, width=5)
    elif p == "tag":
        d.polygon([(260, 560), (360, 330), (820, 330), (820, 790), (360, 790)], fill=PAPER, outline=INK, width=6)
        d.ellipse([300, 535, 350, 585], fill="white", outline=INK, width=4)
        ctext(d, 440, "가격", font(HEAVY, 72), INK, 600); ctext(d, 600, "시간", font(HEAVY, 72), INK, 600)
        d.line([450, 560, 750, 560], fill=RED, width=10); d.text((380, 500), "÷", font=font(HEAVY, 90), fill=RED)
out = []
for i, card in enumerate(cards):
    c, d = base(card, ad=True); draw(card, d); out.append(c)
for i, im in enumerate(out, 1): im.save(HERE / f"{i:02d}.png")
sheet = Image.new("RGB", (5 * 270 + 60, 358), "white")
for i, im in enumerate(out): sheet.paste(im.resize((270, 338)), (10 + i * 280, 10))
sheet.save(HERE / "한눈에보기.png"); print("ok", len(out))
