# 즉석밥 쉬운 버전(비제휴, 일회성, 운영자 OK 전)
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
MID = (189, 189, 189)
def container(d, x, y, w=128, h=60):
    # 즉석밥 용기 정면: 위가 넓은 사각 통 + 테두리 턱 + 뚜껑 필름 + 가운데 라벨 띠
    d.polygon([(x + 6, y + 10), (x + w - 6, y + 10), (x + w - 16, y + h), (x + 16, y + h)], fill=(250, 247, 240), outline=INK, width=4)
    d.rounded_rectangle([x, y, x + w, y + 12], radius=4, fill=(215, 215, 215), outline=INK, width=3)
    d.rectangle([x + 34, y + 26, x + w - 34, y + 44], fill=(225, 225, 225))
def stack(d, x, n, fill=MID, bottom=850, cols=3, w=128, h=60, gap=8):
    rows = (n + cols - 1) // cols
    for i in range(n):
        r, q = i // cols, i % cols
        container(d, x + q * (w + gap), bottom - (r + 1) * (h + gap), w, h)
    return bottom - rows * (h + gap)
def coins(d, cx, base_y, n, col):
    for i in range(n):
        y = base_y - (i + 1) * 24; d.ellipse([cx - 95, y, cx + 95, y + 34], fill=col, outline=INK, width=4)
    return base_y - n * 24
def tagbox(d, red_cell=True):
    d.rounded_rectangle([200, 280, 880, 820], radius=30, fill="white", outline=INK, width=6)
    ctext(d, 330, "즉석밥 210g x 18개", font(BODY, 44), INK); ctext(d, 420, "OO,OOO원", font(HEAVY, 96), INK)
    d.rectangle([300, 600, 780, 740], fill=RED if red_cell else "white", outline=INK, width=5)
    ctext(d, 625, "100g당 OOO원", font(HEAVY, 64), "white" if red_cell else INK)
def draw(card, d):
    p = card["pic"]
    if p == "stacks":
        t1 = stack(d, 60, 24); t2 = stack(d, 612, 18)
        ctext(d, t1 - 78, "24개", font(HEAVY, 60), INK, 262); ctext(d, t2 - 78, "18개", font(HEAVY, 60), INK, 814); ctext(d, 560, "?", font(HEAVY, 200), RED, 540)
    elif p in ("coins", "coins2"):
        pairs = [(130, 494, RED, "18개"), (650, 573, PAPER, "24개")] if p == "coins" else [(130, 682, RED, "6개"), (650, 729, PAPER, "10개")]
        k = 0.85 if p == "coins" else 0.6
        for x0, val, col, lab in pairs:
            container(d, x0, 730, 300, 130); top = coins(d, x0 + 150, 736, int(val * k) // 24, col)
            ctext(d, top - 96, f"{val}원", font(HEAVY, 78), RED if col == RED else INK, x0 + 150); ctext(d, 880, lab, font(BODY, 40), INK, x0 + 150)
    elif p == "tag": tagbox(d)
    elif p == "tag2":
        tagbox(d); d.rounded_rectangle([640, 170, 900, 250], radius=40, fill=INK); ctext(d, 182, "표시 의무", font(HEAVY, 44), "white", 770)
out = []
for i, card in enumerate(cards):
    c, d = base(card, ad=False); draw(card, d)
    if card["pic"].startswith("tag"): ctext(d, 760, "(예시 가격표)", font(BODY, 30), GRAY)
    out.append(c)
for i, im in enumerate(out, 1): im.save(HERE / f"{i:02d}.png")
sheet = Image.new("RGB", (5 * 270 + 60, 358), "white")
for i, im in enumerate(out): sheet.paste(im.resize((270, 338)), (10 + i * 280, 10))
sheet.save(HERE / "한눈에보기.png"); print("ok", len(out))
