"""B1 샘플용(S4 낙서 도구 복사) 임시 그림(손그림 흉내 낙서). 정식 일러스트가 아니다.
이미지 생성 도구가 정해지기 전에 운영자에게 '그림이 들어간 모습'을 보여 주려는 용도.
글자·숫자·로고는 그리지 않는다(글자는 카드 아래 텍스트 영역에만).
실행: python3 draw_sample.py → illust/00.png ... 99.png
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent / "illust"
OUT.mkdir(exist_ok=True)
W, H = 1000, 820
LINE = (92, 62, 40)      # 고동색 연필선
PAPER = (250, 243, 230)
TAG = (255, 214, 120)    # 가격표 캐릭터(노랑)
BLUSH = (240, 150, 140)
BOX = (214, 170, 120)
BOX2 = (190, 205, 150)
SKY = (170, 200, 220)


def wob(pts, seed, amp=2.5):
    r = random.Random(seed)
    return [(x + r.uniform(-amp, amp), y + r.uniform(-amp, amp)) for x, y in pts]


def pencil_line(d, pts, seed=0, width=5, fill=LINE, closed=False):
    if closed:
        pts = pts + [pts[0]]
    dense = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 18))
        dense += [(x0 + (x1 - x0) * t / n, y0 + (y1 - y0) * t / n) for t in range(n)]
    dense.append(pts[-1])
    for k in range(2):  # 두 번 겹쳐 그어 연필 느낌
        d.line(wob(dense, seed + k * 97), fill=fill, width=width - k * 2, joint="curve")


def hatch_fill(img, poly, color, seed=0, gap=12):
    """면을 칠하지 않고 대각선 빗금으로 채운다."""
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).polygon(poly, fill=255)
    layer = Image.new("RGB", img.size, color)
    hat = Image.new("L", img.size, 0)
    hd = ImageDraw.Draw(hat)
    r = random.Random(seed)
    for i in range(-H, W + H, gap):
        hd.line((i + r.uniform(-3, 3), H, i + H + r.uniform(-3, 3), 0), fill=200, width=7)
    base = Image.new("L", img.size, 0)
    ImageDraw.Draw(base).polygon(poly, fill=70)  # 옅은 바탕 + 빗금
    from PIL import ImageChops
    m = ImageChops.multiply(mask, ImageChops.lighter(hat, base))
    img.paste(layer, (0, 0), m)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def box(img, d, x0, y0, x1, y1, color=BOX, seed=0):
    hatch_fill(img, rect(x0, y0, x1, y1), color, seed)
    pencil_line(d, rect(x0, y0, x1, y1), seed, closed=True)
    pencil_line(d, [(x0 + 12, (y0 + y1) / 2), (x1 - 12, (y0 + y1) / 2)], seed + 3, width=3)


def tag(img, d, cx, cy, s=1.0, mood="smile", seed=0, arms="down"):
    """가격표 캐릭터: 오각형 꼬리표 + 구멍 + 얼굴."""
    w, h = 150 * s, 110 * s
    poly = [(cx - w / 2, cy - h / 2), (cx + w / 2 - 30 * s, cy - h / 2), (cx + w / 2, cy),
            (cx + w / 2 - 30 * s, cy + h / 2), (cx - w / 2, cy + h / 2)]
    hatch_fill(img, poly, TAG, seed, gap=10)
    pencil_line(d, poly, seed, closed=True)
    hx = cx + w / 2 - 34 * s
    d.ellipse((hx - 8 * s, cy - 8 * s, hx + 8 * s, cy + 8 * s), outline=LINE, width=4)
    # 얼굴
    ex = cx - 22 * s
    if mood == "sleep":
        for dx in (-22, 22):
            pencil_line(d, [(ex + dx * s - 10 * s, cy - 8 * s), (ex + dx * s + 10 * s, cy - 8 * s)], seed + dx, width=4)
    else:
        for dx in (-22, 22):
            d.ellipse((ex + dx * s - 7 * s, cy - 16 * s, ex + dx * s + 7 * s, cy - 2 * s), fill=LINE)
    for dx in (-40, 40):
        d.ellipse((ex + dx * s - 11 * s, cy + 4 * s, ex + dx * s + 11 * s, cy + 14 * s), fill=BLUSH)
    if mood in ("smile", "wave"):
        d.arc((ex - 14 * s, cy - 2 * s, ex + 14 * s, cy + 22 * s), 20, 160, fill=LINE, width=4)
    elif mood == "shout":
        d.ellipse((ex - 10 * s, cy + 4 * s, ex + 10 * s, cy + 26 * s), outline=LINE, width=4)
    elif mood == "sleep":
        d.ellipse((ex - 9 * s, cy + 6 * s, ex + 9 * s, cy + 24 * s), outline=LINE, width=4)
    elif mood == "grr":
        pencil_line(d, [(ex - 14 * s, cy + 14 * s), (ex + 14 * s, cy + 14 * s)], seed + 5, width=4)
        pencil_line(d, [(ex - 34 * s, cy - 26 * s), (ex - 12 * s, cy - 18 * s)], seed + 6, width=4)
        pencil_line(d, [(ex + 34 * s, cy - 26 * s), (ex + 12 * s, cy - 18 * s)], seed + 7, width=4)
    # 팔·다리
    lx, rx = cx - w / 2, cx + w / 2 - 30 * s
    if arms == "up":
        pencil_line(d, [(lx, cy), (lx - 40 * s, cy - 50 * s)], seed + 11)
        pencil_line(d, [(rx, cy + 20 * s), (rx + 30 * s, cy - 40 * s)], seed + 12)
    elif arms == "point":
        pencil_line(d, [(lx, cy + 10 * s), (lx - 30 * s, cy + 40 * s)], seed + 11)
        pencil_line(d, [(rx + 10 * s, cy + 18 * s), (rx + 90 * s, cy + 5 * s)], seed + 12)
    else:
        pencil_line(d, [(lx, cy + 10 * s), (lx - 30 * s, cy + 45 * s)], seed + 11)
        pencil_line(d, [(rx, cy + 30 * s), (rx + 25 * s, cy + 60 * s)], seed + 12)
    for dx in (-30, 20):
        pencil_line(d, [(cx + dx * s, cy + h / 2), (cx + dx * s - 6 * s, cy + h / 2 + 40 * s)], seed + dx)


def surprise(d, x, y, seed=0):
    for k in range(3):
        pencil_line(d, [(x + k * 18, y), (x + k * 18 + 10, y - 34)], seed + k, width=4, fill=(220, 160, 40))


def qmark(d, x, y, s=1.0, seed=0):
    pts = [(x + 30 * s * math.cos(a), y - 20 * s + 30 * s * math.sin(a)) for a in [math.pi * (1.1 + t / 10) for t in range(14)]]
    pencil_line(d, pts + [(x, y + 25 * s)], seed, width=7)
    d.ellipse((x - 6 * s, y + 42 * s, x + 6 * s, y + 54 * s), fill=LINE)


def canvas():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    r = random.Random(1)
    for i in range(0, W + H, 26):  # 종이 결
        d.line((i, 0, i - H, H), fill=(244, 235, 218), width=2 + r.randint(0, 2))
    pencil_line(d, [(60, 720), (940, 720)], 99, width=4)  # 선반
    return img, d


def save(img, name):
    img.save(OUT / f"{name}.png")



SUN = (250, 180, 70)
SEA = (140, 190, 225)
LAND = (170, 205, 140)


def sun(img, d, cx, cy, r, seed=0):
    poly = [(cx + r * math.cos(a / 20 * 2 * math.pi), cy + r * math.sin(a / 20 * 2 * math.pi)) for a in range(20)]
    hatch_fill(img, poly, SUN, seed, gap=10)
    pencil_line(d, poly, seed, closed=True)
    for k in range(12):
        a = k / 12 * 2 * math.pi
        pencil_line(d, [(cx + (r + 15) * math.cos(a), cy + (r + 15) * math.sin(a)), (cx + (r + 45) * math.cos(a), cy + (r + 45) * math.sin(a))], seed + k, width=4, fill=(220, 150, 40))


def earth(img, d, cx, cy, r, seed=0, mood="smile", scarf=False, tilt=False, south_warm=False):
    poly = [(cx + r * math.cos(a / 24 * 2 * math.pi), cy + r * math.sin(a / 24 * 2 * math.pi)) for a in range(24)]
    hatch_fill(img, poly, SEA, seed, gap=10)
    if south_warm:
        half = [p for p in poly if p[1] >= cy] + [(cx - r, cy)]
        hatch_fill(img, half, (245, 170, 120), seed + 5, gap=9)
    blob = [(cx - r * 0.5 + r * 0.35 * math.cos(a / 10 * 2 * math.pi), cy - r * 0.3 + r * 0.25 * math.sin(a / 10 * 2 * math.pi)) for a in range(10)]
    hatch_fill(img, blob, LAND, seed + 1, gap=8)
    pencil_line(d, poly, seed, closed=True)
    if tilt:
        pencil_line(d, [(cx - r * 0.45, cy - r * 1.35), (cx + r * 0.45, cy + r * 1.35)], seed + 2, width=5)
    s = r / 80
    for dx in (-22, 22):
        d.ellipse((cx + dx * s - 7 * s, cy - 8 * s, cx + dx * s + 7 * s, cy + 6 * s), fill=LINE)
    for dx in (-40, 40):
        d.ellipse((cx + dx * s - 10 * s, cy + 12 * s, cx + dx * s + 10 * s, cy + 22 * s), fill=BLUSH)
    if mood == "shiver":
        pencil_line(d, [(cx - 14 * s, cy + 24 * s), (cx - 5 * s, cy + 18 * s), (cx + 5 * s, cy + 24 * s), (cx + 14 * s, cy + 18 * s)], seed + 3, width=4)
    elif mood == "shout":
        d.ellipse((cx - 9 * s, cy + 14 * s, cx + 9 * s, cy + 34 * s), outline=LINE, width=4)
    else:
        d.arc((cx - 14 * s, cy + 6 * s, cx + 14 * s, cy + 30 * s), 20, 160, fill=LINE, width=4)
    if scarf:
        band = [(cx - r * 0.95, cy + r * 0.45), (cx + r * 0.95, cy + r * 0.45), (cx + r * 0.85, cy + r * 0.65), (cx - r * 0.85, cy + r * 0.65)]
        hatch_fill(img, band, (200, 70, 70), seed + 4, gap=8)
        pencil_line(d, band, seed + 4, closed=True, width=4)
        tail = [(cx + r * 0.5, cy + r * 0.6), (cx + r * 0.7, cy + r * 1.2), (cx + r * 0.45, cy + r * 1.2), (cx + r * 0.3, cy + r * 0.62)]
        hatch_fill(img, tail, (200, 70, 70), seed + 6, gap=8)
        pencil_line(d, tail, seed + 6, closed=True, width=4)


def sky():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    r = random.Random(2)
    for i in range(0, W + H, 26):
        d.line((i, 0, i - H, H), fill=(244, 235, 218), width=2 + r.randint(0, 2))
    return img, d


def orbit(d, seed=0):
    pts = [(500 + 380 * math.cos(a / 40 * 2 * math.pi), 410 + 240 * math.sin(a / 40 * 2 * math.pi)) for a in range(40)]
    for k in range(0, 40, 2):
        pencil_line(d, [pts[k], pts[(k + 1) % 40]], seed + k, width=3, fill=(170, 150, 130))


img, d = sky()  # 00 표지: 목도리 두른 지구가 떨고, 태양은 바로 옆에 크다
sun(img, d, 300, 400, 170, 1)
earth(img, d, 740, 450, 120, 2, "shiver", scarf=True)
surprise(d, 820, 290, 3)
save(img, "00")

img, d = sky()  # 01: 타원 궤도, 태양 가까운 쪽에 지구
orbit(d, 10)
sun(img, d, 400, 410, 70, 11)
earth(img, d, 175, 410, 55, 12, "smile", scarf=True)
save(img, "01")

img, d = sky()  # 02: 가까운 지구와 먼 지구
orbit(d, 20)
sun(img, d, 400, 410, 70, 21)
earth(img, d, 175, 410, 55, 22, "smile", scarf=True)
earth(img, d, 860, 410, 45, 23, "smile")
save(img, "02")

img, d = sky()  # 03: 기울어진 자전축, 비스듬한 햇살
sun(img, d, 170, 260, 90, 31)
for k in range(4):
    pencil_line(d, [(300, 260 + k * 60), (560, 330 + k * 70)], 40 + k, width=4, fill=(230, 170, 60))
earth(img, d, 700, 440, 140, 32, "shout", tilt=True)
save(img, "03")

img, d = sky()  # 04: 아래(남반구)가 따뜻한 색인 지구
sun(img, d, 170, 560, 90, 41)
earth(img, d, 620, 410, 190, 42, "smile", south_warm=True)
save(img, "04")

img, d = sky()  # 05: 궤도를 달리는 지구, 속도선
orbit(d, 50)
sun(img, d, 400, 410, 70, 51)
earth(img, d, 200, 560, 55, 52, "shout")
for k in range(4):
    pencil_line(d, [(270 + k * 10, 600 + k * 22), (360 + k * 10, 630 + k * 22)], 53 + k, width=4)
save(img, "05")

img, d = sky()  # 99: 이불 덮은 지구, 창밖에 태양
hatch_fill(img, rect(150, 470, 850, 720), (230, 200, 230), 60)
pencil_line(d, rect(150, 470, 850, 720), 60, closed=True)
earth(img, d, 500, 420, 120, 61, "smile")
hatch_fill(img, rect(150, 520, 850, 720), (210, 180, 220), 62)
pencil_line(d, [(150, 520), (850, 520)], 63, width=5)
sun(img, d, 830, 170, 70, 64)
save(img, "99")
print("ok")
