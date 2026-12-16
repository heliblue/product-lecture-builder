# 캡슐세제 쉬운 버전 시안(일회성, 운영자 OK 전)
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
def draw(card, d):
    p = card["pic"]
    if p == "capsule": capsule(d, 540, 520, 560, 430)
    elif p == "bars":
        sc = 560 / 950
        for x, val, red in ((330, 157, False), (620, 950, True)):
            h = val * sc; d.rectangle([x, 820 - h, x + 140, 820], fill=RED if red else PAPER, outline=INK, width=5)
        d.line([230, 820, 860, 820], fill=INK, width=5)
        ctext(d, 840, "싼 것", font(BODY, 36), GRAY, 400); ctext(d, 840, "비싼 것", font(BODY, 36), GRAY, 690)
        ctext(d, 180, "6배", font(HEAVY, 90), RED, 400)
    elif p == "report": report(d, "양호", "vvvvvv")
    elif p == "beaker":
        d.rounded_rectangle([360, 250, 720, 840], radius=30, fill=PAPER, outline=INK, width=5); d.line([366, 420, 714, 420], fill=INK, width=3)
        capsule(d, 540, 720, 200, 150, red_left=False, lw=4)
        d.rounded_rectangle([800, 300, 840, 790], radius=20, fill="white", outline=INK, width=4)
        d.ellipse([785, 760, 855, 830], fill=RED, outline=INK, width=4); d.rectangle([810, 700, 830, 775], fill=RED)
    elif p == "tub":
        d.rounded_rectangle([300, 220, 780, 850], radius=40, fill=PAPER, outline=INK, width=5); d.rectangle([330, 160, 750, 230], fill=PAPER, outline=INK, width=5)
        d.rectangle([360, 420, 720, 690], outline=INK, width=3)
        for y in (460, 510, 560): d.line([390, y, 690, y], fill=INK, width=3)
        d.rectangle([385, 600, 695, 670], outline=RED, width=8); ctext(d, 612, "1회 사용량", font(HEAVY, 40), INK)
    elif p == "multiply":
        for cx in (300, 780): d.ellipse([cx - 130, 370, cx + 130, 630], fill=PAPER, outline=INK, width=6)
        capsule(d, 300, 500, 150, 110, red_left=False, lw=4); ctext(d, 455, "알 수", font(HEAVY, 72), INK, 780)
        ctext(d, 400, "×", font(HEAVY, 150), RED, 540)
out = []
for i, card in enumerate(cards):
    c, d = base(card, ad=True); draw(card, d); out.append(c)
for i, im in enumerate(out, 1): im.save(HERE / f"{i:02d}.png")
sheet = Image.new("RGB", (3 * 270 + 40, 2 * 338 + 30), "white")
for i, im in enumerate(out): sheet.paste(im.resize((270, 338)), (10 + (i % 3) * 280, 10 + (i // 3) * 348))
sheet.save(HERE / "한눈에보기.png"); print("ok", len(out))
