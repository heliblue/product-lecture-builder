"""그림체 리스트형 카드뉴스 렌더러 (MVP)

레이아웃: 흰 바탕 / 위쪽 큰 일러스트(가장자리가 흰색으로 번짐)
          / 아래 검정 상황 줄 + 크고 빨간 펀치 줄.
분할 카드(한 장에 두 항목), 마지막 반전 장(괄호 한 줄 + 검정 알약 CTA)을 지원한다.

일러스트는 직접 그리지 않는다. 원고의 image_prompt로 이미지 생성 도구에서 만든 그림을
<출력폴더>/illust/<번호>.png(또는 .jpg)로 넣으면 그 그림을 쓰고, 없으면 그림 자리를 표시한다.

사용:
  python3 tools/illustcard.py content/p2_patch/illust_mvp/script.json
  → 같은 폴더에 01.png ... 와 prompts.md 생성
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
FONTS = ROOT / "fonts"
W, H = 1080, 1350
RED = (168, 22, 32)
INK = (28, 28, 28)
GRAY = (110, 104, 100)
PAPER = (255, 255, 255)

HEAVY = FONTS / "DoHyeon-Regular.ttf"      # 둥근 굵은 고딕 (상황·펀치 줄)
PUNCH = FONTS / "BlackHanSans-Regular.ttf"  # 더 무거운 펀치 줄
BODY = FONTS / "Pretendard-Bold.otf"


def f(path, size):
    return ImageFont.truetype(str(path), size)


def text_w(d, s, font):
    b = d.textbbox((0, 0), s, font=font)
    return b[2] - b[0]


def fit(d, s, path, size, max_w, min_size=36):
    """한 줄에 들어가도록 글자 크기를 줄인다."""
    while size > min_size and text_w(d, s, f(path, size)) > max_w:
        size -= 2
    return f(path, size)


def wrap(d, s, font, max_w):
    """어절 단위 줄바꿈."""
    lines, cur = [], ""
    for word in s.split():
        t = (cur + " " + word).strip()
        if text_w(d, t, font) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def center_text(d, y, s, font, fill):
    d.text(((W - text_w(d, s, font)) // 2, y), s, font=font, fill=fill)
    b = d.textbbox((0, 0), s, font=font)
    return y + (b[3] - b[1]) + int(font.size * 0.28)


def feather_mask(size, radius=60, blur=28):
    w, h = size
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle((blur, blur, w - blur, h - blur), radius=radius, fill=255)
    return m.filter(ImageFilter.GaussianBlur(blur))


def illust(canvas, box, img_path, label, scene):
    """box 안에 일러스트를 채우고 가장자리를 흰색으로 번지게 한다."""
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    if img_path:
        im = Image.open(img_path).convert("RGB")
        r = max(bw / im.width, bh / im.height)
        im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
        l, t = (im.width - bw) // 2, (im.height - bh) // 2
        im = im.crop((l, t, l + bw, t + bh))
    else:
        im = Image.new("RGB", (bw, bh), (247, 239, 226))
        d = ImageDraw.Draw(im)
        for i in range(-bh, bw, 22):  # 색연필 빗금 느낌의 자리 표시
            d.line((i, bh, i + bh, 0), fill=(238, 226, 206), width=6)
        d.rounded_rectangle((40, 40, bw - 40, bh - 40), radius=28, outline=(214, 196, 168), width=4)
        ft = f(HEAVY, 44)
        fs = f(BODY, 28)
        d.text(((bw - text_w(d, label, ft)) // 2, bh // 2 - 90), label, font=ft, fill=(150, 128, 98))
        y = bh // 2 - 20
        for line in wrap(d, scene, fs, bw - 160)[:4]:
            d.text(((bw - text_w(d, line, fs)) // 2, y), line, font=fs, fill=(150, 128, 98))
            y += 40
    canvas.paste(im, (x0, y0), feather_mask((bw, bh)))


def find_img(folder, key):
    for ext in ("png", "jpg", "jpeg", "webp"):
        p = folder / "illust" / f"{key}.{ext}"
        if p.exists():
            return p
    return None


def card_single(folder, key, n, setup, punch, scene, label):
    c = Image.new("RGB", (W, H), PAPER)
    illust(c, (40, 60, W - 40, 880), find_img(folder, key), label, scene)
    d = ImageDraw.Draw(c)
    head = f"{n}. {setup}" if n else setup
    y = 935
    for line in wrap(d, head, f(HEAVY, 66), W - 140)[:2]:
        y = center_text(d, y, line, fit(d, line, HEAVY, 66, W - 140), INK)
    y += 6
    for line in wrap(d, punch, f(PUNCH, 128), W - 120)[:2]:
        y = center_text(d, y, line, fit(d, line, PUNCH, 128, W - 120), RED)
    return c


def card_split(folder, key, a, b):
    c = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(c)
    y = 40
    for i, it in enumerate((a, b)):
        illust(c, (40, y, W - 40, y + 380), find_img(folder, f"{key}{'ab'[i]}"),
               f"그림 자리 {it['n']:02d}", it["scene"])
        y += 392
        head = f"{it['n']}. {it['setup']}"
        y = center_text(d, y, head, fit(d, head, HEAVY, 56, W - 140), INK)
        y = center_text(d, y - 4, it["punch"], fit(d, it["punch"], PUNCH, 82, W - 140), RED)
        if i == 0:
            d.line((W // 2 - 200, y + 6, W // 2 + 200, y + 6), fill=(222, 206, 186), width=3)
            y += 34
    return c


def card_final(folder, key, fin):
    c = Image.new("RGB", (W, H), PAPER)
    illust(c, (40, 50, W - 40, 760), find_img(folder, key), "그림 자리 - 마지막", fin["scene"])
    d = ImageDraw.Draw(c)
    y = 800
    y = center_text(d, y, fin["setup"], fit(d, fin["setup"], HEAVY, 62, W - 140), INK)
    y = center_text(d, y, fin["punch"], fit(d, fin["punch"], PUNCH, 120, W - 140), RED)
    y = center_text(d, y + 4, fin["aside"], fit(d, fin["aside"], HEAVY, 44, W - 160), GRAY)
    ft = fit(d, fin["cta"], HEAVY, 46, W - 240)
    tw = text_w(d, fin["cta"], ft)
    py = max(y + 20, 1180)
    d.rounded_rectangle((W // 2 - tw // 2 - 70, py, W // 2 + tw // 2 + 70, py + 92), radius=46, fill=(24, 24, 24))
    d.text((W // 2 - tw // 2, py + 18), fin["cta"], font=ft, fill=(255, 255, 255))
    return c


def render(script_path):
    script_path = Path(script_path)
    s = json.loads(script_path.read_text(encoding="utf-8"))
    out = script_path.parent
    pages, prompts = [], []

    cv = s["cover"]
    pages.append(card_single(out, "00", None, cv["line1"], cv["punch"], cv["scene"], "그림 자리 - 표지"))
    prompts.append(("00 표지", cv["scene"], cv["image_prompt"]))

    items = s["items"]
    split = set(s.get("split", []))  # 번호 목록. [5]면 5번과 다음 항목을 한 장에 묶는다
    i = 0
    while i < len(items):
        it = items[i]
        key = f"{it['n']:02d}"
        if it["n"] in split and i + 1 < len(items):
            nxt = items[i + 1]
            pages.append(card_split(out, key, it, nxt))
            prompts.append((f"{key}a", it["scene"], it["image_prompt"]))
            prompts.append((f"{key}b", nxt["scene"], nxt["image_prompt"]))
            i += 2
            continue
        pages.append(card_single(out, key, it["n"], it["setup"], it["punch"], it["scene"], f"그림 자리 {key}"))
        prompts.append((key, it["scene"], it["image_prompt"]))
        i += 1

    fin = s["final"]
    pages.append(card_final(out, "99", fin))
    prompts.append(("99 마지막", fin["scene"], fin["image_prompt"]))

    for k, p in enumerate(pages, 1):
        p.save(out / f"{k:02d}.png")

    md = [f"# {s['title']} — 그림 프롬프트", "",
          "이미지 생성 도구에 아래 프롬프트를 넣고 결과를 `illust/<번호>.png`로 저장한 뒤 다시 실행하세요.",
          "분할 카드는 `<번호>a`, `<번호>b`로 저장합니다.", ""]
    for key, scene, prompt in prompts:
        md += [f"## {key}", f"- 장면: {scene}", "", "```", prompt, "```", ""]
    (out / "prompts.md").write_text("\n".join(md), encoding="utf-8")
    return len(pages)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    print(f"{render(sys.argv[1])}장 생성")
