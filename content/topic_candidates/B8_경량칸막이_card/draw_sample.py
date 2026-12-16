"""B8 샘플용(S4 낙서 도구 복사) 임시 그림(손그림 흉내 낙서). 정식 일러스트가 아니다.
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



WALLC = (236, 232, 222)


def wall(img, d, cx, cy, s=1.0, mood="smile", seed=0, arms="down", hole=False):
    """경량칸막이 캐릭터: 세로로 긴 판 + 얼굴."""
    w, h = 150 * s, 300 * s
    x0, y0 = cx - w / 2, cy - h / 2
    hatch_fill(img, rect(x0, y0, x0 + w, y0 + h), WALLC, seed, gap=14)
    pencil_line(d, rect(x0, y0, x0 + w, y0 + h), seed, closed=True)
    ey = y0 + 90 * s
    for dx in (-25, 25):
        d.ellipse((cx + dx * s - 7 * s, ey - 7 * s, cx + dx * s + 7 * s, ey + 7 * s), fill=LINE)
    for dx in (-45, 45):
        d.ellipse((cx + dx * s - 10 * s, ey + 10 * s, cx + dx * s + 10 * s, ey + 20 * s), fill=BLUSH)
    if mood == "shout":
        d.ellipse((cx - 9 * s, ey + 14 * s, cx + 9 * s, ey + 34 * s), outline=LINE, width=4)
    elif mood == "sad":
        d.arc((cx - 14 * s, ey + 20 * s, cx + 14 * s, ey + 40 * s), 200, 340, fill=LINE, width=4)
    else:
        d.arc((cx - 14 * s, ey + 6 * s, cx + 14 * s, ey + 30 * s), 20, 160, fill=LINE, width=4)
    if arms == "up":
        pencil_line(d, [(x0, cy), (x0 - 40 * s, cy - 60 * s)], seed + 11)
        pencil_line(d, [(x0 + w, cy), (x0 + w + 40 * s, cy - 60 * s)], seed + 12)
    elif arms == "point":
        pencil_line(d, [(x0, cy), (x0 - 30 * s, cy + 40 * s)], seed + 11)
        pencil_line(d, [(x0 + w, cy), (x0 + w + 80 * s, cy - 10 * s)], seed + 12)
    else:
        pencil_line(d, [(x0, cy), (x0 - 30 * s, cy + 45 * s)], seed + 11)
        pencil_line(d, [(x0 + w, cy), (x0 + w + 30 * s, cy + 45 * s)], seed + 12)
    if hole:
        hp = [(cx - 40 * s, y0 + h - 120 * s), (cx + 30 * s, y0 + h - 140 * s), (cx + 45 * s, y0 + h - 40 * s), (cx - 35 * s, y0 + h - 30 * s)]
        d.polygon(hp, fill=(250, 243, 230))
        pencil_line(d, hp, seed + 5, closed=True, width=4)


def door_arrow(d, x0, y, x1, seed=0):
    pencil_line(d, [(x0, y), (x1, y)], seed, width=6, fill=(60, 150, 90))
    pencil_line(d, [(x1 - 30, y - 20), (x1, y), (x1 - 30, y + 20)], seed + 1, width=6, fill=(60, 150, 90))


img, d = canvas()  # 00: 베란다 사이 벽 캐릭터, 양쪽 집
pencil_line(d, rect(80, 300, 420, 712), 1, closed=True, width=4)
pencil_line(d, rect(580, 300, 920, 712), 2, closed=True, width=4)
wall(img, d, 500, 560, 0.95, "smile", 3, arms="up")
surprise(d, 560, 380, 4)
save(img, "00")

img, d = canvas()  # 01: 이름표 대신 손가락으로 자기를 가리키는 벽
wall(img, d, 400, 560, 1.0, "smile", 5, arms="point")
save(img, "01")

img, d = canvas()  # 02: 벽 아래에 구멍, 녹색 화살표가 통과
wall(img, d, 500, 560, 1.0, "shout", 6, hole=True)
door_arrow(d, 250, 640, 750, 7)
save(img, "02")

img, d = canvas()  # 03: 왼쪽 집 현관 쪽 연기, 오른쪽으로 화살표
for k in range(4):
    pencil_line(d, [(130 + k * 30, 600), (150 + k * 30, 450), (120 + k * 30, 330)], 8 + k, width=5, fill=(150, 150, 150))
wall(img, d, 520, 560, 0.9, "smile", 9)
door_arrow(d, 300, 520, 800, 10)
save(img, "03")

img, d = canvas()  # 04: 새 아파트엔 바닥 사다리 구멍(하향식 피난구) 그림
wall(img, d, 280, 560, 0.85, "smile", 11, arms="point")
hatch_fill(img, rect(560, 640, 800, 700), (200, 200, 200), 12)
pencil_line(d, rect(560, 640, 800, 700), 12, closed=True)
for k in range(4):
    pencil_line(d, [(600 + k * 50, 645), (600 + k * 50, 695)], 13 + k, width=4)
save(img, "04")

img, d = canvas()  # 05: 벽 앞을 막은 상자 더미, 벽은 시무룩
wall(img, d, 500, 560, 1.0, "sad", 14)
for k in range(3):
    box(img, d, 360 + k * 40, 600 - k * 100, 640 - k * 40, 712 - k * 100, BOX, seed=20 + k)
save(img, "05")

img, d = canvas()  # 99: 상자 치우고 활짝 웃는 벽, 옆에 문 모양
wall(img, d, 450, 470, 1.6, "smile", 30, arms="up")
door_arrow(d, 700, 600, 900, 31)
save(img, "99")
print("ok")
