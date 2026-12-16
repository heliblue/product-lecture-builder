"""S4 샘플용 임시 그림(손그림 흉내 낙서). 정식 일러스트가 아니다.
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


# 00 표지: 큰 묶음 더미 밑에 깔린 작은 가격표
img, d = canvas()
for row in range(4):
    for col in range(3 - row % 2):
        x = 300 + col * 150 + (row % 2) * 75
        box(img, d, x, 600 - row * 120, x + 140, 712 - row * 120, BOX if (row + col) % 2 else BOX2, seed=row * 10 + col)
tag(img, d, 230, 650, 0.8, "shout", 5, arms="up")
surprise(d, 150, 560, 3)
save(img, "00")

# 01: 높은 더미 vs 낮은 더미, 낮은 쪽을 가리킴
img, d = canvas()
for k in range(5):
    box(img, d, 120, 600 - k * 110, 330, 712 - k * 110, BOX, seed=k)
for k in range(3):
    box(img, d, 640, 600 - k * 110, 850, 712 - k * 110, BOX2, seed=20 + k)
tag(img, d, 480, 600, 0.95, "smile", 9, arms="point")
save(img, "01")

# 02: 저울 양쪽 봉지, 잠깐 손바닥
img, d = canvas()
pencil_line(d, [(500, 700), (500, 330)], 1, width=7)
pencil_line(d, [(250, 360), (750, 300)], 2, width=7)
for x, y, n in ((250, 360, 2), (750, 300, 4)):
    pencil_line(d, [(x - 90, y + 60), (x, y), (x + 90, y + 60)], 3 + n, width=4)
    for k in range(n):
        bx = x - 80 + k * (160 / n)
        hatch_fill(img, rect(bx, y + 60 - 70, bx + 150 / n, y + 60), (230, 200, 160), k + n)
        pencil_line(d, rect(bx, y + 60 - 70, bx + 150 / n, y + 60), k + n, closed=True, width=4)
tag(img, d, 520, 560, 0.9, "shout", 4, arms="up")
save(img, "02")

# 03: 버튼 두 개 사이에서 뛰어오름
img, d = canvas()
for i, x in enumerate((180, 620)):
    hatch_fill(img, rect(x, 520, x + 220, 640), (200, 215, 235), 30 + i)
    pencil_line(d, rect(x, 520, x + 220, 640), 30 + i, closed=True)
tag(img, d, 510, 330, 0.95, "smile", 6, arms="up")
for k in range(3):
    pencil_line(d, [(460 + k * 40, 470), (470 + k * 40, 500)], 40 + k, width=4)
save(img, "03")

# 04: 생수 탑 옆에서 하품
img, d = canvas()
for row in range(4):
    for col in range(4 - row):
        x = 430 + col * 110 + row * 55
        y = 600 - row * 120
        hatch_fill(img, rect(x, y, x + 90, y + 112), SKY, row * 7 + col)
        pencil_line(d, rect(x, y, x + 90, y + 112), row * 7 + col, closed=True, width=4)
        pencil_line(d, rect(x + 30, y - 18, x + 60, y), row * 7 + col + 1, closed=True, width=3)
tag(img, d, 230, 610, 0.95, "sleep", 7)
for k, (x, y) in enumerate(((300, 470), (335, 430), (375, 385))):
    pencil_line(d, [(x, y), (x + 22 + k * 6, y), (x, y + 22 + k * 6), (x + 22 + k * 6, y + 22 + k * 6)], 50 + k, width=4)
save(img, "04")

# 05: 빈 가격표 자리, 계산기 들고 외출
img, d = canvas()
pencil_line(d, rect(160, 380, 420, 560), 60, closed=True, width=5)
for k in range(5):
    pencil_line(d, [(170 + k * 50, 390), (200 + k * 50, 550)], 61 + k, width=2, fill=(200, 180, 150))
tag(img, d, 650, 560, 0.95, "smile", 8)
hatch_fill(img, rect(760, 470, 860, 600), (180, 180, 180), 70)
pencil_line(d, rect(760, 470, 860, 600), 70, closed=True, width=4)
for r_ in range(3):
    for c_ in range(3):
        d.rectangle((772 + c_ * 30, 520 + r_ * 24, 792 + c_ * 30, 536 + r_ * 24), outline=LINE, width=2)
save(img, "05")

# 06: 가격표 자리에 물음표, 캐릭터는 휴대폰
img, d = canvas()
pencil_line(d, rect(170, 360, 430, 560), 80, closed=True, width=5)
qmark(d, 300, 430, 1.6, 81)
tag(img, d, 660, 570, 0.95, "smile", 9, arms="up")
hatch_fill(img, rect(700, 380, 790, 520), (90, 90, 110), 82)
pencil_line(d, rect(700, 380, 790, 520), 82, closed=True, width=4)
d.ellipse((732, 398, 758, 424), outline=(250, 243, 230), width=3)
save(img, "06")

# 07: 쌍둥이 가격표가 서로 노려봄
img, d = canvas()
tag(img, d, 320, 520, 1.0, "grr", 10)
tag(img, d, 700, 520, 1.0, "grr", 11)
for k in range(4):
    pencil_line(d, [(470 + k * 20, 470 + (k % 2) * 20), (480 + k * 20, 490 - (k % 2) * 20)], 90 + k, width=4, fill=(200, 70, 60))
save(img, "07")

# 08: 리본 선물상자 vs 줄 세운 낱개
img, d = canvas()
box(img, d, 140, 460, 420, 712, (230, 150, 140), 100)
pencil_line(d, [(280, 460), (280, 712)], 101, width=8, fill=(180, 60, 70))
pencil_line(d, [(140, 586), (420, 586)], 102, width=8, fill=(180, 60, 70))
for k, a in enumerate((0.6, 2.5)):
    pencil_line(d, [(280, 460), (280 + 70 * math.cos(a), 410 + 30 * math.sin(a)), (280 + 80 * math.cos(a), 450)], 103 + k, width=6, fill=(180, 60, 70))
for k in range(4):
    box(img, d, 560 + k * 95, 620, 640 + k * 95, 712, BOX2, 110 + k)
tag(img, d, 740, 470, 0.85, "point", 12, arms="point")
save(img, "08")

# 99: 커진 캐릭터가 손 흔들기
img, d = canvas()
tag(img, d, 500, 420, 2.1, "wave", 13, arms="up")
for k in range(3):
    pencil_line(d, [(250 - k * 20, 260 + k * 30), (215 - k * 20, 250 + k * 30)], 120 + k, width=4)
save(img, "99")
print("ok", sorted(p.name for p in OUT.iterdir()))
