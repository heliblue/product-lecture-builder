"""시안 2차: A2(흰 바탕 볼드 + 손 형광펜), D(메모앱 캡처형). 운영자 OK 전까지 시안.

1차 피드백: A 볼드 훅이 그나마 낫지만 AI 같음 / B 매거진 탈락 / C 배경 뺀 건 괜찮지만 별로.
AI 같은 요소를 뺀다: 알약 라벨, 형광 라임+검정, 완벽한 사각 강조, 진행 막대, 모든 장 같은 틀.
대신 손맛: 삐뚤한 형광펜, 살짝 기운 밑줄, 메모 캡처처럼 '그냥 적은' 느낌.
"""
from __future__ import annotations

import random
from pathlib import Path

from PIL import Image, ImageDraw

from samples_v2 import CASES, CHECK, F, HOOK, REVEAL, TOTAL, W, H, wrap

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "content" / "_samples"


def marker(img, box, color=(255, 226, 60), seed=0, alpha=170):
    """손으로 칠한 듯한 형광펜: 가장자리 들쭉날쭉, 살짝 기울기, 반투명 겹침."""
    rnd = random.Random(seed)
    x0, y0, x1, y1 = box
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    tilt = rnd.uniform(-6, 6)
    pts_top, pts_bot = [], []
    steps = 8
    for i in range(steps + 1):
        x = x0 - 10 + (x1 - x0 + 20) * i / steps
        t = tilt * (i / steps - 0.5)
        pts_top.append((x, y0 + t + rnd.uniform(-4, 4)))
        pts_bot.append((x, y1 + t + rnd.uniform(-4, 4)))
    d.polygon(pts_top + pts_bot[::-1], fill=color + (alpha,))
    base = img.convert("RGBA")
    # 곱하기 느낌: 글자 위에 칠해도 글자가 보이게 먼저 칠하고 글자를 나중에 쓴다
    return Image.alpha_composite(base, layer).convert("RGB")


def hand_underline(d, x0, x1, y, color, seed=0, width=7):
    rnd = random.Random(seed)
    pts = [(x0 + (x1 - x0) * i / 10, y + rnd.uniform(-3, 3) + (i / 10) * rnd.uniform(-6, 2)) for i in range(11)]
    d.line(pts, fill=color, width=width, joint="curve")


def text_runs(d, x, y, line, fnt):
    """==강조== 구간 위치를 돌려준다 (형광펜을 먼저 칠하려고)."""
    spans, cx = [], x
    for i, part in enumerate(line.split("==")):
        w = d.textlength(part, font=fnt)
        if i % 2 == 1 and part:
            spans.append((cx, cx + w))
        cx += w
    return spans


def draw_block(img, x, y, text, fnt, fill, max_w, gap=1.25, seed=0, hl=(255, 226, 60)):
    d = ImageDraw.Draw(img)
    lines = wrap(d, text, fnt, max_w)
    # 1) 형광펜
    yy = y
    for k, ln in enumerate(lines):
        for a, b in text_runs(d, x, yy, ln, fnt):
            img = marker(img, (a, yy + fnt.size * 0.42, b, yy + fnt.size * 1.08), hl, seed + k)
        yy += int(fnt.size * gap)
    # 2) 글자
    d = ImageDraw.Draw(img)
    yy = y
    for ln in lines:
        d.text((x, yy), ln.replace("==", ""), font=fnt, fill=fill)
        yy += int(fnt.size * gap)
    return img, yy


# ---------------- A2: 흰 바탕 볼드 + 손 형광펜 ----------------
INK = (17, 17, 17)
GRAY = (120, 120, 120)


