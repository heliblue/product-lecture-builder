"""카드뉴스 스타일 샘플 3종 (운영자 확인용 시안). OK 받은 스타일만 정식 형식으로 저장한다.

같은 원고를 세 스타일로 그린다.
  A 볼드 훅      : 검정 바탕 + 초대형 굵은 고딕 + 형광 강조 (고대비, 오버사이즈 타이포)
  B 매거진        : 오프화이트 바탕 + 굵은 명조 제목 + 흙빛·딥틸 포인트 (에디토리얼)
  C 스레드 말투   : 흰 카드 + 프로필 줄 + 대화체 (쓰레드 게시물 같은 텍스트 중심)

실행: python tools/samples_v2.py  → content/_samples/스타일A|B|C/*.png, 비교.png
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FD = ROOT / "tools" / "fonts"
OUT = ROOT / "content" / "_samples"
W, H = 1080, 1350


def F(name, size):
    files = {
        "pre": "Pretendard-Regular.otf", "preb": "Pretendard-Bold.otf", "prex": "Pretendard-ExtraBold.otf",
        "bhs": "BlackHanSans-Regular.ttf", "doh": "DoHyeon-Regular.ttf", "serif": "NotoSerifKR-Black.ttf",
    }
    return ImageFont.truetype(str(FD / files[name]), size)


def wrap(d, text, fnt, max_w):
    out = []
    for para in text.split("\n"):
        line = ""
        for w in para.split(" "):
            t = f"{line} {w}" if line else w
            if d.textlength(t.replace("==", ""), font=fnt) <= max_w or not line:
                line = t
            else:
                out.append(line)
                line = w
        out.append(line)
    return out


def rich(d, x, y, line, fnt, fill, hl_fill=None, hl_text=None, mode="marker"):
    """==강조== 구간: marker(형광펜 밑줄) | block(색 상자) | color(글자색만)"""
    parts = line.split("==")
    cx = x
    for i, p in enumerate(parts):
        if not p:
            continue
        on = i % 2 == 1
        w = d.textlength(p, font=fnt)
        col = fill
        if on and hl_fill is not None:
            if mode == "marker":
                d.rectangle((cx - 6, y + fnt.size * 0.58, cx + w + 6, y + fnt.size * 1.1), fill=hl_fill)
            elif mode == "block":
                d.rectangle((cx - 10, y - fnt.size * 0.02, cx + w + 10, y + fnt.size * 1.18), fill=hl_fill)
                col = hl_text or fill
            elif mode == "color":
                col = hl_fill
        d.text((cx, y), p, font=fnt, fill=col)
        cx += w


def block(d, x, y, text, fnt, fill, max_w, gap=1.3, **kw):
    for ln in wrap(d, text, fnt, max_w):
        rich(d, x, y, ln, fnt, fill, **kw)
        y += int(fnt.size * gap)
    return y


def block_h(d, text, fnt, max_w, gap=1.3):
    return len(wrap(d, text, fnt, max_w)) * int(fnt.size * gap)


# ---------------- 원고 (훅 강화판) ----------------
HOOK = {"kicker": "작은 변화 01", "title": "작심삼일,\n==의지 탓== 아닙니다", "sub": "진짜 범인은 따로 있어요"}
REVEAL = {"title": "범인은\n==환경==", "body": "눈앞에 있으면 하고,\n안 보이면 안 합니다"}
CASES = [
    ("물을 안 마시는 이유", "물병이 서랍 속에 있어서", "책상 위에 ==꺼내두기=="),
    ("자기 전 폰 보는 이유", "충전기가 침대 옆이라서", "충전기를 ==거실로=="),
    ("아침 운동 못 하는 이유", "운동복 찾다가 끝나서", "전날 밤 ==현관에== 두기"),
    ("일을 시작 못 하는 이유", "할 일이 너무 커서", "'파일 열기'까지만 ==적기=="),
]
CHECK = {"title": "오늘 ==하나만== 체크", "items": ["물병 책상 위로", "충전기 거실로", "운동복 현관에", "첫 동작만 적기"],
         "cta": "저장해두고 일주일 뒤 확인", "q": "당신은 뭐부터 바꿀 건가요?"}
TOTAL = 2 + len(CASES) + 1


# ---------------- 스타일 A: 볼드 훅 ----------------
A = {"bg": (12, 12, 14), "fg": (250, 250, 250), "sub": (140, 140, 148), "acc": (212, 255, 62), "dim": (70, 70, 76)}


def a_frame(i):
    img = Image.new("RGB", (W, H), A["bg"])
    d = ImageDraw.Draw(img)
    d.text((80, 64), "@계정명", font=F("preb", 30), fill=A["sub"])
    d.text((W - 80 - d.textlength(f"{i}/{TOTAL}", font=F("preb", 30)), 64), f"{i}/{TOTAL}", font=F("preb", 30), fill=A["sub"])
    return img, d


def style_a():
    pages = []
    img, d = a_frame(1)
    d.rounded_rectangle((80, 300, 80 + d.textlength(HOOK["kicker"], font=F("preb", 34)) + 56, 366), 33, fill=A["acc"])
    d.text((108, 312), HOOK["kicker"], font=F("preb", 34), fill=A["bg"])
    y = block(d, 80, 420, HOOK["title"], F("bhs", 150), A["fg"], W - 160, 1.12, hl_fill=A["acc"], hl_text=A["bg"], mode="block")
    d.text((80, y + 40), HOOK["sub"], font=F("preb", 50), fill=A["sub"])
    d.text((W - 80 - 90, H - 170), "→", font=F("prex", 110), fill=A["acc"])
    pages.append(img)

    img, d = a_frame(2)
    y = block(d, 80, 380, REVEAL["title"], F("bhs", 200), A["fg"], W - 160, 1.08, hl_fill=A["acc"], mode="color")
    block(d, 80, y + 50, REVEAL["body"], F("preb", 58), A["sub"], W - 160, 1.4)
    pages.append(img)

    for k, (q, why, fix) in enumerate(CASES, 3):
        img, d = a_frame(k)
        d.text((80, 200), f"{k - 2:02d}", font=F("bhs", 150), fill=A["acc"])
        y = block(d, 80, 400, q, F("bhs", 96), A["fg"], W - 160, 1.15)
        y = block(d, 80, y + 40, why, F("preb", 54), A["sub"], W - 160)
        d.line((80, y + 50, W - 80, y + 50), fill=A["dim"], width=3)
        d.text((80, y + 100), "이렇게", font=F("preb", 40), fill=A["acc"])
        block(d, 80, y + 160, fix, F("bhs", 92), A["fg"], W - 160, 1.15, hl_fill=A["acc"], hl_text=A["bg"], mode="block")
        pages.append(img)

    img, d = a_frame(TOTAL)
    y = block(d, 80, 220, CHECK["title"], F("bhs", 120), A["fg"], W - 160, 1.1, hl_fill=A["acc"], mode="color")
    y += 50
    for it in CHECK["items"]:
        d.rounded_rectangle((80, y + 6, 140, y + 66), 12, outline=A["acc"], width=5)
        d.text((176, y), it, font=F("preb", 60), fill=A["fg"])
        y += 120
    d.rounded_rectangle((80, y + 40, W - 80, y + 150), 55, fill=A["acc"])
    t = "🔖 " if False else ""
    msg = t + CHECK["cta"]
    d.text(((W - d.textlength(msg, font=F("prex", 46))) / 2, y + 68), msg, font=F("prex", 46), fill=A["bg"])
    d.text((80, y + 200), CHECK["q"], font=F("preb", 44), fill=A["sub"])
    pages.append(img)
    return pages


# ---------------- 스타일 B: 매거진 ----------------
B = {"bg": (242, 239, 233), "fg": (32, 26, 22), "sub": (120, 108, 98), "acc": (0, 96, 100), "acc2": (150, 60, 50),
     "line": (210, 203, 192)}


def b_frame(i, label="SMALL CHANGE"):
    img = Image.new("RGB", (W, H), B["bg"])
    d = ImageDraw.Draw(img)
    d.text((88, 70), label, font=F("preb", 26), fill=B["sub"])
    s = f"No. {i:02d}"
    d.text((W - 88 - d.textlength(s, font=F("preb", 26)), 70), s, font=F("preb", 26), fill=B["sub"])
    d.line((88, 118, W - 88, 118), fill=B["fg"], width=2)
    d.line((88, H - 110, W - 88, H - 110), fill=B["line"], width=2)
    d.text((88, H - 86), "@계정명", font=F("pre", 26), fill=B["sub"])
    return img, d


def style_b():
    pages = []
    img, d = b_frame(1)
    d.text((88, 330), HOOK["kicker"], font=F("preb", 34), fill=B["acc"])
    y = block(d, 88, 400, HOOK["title"], F("serif", 128), B["fg"], W - 176, 1.2, hl_fill=B["acc"], mode="color")
    d.line((88, y + 30, 248, y + 30), fill=B["fg"], width=4)
    d.text((88, y + 70), HOOK["sub"] + "  →", font=F("pre", 46), fill=B["sub"])
    pages.append(img)

    img, d = b_frame(2)
    y = block(d, 88, 360, REVEAL["title"], F("serif", 190), B["fg"], W - 176, 1.12, hl_fill=B["acc2"], mode="color")
    block(d, 88, y + 60, REVEAL["body"], F("pre", 56), B["sub"], W - 176, 1.5)
    pages.append(img)

    for k, (q, why, fix) in enumerate(CASES, 3):
        img, d = b_frame(k)
        d.text((88, 190), f"{k - 2:02d}", font=F("serif", 220), fill=B["line"])
        y = block(d, 88, 470, q, F("serif", 84), B["fg"], W - 176, 1.25)
        y = block(d, 88, y + 30, "— " + why, F("pre", 50), B["sub"], W - 176, 1.45)
        d.rectangle((88, y + 60, W - 88, y + 250), fill=(232, 228, 220))
        d.rectangle((88, y + 60, 98, y + 250), fill=B["acc"])
        d.text((132, y + 88), "바꿔보기", font=F("preb", 34), fill=B["acc"])
        block(d, 132, y + 146, fix, F("preb", 62), B["fg"], W - 260, 1.2, hl_fill=B["acc"], mode="color")
        pages.append(img)

    img, d = b_frame(TOTAL, "CHECKLIST")
    y = block(d, 88, 220, CHECK["title"], F("serif", 104), B["fg"], W - 176, 1.2, hl_fill=B["acc"], mode="color")
    y += 50
    for n, it in enumerate(CHECK["items"], 1):
        d.line((88, y, W - 88, y), fill=B["line"], width=2)
        d.rectangle((88, y + 38, 138, y + 88), outline=B["fg"], width=3)
        d.text((176, y + 30), it, font=F("preb", 56), fill=B["fg"])
        y += 124
    d.line((88, y, W - 88, y), fill=B["line"], width=2)
    d.text((88, y + 50), "저장해두고, 일주일 뒤 다시 펼쳐보세요.", font=F("preb", 44), fill=B["acc"])
    d.text((88, y + 120), CHECK["q"], font=F("pre", 42), fill=B["sub"])
    pages.append(img)
    return pages


# ---------------- 스타일 C: 스레드 말투 ----------------
C = {"bg": (243, 243, 243), "card": (255, 255, 255), "fg": (16, 16, 16), "sub": (130, 130, 130),
     "acc": (255, 72, 48), "line": (225, 225, 225)}


def c_frame(i):
    img = Image.new("RGB", (W, H), C["bg"])
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((60, 90, W - 60, H - 90), 44, fill=C["card"])
    d.ellipse((110, 140, 194, 224), fill=(30, 30, 30))
    d.text((132, 158), "넛", font=F("preb", 40), fill=(255, 255, 255))
    d.text((216, 146), "계정명", font=F("preb", 38), fill=C["fg"])
    d.text((216, 192), f"작은 변화 연구소 · {i}/{TOTAL}", font=F("pre", 28), fill=C["sub"])
    d.text((W - 170, 160), "···", font=F("preb", 40), fill=C["sub"])
    return img, d


def c_actions(d, y=H - 210):
    x = 116
    for s in ["♡", "💬", "↻", "➤"]:
        pass
    labels = ["좋아요", "댓글", "리포스트", "저장"]
    for lb in labels:
        d.text((x, y), lb, font=F("pre", 28), fill=C["sub"])
        x += d.textlength(lb, font=F("pre", 28)) + 48


def style_c():
    pages = []
    img, d = c_frame(1)
    y = block(d, 116, 330, "작심삼일인 거,\n==의지 탓 아니에요.==", F("prex", 104), C["fg"], W - 232, 1.22, hl_fill=C["acc"], mode="color")
    block(d, 116, y + 40, "매번 자책했다면 이것부터 보세요.\n진짜 범인은 따로 있어요.", F("pre", 48), C["sub"], W - 232, 1.5)
    d.text((116, H - 290), "이어서 보기 →", font=F("preb", 40), fill=C["acc"])
    c_actions(d)
    pages.append(img)

    img, d = c_frame(2)
    y = block(d, 116, 340, "범인은 ==환경==이에요.", F("prex", 96), C["fg"], W - 232, 1.25, hl_fill=C["acc"], mode="color")
    block(d, 116, y + 40, "눈앞에 있으면 하고,\n안 보이면 안 하게 돼요.\n\n그러니 의지 말고 ‘배치’를 바꿔봐요.", F("pre", 52), C["fg"], W - 232, 1.55)
    c_actions(d)
    pages.append(img)

    talk = [
        ("물, 자꾸 까먹죠?", "물병이 서랍 속에 있진 않나요?", "책상 위에 꺼내두세요.\n==눈에 걸리게.=="),
        ("자기 전에 폰 보게 되죠?", "충전기가 침대 옆에 있진 않나요?", "충전기를 거실로 옮겨요.\n==침대엔 폰 없이.=="),
        ("아침 운동, 또 미뤘죠?", "운동복 찾다가 시간 가진 않나요?", "전날 밤 현관에 꺼내둬요.\n==고를 게 하나 줄어요.=="),
        ("일, 시작이 어렵죠?", "할 일을 너무 크게 적진 않았나요?", "‘파일 열기’까지만 적어요.\n==첫 동작만.=="),
    ]
    for k, (q, why, fix) in enumerate(talk, 3):
        img, d = c_frame(k)
        d.text((116, 300), f"{k - 2}.", font=F("prex", 80), fill=C["acc"])
        y = block(d, 116, 410, q, F("prex", 84), C["fg"], W - 232, 1.22)
        y = block(d, 116, y + 30, why, F("pre", 52), C["sub"], W - 232, 1.5)
        d.line((116, y + 40, W - 116, y + 40), fill=C["line"], width=3)
        block(d, 116, y + 90, fix, F("preb", 60), C["fg"], W - 232, 1.45, hl_fill=C["acc"], mode="color")
        c_actions(d)
        pages.append(img)

    img, d = c_frame(TOTAL)
    y = block(d, 116, 300, "오늘은 ==하나만== 해봐요.", F("prex", 88), C["fg"], W - 232, 1.25, hl_fill=C["acc"], mode="color")
    y += 40
    for it in CHECK["items"]:
        d.rounded_rectangle((116, y + 10, 166, y + 60), 12, outline=C["fg"], width=4)
        d.text((196, y), it, font=F("preb", 54), fill=C["fg"])
        y += 100
    block(d, 116, y + 40, "저장해두고 일주일 뒤에 체크해봐요.\n==여러분은 뭐부터 바꿀 거예요?== 댓글로 알려줘요.", F("pre", 44), C["fg"], W - 232, 1.55, hl_fill=C["acc"], mode="color")
    c_actions(d)
    pages.append(img)
    return pages


def center(img, bg, box, ratio=0.45):
    """box 안의 내용을 세로로 가운데(약간 위) 정렬."""
    x0, y0, x1, y1 = box
    region = img.crop(box)
    from PIL import ImageChops
    diff = ImageChops.difference(region, Image.new("RGB", region.size, bg)).convert("L").point(lambda v: 255 if v > 18 else 0)
    bb = diff.getbbox()
    if not bb:
        return img
    content = region.crop((0, bb[1], region.width, bb[3]))
    free = (y1 - y0) - content.height
    if free <= 0:
        return img
    out = img.copy()
    out.paste(Image.new("RGB", region.size, bg), (x0, y0))
    out.paste(content, (x0, y0 + int(free * ratio)))
    return out


def save(pages, name):
    out = OUT / name
    out.mkdir(parents=True, exist_ok=True)
    for p in out.glob("*.png"):
        p.unlink()
    for i, im in enumerate(pages, 1):
        im.save(out / f"{i:02d}.png", optimize=True)
    return pages


def compare(sets, dest, pick=(0, 1, 2, TOTAL - 1), scale=0.3):
    w, h = int(W * scale), int(H * scale)
    pad = 16
    sheet = Image.new("RGB", (len(pick) * (w + pad) + pad, len(sets) * (h + pad + 50) + pad), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for r, (label, pages) in enumerate(sets):
        y = pad + r * (h + pad + 50)
        d.text((pad, y), label, font=F("preb", 34), fill=(20, 20, 20))
        for c, i in enumerate(pick):
            sheet.paste(pages[i].resize((w, h)), (pad + c * (w + pad), y + 50))
    sheet.save(dest, optimize=True)


if __name__ == "__main__":
    a = [center(im, A["bg"], (0, 120, W, H - 120)) if i not in (0,) else im for i, im in enumerate(style_a())]
    b = [center(im, B["bg"], (0, 130, W, H - 120)) for im in style_b()]
    c = [center(im, C["card"], (64, 250, W - 64, H - 240)) for im in style_c()]
    a, b, c = save(a, "스타일A_볼드훅"), save(b, "스타일B_매거진"), save(c, "스타일C_스레드말투")
    compare([("A 볼드 훅", a), ("B 매거진", b), ("C 스레드 말투", c)], OUT / "비교.png")
    print("저장:", OUT)
    sys.exit(0)
