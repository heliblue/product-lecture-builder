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
RED = (165, 28, 48)    # #A51C30, 레퍼런스 스크린샷에서 눈으로 추정
INK = (30, 30, 30)
GRAY = (110, 94, 85)
PAPER = (255, 255, 255)

# 레퍼런스 서체는 각진 매우 굵은 고딕(둥근 서체 아님) → 두 줄 모두 블랙한산스
HEAVY = FONTS / "BlackHanSans-Regular.ttf"
PUNCH = FONTS / "BlackHanSans-Regular.ttf"
BODY = FONTS / "Pretendard-Bold.otf"
XBODY = FONTS / "Pretendard-ExtraBold.otf"

sys.path.insert(0, str(ROOT))
from common import DISCLOSURE  # noqa: E402

# 블랙한산스에 없는 글자를 바꿔 쓴다(네모 깨짐 방지)
_SUBST = {"·": ", ", "…": "...", "—": "-", "‘": "'", "’": "'", "“": '"', "”": '"'}


def clean(s):
    for a, b in _SUBST.items():
        s = s.replace(a, b)
    return s.replace(" ,", ",").replace(",  ", ", ")


def f(path, size):
    return ImageFont.truetype(str(path), size)


def text_w(d, s, font):
    b = d.textbbox((0, 0), s, font=font)
    return b[2] - b[0]


def fit(d, s, path, size, max_w, min_size=36):
    """한 줄에 들어가도록 글자 크기를 줄인다."""
    s = clean(s).replace("|", " ")
    while size > min_size and text_w(d, s, f(path, size)) > max_w:
        size -= 2
    return f(path, size)


def wrap(d, s, font, max_w):
    """어절 단위 줄바꿈."""
    s = clean(s).replace("|", " ")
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


def wrap_balanced(d, s, font, max_w):
    """두 줄로 나눌 때 두 줄 길이가 비슷하도록 어절 경계를 고른다. '|'가 있으면 그 자리에서 나눈다(원고에서 줄바꿈 지정)."""
    s = clean(s)
    if "|" in s:
        return [part.strip() for part in s.split("|") if part.strip()]
    if text_w(d, s, font) <= max_w:
        return [s]
    words = s.split()
    best = None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        wmax = max(text_w(d, a, font), text_w(d, b, font))
        if best is None or wmax < best[0]:
            best = (wmax, [a, b])
    return best[1] if best and best[0] <= max_w else wrap(d, s, font, max_w)


def fit_lines(d, s, path, size, max_w, max_lines=2, min_size=56):
    """잘라내지 않는다: max_lines 줄 안에 다 들어갈 때까지 글자를 줄인다."""
    while True:
        font = f(path, size)
        lines = wrap_balanced(d, s, font, max_w) if max_lines == 2 else wrap(d, s, font, max_w)
        if (len(lines) <= max_lines and all(text_w(d, ln, font) <= max_w for ln in lines)) or size <= min_size:
            return font, lines
        size -= 4


def center_text(d, y, s, font, fill):
    s = clean(s).replace("|", " ")  # 한 줄로 그릴 때 줄바꿈 표시는 공백으로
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


