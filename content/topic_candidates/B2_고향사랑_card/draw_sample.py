"""B2 샘플용(S4 낙서 도구 복사) 임시 그림(손그림 흉내 낙서). 정식 일러스트가 아니다.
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



PAPERW = (255, 255, 252)
COIN = (240, 200, 90)


def doc(img, d, cx, cy, s=1.0, mood="smile", seed=0, arms="down"):
    """계약서 캐릭터: 모서리 접힌 종이 + 줄 + 얼굴."""
    w, h = 130 * s, 170 * s
    x0, y0 = cx - w / 2, cy - h / 2
    poly = [(x0, y0), (x0 + w - 30 * s, y0), (x0 + w, y0 + 30 * s), (x0 + w, y0 + h), (x0, y0 + h)]
    hatch_fill(img, poly, (235, 235, 225), seed, gap=14)
    pencil_line(d, poly, seed, closed=True)
    pencil_line(d, [(x0 + w - 30 * s, y0), (x0 + w - 30 * s, y0 + 30 * s), (x0 + w, y0 + 30 * s)], seed + 1, width=3)
    for k in range(3):
        pencil_line(d, [(x0 + 18 * s, y0 + h - 50 * s + k * 14 * s), (x0 + w - 18 * s, y0 + h - 50 * s + k * 14 * s)], seed + 2 + k, width=2, fill=(170, 150, 130))
    ex, ey = cx, y0 + 55 * s
    for dx in (-20, 20):
        d.ellipse((ex + dx * s - 7 * s, ey - 7 * s, ex + dx * s + 7 * s, ey + 7 * s), fill=LINE)
    for dx in (-38, 38):
        d.ellipse((ex + dx * s - 10 * s, ey + 10 * s, ex + dx * s + 10 * s, ey + 20 * s), fill=BLUSH)
    if mood == "shout":
        d.ellipse((ex - 10 * s, ey + 12 * s, ex + 10 * s, ey + 34 * s), outline=LINE, width=4)
    elif mood == "grr":
        pencil_line(d, [(ex - 14 * s, ey + 24 * s), (ex + 14 * s, ey + 24 * s)], seed + 8, width=4)
    else:
        d.arc((ex - 14 * s, ey + 4 * s, ex + 14 * s, ey + 28 * s), 20, 160, fill=LINE, width=4)
    lx, rx, ay = x0, x0 + w, cy
    if arms == "up":
        pencil_line(d, [(lx, ay), (lx - 40 * s, ay - 60 * s)], seed + 11)
        pencil_line(d, [(rx, ay), (rx + 40 * s, ay - 60 * s)], seed + 12)
    elif arms == "point":
        pencil_line(d, [(lx, ay), (lx - 30 * s, ay + 40 * s)], seed + 11)
        pencil_line(d, [(rx, ay), (rx + 90 * s, ay - 10 * s)], seed + 12)
    elif arms == "stop":
        pencil_line(d, [(lx, ay), (lx - 30 * s, ay + 40 * s)], seed + 11)
        pencil_line(d, [(rx, ay), (rx + 60 * s, ay - 30 * s)], seed + 12)
        d.ellipse((rx + 50 * s, ay - 60 * s, rx + 90 * s, ay - 20 * s), outline=LINE, width=4)
    else:
        pencil_line(d, [(lx, ay), (lx - 30 * s, ay + 45 * s)], seed + 11)
        pencil_line(d, [(rx, ay), (rx + 30 * s, ay + 45 * s)], seed + 12)
    for dx in (-25, 25):
        pencil_line(d, [(cx + dx * s, y0 + h), (cx + dx * s, y0 + h + 40 * s)], seed + 20 + dx)


def coins(img, d, x, n, seed=0, top=720, cut=False):
    for k in range(n):
        y = top - 22 - k * 26
        d.ellipse((x, y, x + 150, y + 30), fill=COIN, outline=LINE, width=4)
    if cut:
        y = top - 22 - n * 26
        for k in range(6):
            d.line((x - 10 + k * 30, y - 8, x + 10 + k * 30, y - 8), fill=(200, 60, 60), width=6)


def calendar(img, d, x0, y0, filled, seed=0):
    for r in range(3):
        for c in range(4):
            i = r * 4 + c
            bx, by = x0 + c * 80, y0 + r * 70
            if i < filled:
                hatch_fill(img, rect(bx, by, bx + 70, by + 60), (230, 150, 140), seed + i)
            pencil_line(d, rect(bx, by, bx + 70, by + 60), seed + i, closed=True, width=4)




def env(img, d, cx, cy, s=1.0, mood="smile", seed=0, arms="down"):
    """기부 봉투 캐릭터: 직사각형 + 삼각 뚜껑 + 하트 씰."""
    w, h = 190 * s, 130 * s
    x0, y0 = cx - w / 2, cy - h / 2
    body = rect(x0, y0, x0 + w, y0 + h)
    hatch_fill(img, body, (245, 235, 205), seed, gap=12)
    pencil_line(d, body, seed, closed=True)
    pencil_line(d, [(x0, y0), (cx, y0 + h * 0.55), (x0 + w, y0)], seed + 1, width=4)
    d.ellipse((cx - 14 * s, y0 + h * 0.48, cx + 14 * s, y0 + h * 0.48 + 26 * s), fill=(200, 70, 70))
    ey = y0 + h * 0.78
    for dx in (-45, 45):
        d.ellipse((cx + dx * s - 6 * s, ey - 6 * s, cx + dx * s + 6 * s, ey + 6 * s), fill=LINE)
        d.ellipse((cx + dx * s * 1.5 - 9 * s, ey + 4 * s, cx + dx * s * 1.5 + 9 * s, ey + 13 * s), fill=BLUSH)
    if mood == "shout":
        d.ellipse((cx - 8 * s, ey + 2 * s, cx + 8 * s, ey + 18 * s), outline=LINE, width=4)
    else:
        d.arc((cx - 12 * s, ey - 4 * s, cx + 12 * s, ey + 14 * s), 20, 160, fill=LINE, width=4)
    if arms == "up":
        pencil_line(d, [(x0, cy), (x0 - 40 * s, cy - 60 * s)], seed + 11)
        pencil_line(d, [(x0 + w, cy), (x0 + w + 40 * s, cy - 60 * s)], seed + 12)
    elif arms == "point":
        pencil_line(d, [(x0, cy), (x0 - 30 * s, cy + 40 * s)], seed + 11)
        pencil_line(d, [(x0 + w, cy), (x0 + w + 90 * s, cy - 10 * s)], seed + 12)
    else:
        pencil_line(d, [(x0, cy), (x0 - 30 * s, cy + 45 * s)], seed + 11)
        pencil_line(d, [(x0 + w, cy), (x0 + w + 30 * s, cy + 45 * s)], seed + 12)
    for dx in (-30, 30):
        pencil_line(d, [(cx + dx * s, y0 + h), (cx + dx * s, y0 + h + 40 * s)], seed + 20 + dx)


def gift(img, d, x0, y0, x1, y1, seed=0):
    box(img, d, x0, y0, x1, y1, (230, 150, 140), seed)
    pencil_line(d, [((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], seed + 1, width=7, fill=(180, 60, 70))


img, d = canvas()  # 00: 봉투가 동전을 내보내는데 동전이 되돌아온다
env(img, d, 330, 560, 1.0, "shout", 1, arms="up")
for k in range(3):
    d.ellipse((560 + k * 80, 380 - k * 40, 650 + k * 80, 410 - k * 40), fill=COIN, outline=LINE, width=4)
pencil_line(d, [(820, 300), (760, 250), (690, 280)], 5, width=4)
surprise(d, 230, 430, 3)
save(img, "00")

img, d = canvas()  # 01: 봉투가 지도 위 먼 마을을 가리킨다
for k, (x, y) in enumerate(((620, 420), (720, 520), (820, 400))):
    hatch_fill(img, [(x, y), (x + 60, y - 60), (x + 120, y), (x + 120, y + 80), (x, y + 80)], (214, 170, 120), 10 + k)
    pencil_line(d, [(x, y), (x + 60, y - 60), (x + 120, y), (x + 120, y + 80), (x, y + 80)], 10 + k, closed=True)
env(img, d, 300, 600, 0.9, "smile", 6, arms="point")
save(img, "01")

img, d = canvas()  # 02: 선물상자가 돌아온다
env(img, d, 300, 600, 0.9, "smile", 7, arms="up")
gift(img, d, 620, 560, 820, 712, 20)
save(img, "02")

img, d = canvas()  # 03: 동전 더미 두 개, 오른쪽이 훨씬 높다
coins(img, d, 480, 3, 1)
coins(img, d, 720, 9, 2)
env(img, d, 250, 600, 0.85, "shout", 8, arms="point")
save(img, "03")

img, d = canvas()  # 04: 큰 동전 더미 대부분이 되돌아오고 작게 남는다
coins(img, d, 640, 2, 3)
for k in range(5):
    d.ellipse((380 + k * 30, 330 - k * 26, 530 + k * 30, 360 - k * 26), fill=COIN, outline=LINE, width=4)
pencil_line(d, [(560, 220), (480, 170), (400, 220)], 9, width=4)
env(img, d, 250, 600, 0.85, "smile", 9)
save(img, "04")

img, d = canvas()  # 05: 12칸 달력 마지막 칸만 봉투로 꽉
calendar(img, d, 420, 300, 0, 40)
for k in range(5):
    pencil_line(d, rect(668 + k * 4, 448 - k * 6, 728 + k * 4, 498 - k * 6), 60 + k, closed=True, width=3)
env(img, d, 230, 600, 0.85, "shout", 10, arms="point")
save(img, "05")

img, d = canvas()  # 99: 봉투가 작은 동전 하나를 들고 웃는다
env(img, d, 500, 430, 2.0, "smile", 13, arms="up")
d.ellipse((800, 200, 900, 230), fill=COIN, outline=LINE, width=4)
save(img, "99")
print("ok")
