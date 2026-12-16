# 첫 게시물 시안 렌더(일회성, 운영자 OK 전). 그림 1개 + 검정 한 줄 + 빨강 한 줄 + 회색 출처
import json
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
HERE = Path(__file__).parent; F = HERE.parents[1] / "tools" / "fonts"
HEAVY = str(F / "BlackHanSans-Regular.ttf"); BODY = str(F / "Pretendard-Bold.otf")
W, H = 1080, 1350; RED = (229, 57, 53); INK = (25, 25, 25); GRAY = (150, 150, 150); MID = (189, 189, 189); PAPER = (250, 247, 240)
S = json.load(open(HERE / "script.json")); cards = S["cards"]
for c in cards:
    for k in ("line", "punch"): c[k] = c[k].replace("·", ", ")
def font(p, s): return ImageFont.truetype(p, s)
def fit(d, s, p, size, maxw, mins=44):
    while size > mins and d.textlength(s, font=font(p, size)) > maxw: size -= 4
    return font(p, size)
def ctext(d, y, s, f, fill, cx=W / 2):
    d.text((cx - d.textlength(s, font=f) / 2, y), s, font=f, fill=fill)
def wrap(d, s, f, maxw):
    out, line = [], ""
    for w in s.split(" "):
        t = (line + " " + w).strip()
        if d.textlength(t, font=f) > maxw and line: out.append(line); line = w
        else: line = t
    return out + [line]
def base(card):
    c = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(c)
    ctext(d, 975, card["line"], fit(d, card["line"], HEAVY, 92, W - 110), INK)
    ctext(d, 1085, card["punch"], fit(d, card["punch"], HEAVY, 96, W - 110), RED)
    sf = font(BODY, 28); y = 1218
    for l in wrap(d, card["src"], sf, W - 100)[:3]: ctext(d, y, l, sf, GRAY); y += 36
    d.text((W - 92, 34), f"{card['n']}/7", font=font(BODY, 30), fill=GRAY)
    return c, d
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
def bowl(d, x0, x1, ybot, fill=PAPER, rice=True):
    hgt = (x1 - x0) * 0.42
    d.pieslice([x0, ybot - 2 * hgt, x1, ybot], 0, 180, fill=fill, outline=INK, width=6)
    if rice: d.chord([x0 + 10, ybot - hgt - (x1 - x0) * 0.18, x1 - 10, ybot - hgt + (x1 - x0) * 0.18], 180, 360, fill="white", outline=INK, width=5)
out = []
# 1 표지
c, d = base(cards[0]); t1 = stack(d, 60, 24); t2 = stack(d, 612, 18)
ctext(d, t1 - 78, "24개", font(HEAVY, 60), INK, 262); ctext(d, t2 - 78, "18개", font(HEAVY, 60), INK, 814)
ctext(d, 560, "?", font(HEAVY, 220), INK, 540); out.append(c)
# 2 용기 + 동전 더미(높이 = 100g당 가격 비례)
def coins(d, cx, base_y, n, col):
    for i in range(n):
        y = base_y - (i + 1) * 24; d.ellipse([cx - 95, y, cx + 95, y + 34], fill=col, outline=INK, width=4)
    return base_y - n * 24
c, d = base(cards[1])
for x0, val, col, lab in [(130, 494, RED, "18개 묶음"), (650, 573, PAPER, "24개 묶음")]:
    container(d, x0, 730, 300, 130); top = coins(d, x0 + 150, 736, int(val * 0.85) // 24, col)
    ctext(d, top - 96, f"{val}원", font(HEAVY, 78), RED if col == RED else INK, x0 + 150)
    ctext(d, 880, lab, font(BODY, 36), INK, x0 + 150)
out.append(c)
# 3 큰 용기 + 166 동전 + 작은 용기 24개
c, d = base(cards[2]); container(d, 90, 560, 470, 230)
d.ellipse([235, 330, 415, 510], fill=RED, outline=INK, width=4); ctext(d, 382, "166", font(HEAVY, 70), "white", 325)
ctext(d, 810, "한 그릇 = 210g", font(BODY, 32), GRAY, 325)
for i in range(24):
    container(d, 640 + (i % 4) * 92, 300 + (i // 4) * 62, 80, 48)
ctext(d, 700, "×24 = 약 4,000원", font(HEAVY, 52), RED, 805); out.append(c)
# 4 옵션 버튼 + 용기 + 동전 더미
c, d = base(cards[3])
for x0, lab, val, col in [(130, "6개", 682, RED), (650, "10개", 729, PAPER)]:
    d.rounded_rectangle([x0 + 20, 150, x0 + 280, 250], radius=50, fill="white", outline=RED if col == RED else INK, width=8)
    ctext(d, 165, lab, font(HEAVY, 62), RED if col == RED else INK, x0 + 150)
    container(d, x0, 730, 300, 130); top = coins(d, x0 + 150, 736, int(val * 0.5) // 24, col)
    ctext(d, top - 80, f"{val}원", font(HEAVY, 64), RED if col == RED else INK, x0 + 150)
out.append(c)
# 5 선물상자 격자(라인아트)
c, d = base(cards[4]); k = 0
for r in range(7):
    for q in range(7):
        if k >= 43: break
        x, y = 175 + q * 104, 140 + r * 104; red = k < 36
        d.rounded_rectangle([x, y + 14, x + 90, y + 90], radius=6, fill=RED if red else PAPER, outline=INK, width=4)
        d.rectangle([x - 4, y + 6, x + 94, y + 26], fill=RED if red else PAPER, outline=INK, width=4)
        d.line([(x + 45, y + 6), (x + 45, y + 90)], fill="white" if red else INK, width=5)
        k += 1
ctext(d, 880, "빨강 36종 = 낱개로 사는 게 더 쌌다", font(BODY, 34), INK); out.append(c)
# 6 계산법
c, d = base(cards[5])
for cy, s in [(300, "가격"), (680, "g")]:
    d.ellipse([430, cy - 110, 650, cy + 110], fill=PAPER, outline=INK, width=6); ctext(d, cy - 50 - (10 if s == "g" else 0), s, font(HEAVY, 92 if s == "가격" else 120), INK, 540)
d.rectangle([290, 483, 790, 497], fill=RED); ctext(d, 450, "×100", font(HEAVY, 80), RED, 900); out.append(c)
# 7 마지막: 1장 복귀
c, d = base(cards[6]); stack(d, 60, 24, bottom=830); stack(d, 612, 18, bottom=830)
for x in (60, 612):
    tx, ty = x + 122, 842
    d.rounded_rectangle([tx, ty, tx + 160, ty + 90], radius=8, fill="white", outline=INK, width=4)
    d.rectangle([tx + 90, ty + 52, tx + 150, ty + 82], fill=(235, 235, 235), outline=INK, width=2)
    d.ellipse([tx + 70, ty + 28, tx + 170, ty + 106], outline=RED, width=7)
out.append(c)
for i, im in enumerate(out, 1): im.save(HERE / f"{i:02d}.png")
tw, th = 360, 450; sh = Image.new("RGB", (4 * (tw + 12) + 12, 2 * (th + 12) + 12), (235, 235, 235))
for i, im in enumerate(out): sh.paste(im.resize((tw, th)), (12 + (i % 4) * (tw + 12), 12 + (i // 4) * (th + 12)))
sh.save(HERE / "한눈에보기.png")