def disclose(c):
    """제휴 게시물: 대가성 문구를 이미지 안 아래쪽에 넣는다(공정위 지침: 사진 안 또는 본문 첫 부분)."""
    d = ImageDraw.Draw(c)
    ft = f(XBODY, 26)  # 휴대폰에서 읽히게: 굵게, 진한 회색(공정위 '쉽게 알아볼 수 있게')
    y = H - 30 - 2 * 34
    for line in wrap(d, DISCLOSURE, ft, W - 160):
        d.text(((W - text_w(d, line, ft)) // 2, y), line, font=ft, fill=(80, 80, 80))
        y += 34


def find_img(folder, key):
    for ext in ("png", "jpg", "jpeg", "webp"):
        p = folder / "illust" / f"{key}.{ext}"
        if p.exists():
            return p
    return None


def footnote(c, text):
    """카드 하단 출처 한 줄(카드만 캡처돼 퍼져도 근거가 붙어 있게)."""
    if not text:
        return
    d = ImageDraw.Draw(c)
    ft = fit(d, text, BODY, 24, W - 120, 18)
    d.text(((W - text_w(d, clean(text), ft)) // 2, H - 44), clean(text), font=ft, fill=(130, 130, 130))


def card_single(folder, key, n, setup, punch, scene, label):
    c = Image.new("RGB", (W, H), PAPER)
    illust(c, (40, 60, W - 40, 880), find_img(folder, key), label, scene)
    d = ImageDraw.Draw(c)
    head = f"{n}. {setup}" if n else setup
    y = 935
    one = fit(d, head, HEAVY, 64, W - 140, 46)  # 레퍼런스는 상황 줄 한 줄이 원칙: 먼저 줄여서 맞춘다
    fits = "|" not in head and text_w(d, clean(head), one) <= W - 140
    lines = [head] if fits else wrap_balanced(d, head, f(HEAVY, 56), W - 140)[:2]
    for line in lines:
        y = center_text(d, y, line, one if len(lines) == 1 else fit(d, line, HEAVY, 56, W - 140), INK)
    y += 6
    pf, plines = fit_lines(d, punch, PUNCH, 124, W - 120)
    if len(plines) == 2:  # 두 줄이면 아래 대가성 문구 자리를 침범하지 않게 조금 더 줄인다
        pf, plines = fit_lines(d, punch, PUNCH, min(pf.size, 104), W - 120)
    for line in plines:
        y = center_text(d, y, line, pf, RED)
    return c


def card_text(n, setup, punch):
    """그림 없는 장(image_mode=minimal): 큰 번호를 그림 대신 쓰고 글자를 가운데 놓는다."""
    c = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(c)
    num = f"{n:02d}"
    fn = f(PUNCH, 420)
    b = d.textbbox((0, 0), num, font=fn)
    fs, fp = f(HEAVY, 74), f(PUNCH, 132)
    lines = wrap_balanced(d, setup, fs, W - 160)[:3]
    fp, plines = fit_lines(d, punch, PUNCH, 132, W - 120)
    lh_s, lh_p = int(74 * 1.3), int(fp.size * 1.25)
    block = len(lines) * lh_s + 18 + len(plines) * lh_p
    num_h = b[3] - b[1]
    top = (H - (num_h + 60 + block)) // 2  # 번호+글자 묶음을 세로 가운데에
    d.text(((W - (b[2] - b[0])) // 2 - b[0], top - b[1]), num, font=fn, fill=(244, 234, 218))
    y = top + num_h + 60
    for line in lines:
        y = center_text(d, y, line, fit(d, line, HEAVY, 74, W - 160), INK)
    y += 18
    for line in plines:
        y = center_text(d, y, line, fp, RED)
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
    if "|" in fin["punch"]:  # 두 줄 반전 문구
        pf, plines = fit_lines(d, fin["punch"], PUNCH, 104, W - 120)
        for line in plines:
            y = center_text(d, y, line, pf, RED)
    else:
        y = center_text(d, y, fin["punch"], fit(d, fin["punch"], PUNCH, 120, W - 140), RED)
    af = fit(d, fin["aside"], XBODY, 38, W - 160, 28)
    if text_w(d, clean(fin["aside"]), af) > W - 160:  # 길면 두 줄로
        af = f(XBODY, 28)
        for line in wrap_balanced(d, fin["aside"], af, W - 160)[:2]:
            y = center_text(d, y + 2, line, af, GRAY)
    else:
        y = center_text(d, y + 4, fin["aside"], af, GRAY)
    if fin.get("cta_style") == "plain":  # 알약 버튼은 AI 느낌이라는 검수 의견 → 평범한 한 줄
        if fin.get("cta"):
            center_text(d, max(y + 20, 1150), fin["cta"], fit(d, fin["cta"], XBODY, 40, W - 160, 28), INK)
        return c
    # CTA 알약: 한 줄에 34px 이상으로 들어가면 한 줄, 아니면 두 줄로 나눈다(화면 밖으로 넘치지 않게)
    cta = clean(fin["cta"])
    ft = fit(d, cta, XBODY, 42, W - 240, 34)
    if "|" in cta:
        lines = wrap_balanced(d, cta, f(XBODY, 34), W - 240)
    else:
        lines = [cta] if text_w(d, cta, ft) <= W - 240 else wrap_balanced(d, cta, f(XBODY, 34), W - 240)
    if len(lines) > 1:
        ft = f(XBODY, 34)
    tw = max(text_w(d, ln, ft) for ln in lines)
    lh = ft.size + 12
    ph = 40 + lh * len(lines)
    py = min(max(y + 16, 1140), H - ph - 120)  # 아래 대가성 문구(H-98부터) 자리를 비운다
    d.rounded_rectangle((W // 2 - tw // 2 - 60, py, W // 2 + tw // 2 + 60, py + ph), radius=min(43, ph // 2), fill=(24, 24, 24))
    for k, ln in enumerate(lines):
        d.text((W // 2 - text_w(d, ln, ft) // 2, py + 20 + k * lh), ln, font=ft, fill=(255, 255, 255))
    return c


def render(script_path):
    script_path = Path(script_path)
    s = json.loads(script_path.read_text(encoding="utf-8"))
    out = script_path.parent
    pages, prompts = [], []

    cv = s["cover"]
    pages.append(card_single(out, "00", None, cv["line1"], cv["punch"], cv["scene"], "그림 자리 - 표지"))
    footnote(pages[-1], cv.get("src"))
    prompts.append(("00 표지", cv["scene"], cv["image_prompt"]))

    items = s["items"]
    minimal = s.get("image_mode") == "minimal"  # 그림은 표지·마지막만, 나머지는 글자 장
    split = set(s.get("split", [])) if not minimal else set()  # 번호 목록. [5]면 5번과 다음 항목을 한 장에 묶는다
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
        if minimal and not find_img(out, key):
            pages.append(card_text(it["n"], it["setup"], it["punch"]))
        else:
            shown = None if s.get("no_numbers") else it["n"]  # 번호 리스티클이 AI 느낌이라는 검수 의견
            pages.append(card_single(out, key, shown, it["setup"], it["punch"], it["scene"], f"그림 자리 {key}"))
            footnote(pages[-1], it.get("src"))
        prompts.append((key, it["scene"], it["image_prompt"]))
        i += 1

    fin = s["final"]
    pages.append(card_final(out, "99", fin))
    footnote(pages[-1], fin.get("src"))
    prompts.append(("99 마지막", fin["scene"], fin["image_prompt"]))

    if s.get("affiliate"):
        disclose(pages[0])
        disclose(pages[-1])
    if s.get("character_note"):  # 가상 캐릭터 고지(자발적). 표지 위쪽 가운데에 작게
        d0 = ImageDraw.Draw(pages[0])
        ft = f(BODY, 24)
        note = clean(s["character_note"])
        d0.text(((W - text_w(d0, note, ft)) // 2, 18), note, font=ft, fill=(120, 120, 120))
    for k, p in enumerate(pages, 1):
        p.save(out / f"{k:02d}.png")

    md = [f"# {s['title']} — 그림 프롬프트", "",
          "이미지 생성 도구에 아래 프롬프트를 넣고 결과를 `illust/<번호>.png`로 저장한 뒤 다시 실행하세요.",
          "분할 카드는 `<번호>a`, `<번호>b`로 저장합니다.", ""]
    if minimal:
        prompts = [p for p in prompts if p[0].startswith(("00", "99"))]
    if s.get("characters_en"):
        # 캐릭터가 장마다 달라지지 않도록 먼저 기준 시트를 만들고, 각 장을 만들 때 그 이미지를 참고로 함께 넣는다
        sheet = ("Character reference sheet, hand-drawn colored pencil style with warm crayon hatching, soft brown outlines. "
                 f"Characters: {s['characters_en']}. For each character: front view, side view, and three expressions "
                 "(neutral, surprised with yellow lines, blue sweat drop). Same outfit in every view. Plain white background, "
                 "no text, no letters, no numbers, no logos.")
        prompts.insert(0, ("캐릭터 시트(먼저 1장)", "등장인물 기준 그림. 이후 모든 장에 참고 이미지로 함께 넣는다", sheet))
    for key, scene, prompt in prompts:
        md += [f"## {key}", f"- 장면: {scene}", "", "```", prompt, "```", ""]
    (out / "prompts.md").write_text("\n".join(md), encoding="utf-8")
    return len(pages)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    print(f"{render(sys.argv[1])}장 생성")