def a2_pages():
    pages = []
    M = 84

    def base(i):
        img = Image.new("RGB", (W, H), (255, 255, 255))
        d = ImageDraw.Draw(img)
        d.text((M, H - 92), "@계정명", font=F("preb", 30), fill=GRAY)
        return img, d

    # 1 표지
    img, d = base(1)
    img, y = draw_block(img, M, 330, HOOK["title"], F("bhs", 158), INK, W - 2 * M, 1.14, seed=3)
    d = ImageDraw.Draw(img)
    d.text((M, y + 50), "진짜 범인은 따로 있어요", font=F("preb", 52), fill=INK)
    hand_underline(d, M, M + d.textlength("진짜 범인은 따로 있어요", font=F("preb", 52)), y + 122, (255, 80, 50), seed=2)
    d.text((W - M - d.textlength("넘겨보세요 →", font=F("preb", 38)), H - 98), "넘겨보세요 →", font=F("preb", 38), fill=INK)
    pages.append(img)

    # 2 공개
    img, d = base(2)
    img, y = draw_block(img, M, 400, "범인은\n==환경==입니다", F("bhs", 170), INK, W - 2 * M, 1.12, seed=7)
    d = ImageDraw.Draw(img)
    for k, ln in enumerate(REVEAL["body"].split("\n")):
        d.text((M, y + 60 + k * 78), ln, font=F("preb", 56), fill=GRAY)
    pages.append(img)

    # 3~6 사례: 질문(작게, 회색) → 해결(크게) — 장마다 배치를 조금씩 다르게
    for k, (q, why, fix) in enumerate(CASES, 3):
        img, d = base(k)
        top = [300, 340, 280, 320][k - 3]
        d.text((M, top), f"{k - 2}", font=F("bhs", 120), fill=(255, 80, 50))
        d.text((M + 100, top + 30), q, font=F("preb", 50), fill=INK)
        d.text((M + 100, top + 100), why, font=F("pre", 44), fill=GRAY)
        img, y = draw_block(img, M, top + 300, fix.replace("==", "", 0), F("bhs", 112), INK, W - 2 * M, 1.18, seed=10 + k)
        pages.append(img)

    # 7 체크리스트
    img, d = base(TOTAL)
    img, y = draw_block(img, M, 230, CHECK["title"], F("bhs", 120), INK, W - 2 * M, 1.1, seed=21)
    d = ImageDraw.Draw(img)
    y += 60
    for n, it in enumerate(CHECK["items"]):
        rnd = random.Random(n)
        bx = M + rnd.uniform(-2, 2)
        d.rectangle((bx, y + 8, bx + 58, y + 66), outline=INK, width=5)
        d.text((M + 92, y), it, font=F("preb", 62), fill=INK)
        y += 118
    d.text((M, y + 50), "저장해두고 일주일 뒤에 체크", font=F("preb", 50), fill=INK)
    hand_underline(d, M, M + d.textlength("저장해두고 일주일 뒤에 체크", font=F("preb", 50)), y + 118, (255, 80, 50), seed=5)
    d.text((M, y + 160), CHECK["q"], font=F("pre", 44), fill=GRAY)
    pages.append(img)
    return pages


# ---------------- D: 메모앱 캡처형 ----------------
MEMO_Y = (226, 172, 0)


def d_pages():
    pages = []
    M = 64

    def base(date_txt="2026년 12월 16일 오전 9:12"):
        img = Image.new("RGB", (W, H), (255, 255, 255))
        d = ImageDraw.Draw(img)
        d.text((M, 70), "‹ 메모", font=F("pre", 46), fill=MEMO_Y)
        d.text((W - M - 70, 66), "···", font=F("preb", 46), fill=MEMO_Y)
        d.text(((W - d.textlength(date_txt, font=F("pre", 30))) / 2, 170), date_txt, font=F("pre", 30), fill=(160, 160, 160))
        return img, d

    def body(img, y, lines, size=50, gap=1.55, seed=0):
        for k, (kind, txt) in enumerate(lines):
            d = ImageDraw.Draw(img)
            if kind == "h":
                img, y = draw_block(img, M, y, txt, F("prex", 84), INK, W - 2 * M, 1.22, seed=seed + k)
                y += 24
            elif kind == "c":  # 체크박스
                d.ellipse((M, y + 10, M + 50, y + 60), outline=(200, 200, 200), width=4)
                img, yy = draw_block(img, M + 76, y, txt, F("pre", size), INK, W - 2 * M - 76, gap, seed=seed + k)
                y = yy
            elif kind == "g":
                y += int(size * 0.8)
            else:
                img, y = draw_block(img, M, y, txt, F("pre", size), INK if kind == "p" else (140, 140, 140),
                                    W - 2 * M, gap, seed=seed + k)
        return img

    pages.append(body(base()[0], 300, [
        ("h", "작심삼일,\n==의지 탓 아님=="), ("g", ""),
        ("p", "매번 자책했다면"), ("p", "진짜 범인은 따로 있음"), ("g", ""), ("s", "(넘겨서 계속)")], seed=1))
    pages.append(body(base()[0], 300, [
        ("h", "범인 = ==환경=="), ("g", ""),
        ("p", "눈앞에 있으면 하고"), ("p", "안 보이면 안 함"), ("g", ""), ("p", "→ 의지 말고 ==배치==를 바꾸기")], seed=4))
    for k, (q, why, fix) in enumerate(CASES, 3):
        pages.append(body(base()[0], 320, [
            ("h", f"{k - 2}. {q}"), ("s", f"이유: {why}"), ("g", ""),
            ("p", f"→ {fix}")], size=56, seed=10 * k))
    pages.append(body(base()[0], 300, [
        ("h", "오늘 ==하나만== 체크"), ("g", "")] + [("c", it) for it in CHECK["items"]] + [
        ("g", ""), ("s", "저장해두고 일주일 뒤에 다시 보기"), ("s", CHECK["q"])], size=54, seed=70))
    return pages


def save(pages, name):
    out = OUT / name
    out.mkdir(parents=True, exist_ok=True)
    for p in out.glob("*.png"):
        p.unlink()
    for i, im in enumerate(pages, 1):
        im.save(out / f"{i:02d}.png", optimize=True)
    return pages


if __name__ == "__main__":
    from samples_v2 import compare
    a2 = save(a2_pages(), "스타일A2_손형광펜")
    dd = save(d_pages(), "스타일D_메모캡처")
    compare([("A2 흰 바탕 + 손 형광펜", a2), ("D 메모앱 캡처", dd)], OUT / "비교_2차.png")
    print("저장:", OUT / "비교_2차.png")
