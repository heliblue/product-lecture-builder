"""카드뉴스 생성기: 원고(.md) → 1080x1350 PNG 여러 장.

사용법:
    python tools/cardnews.py content/p2_patch/샘플_원고.md
    python tools/cardnews.py 원고.md --out 출력폴더 --theme light

원고 형식 (맨 위 --- 사이는 설정, 그 아래는 슬라이드를 '---' 줄로 구분):

    ---
    title: 집중력 패치 3종 비교
    handle: @내계정
    affiliate: true          # 제휴 링크 게시물이면 true → 마지막 장에 대가성 문구 자동 삽입
    theme: dark              # dark | light | warm
    source: 각 제품 판매 페이지(2026-12-16 확인)
    ---
    # 표지 큰 제목
    작은 부제

    ---
    ## 슬라이드 제목
    - 항목 하나
    - 항목 둘
    본문 문장도 됩니다.

    ---
    ## 마지막 장
    저장해두고 비교할 때 쓰세요

규칙: 원고를 먼저 검수하고(효능 단정·대가성 문구·출처) 문제가 있으면 멈춘다.
--force 로 무시할 수 있지만, 게시 전에는 반드시 고친다.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import DISCLOSURE, font, lint_text  # noqa: E402

W, H = 1080, 1350
MARGIN = 96

THEMES = {
    "dark": {"bg": (24, 26, 33), "fg": (245, 245, 247), "sub": (160, 165, 180),
             "accent": (255, 196, 61), "box": (38, 41, 52)},
    "light": {"bg": (250, 249, 246), "fg": (28, 28, 32), "sub": (110, 110, 120),
              "accent": (37, 99, 235), "box": (236, 234, 228)},
    "warm": {"bg": (255, 244, 230), "fg": (60, 38, 24), "sub": (140, 110, 90),
             "accent": (230, 92, 40), "box": (250, 228, 204)},
}


def parse(text: str) -> tuple[dict, list[str]]:
    meta: dict = {}
    lines = text.strip().splitlines()
    if lines and lines[0].strip() == "---":
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
        for ln in lines[1:end]:
            if ":" in ln:
                k, v = ln.split(":", 1)
                v = v.split("  #")[0].strip()
                meta[k.strip()] = v
        lines = lines[end + 1:]
    slides, cur = [], []
    for ln in lines:
        if ln.strip() == "---":
            if any(x.strip() for x in cur):
                slides.append("\n".join(cur).strip())
            cur = []
        else:
            cur.append(ln)
    if any(x.strip() for x in cur):
        slides.append("\n".join(cur).strip())
    for k in ("affiliate",):
        meta[k] = str(meta.get(k, "")).lower() in ("true", "yes", "1", "예")
    return meta, slides


def wrap(draw: ImageDraw.ImageDraw, text: str, fnt, max_w: int) -> list[str]:
    """띄어쓰기 단위로 줄바꿈(한글 어절이 중간에서 끊기지 않게).
    한 어절이 한 줄보다 길 때만 글자 단위로 자른다."""
    out = []
    for para in text.split("\n"):
        line = ""
        for word in para.split(" "):
            trial = f"{line} {word}" if line else word
            if draw.textlength(trial, font=fnt) <= max_w:
                line = trial
                continue
            if line:
                out.append(line)
            line = ""
            while draw.textlength(word, font=fnt) > max_w:  # 아주 긴 어절
                cut = len(word)
                while cut > 1 and draw.textlength(word[:cut], font=fnt) > max_w:
                    cut -= 1
                out.append(word[:cut])
                word = word[cut:]
            line = word
        out.append(line)
    return out


def draw_lines(draw, lines, fnt, x, y, fill, gap=1.45):
    size = fnt.size
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += int(size * gap)
    return y


def footer(draw, t, idx, total, handle):
    f = font(28, "Regular")
    draw.text((MARGIN, H - 80), handle or "", font=f, fill=t["sub"])
    label = f"{idx} / {total}"
    draw.text((W - MARGIN - draw.textlength(label, font=f), H - 80), label, font=f, fill=t["sub"])
    # 진행 막대
    bar_w = W - 2 * MARGIN
    draw.rounded_rectangle((MARGIN, H - 110, MARGIN + bar_w, H - 104), 3, fill=t["box"])
    draw.rounded_rectangle((MARGIN, H - 110, MARGIN + int(bar_w * idx / total), H - 104), 3, fill=t["accent"])


def render_cover(slide, t, meta, idx, total):
    img = Image.new("RGB", (W, H), t["bg"])
    d = ImageDraw.Draw(img)
    lines = slide.splitlines()
    title = lines[0].lstrip("# ").strip()
    sub = "\n".join(x for x in lines[1:] if x.strip()).strip()
    ft = font(104, "ExtraBold")
    tl = wrap(d, title, ft, W - 2 * MARGIN)
    y0 = 420 if len(tl) <= 2 else 340
    d.rectangle((MARGIN, y0 - 60, MARGIN + 120, y0 - 48), fill=t["accent"])
    y = draw_lines(d, tl, ft, MARGIN, y0, t["fg"], 1.22)
    if sub:
        fs = font(48, "Regular")
        draw_lines(d, wrap(d, sub, fs, W - 2 * MARGIN), fs, MARGIN, y + 40, t["sub"])
    if meta.get("tag"):
        ftag = font(32, "Bold")
        tag = meta["tag"]
        tw = d.textlength(tag, font=ftag)
        d.rounded_rectangle((MARGIN, 160, MARGIN + tw + 48, 222), 31, fill=t["accent"])
        d.text((MARGIN + 24, 172), tag, font=ftag, fill=t["bg"])
    footer(d, t, idx, total, meta.get("handle", ""))
    return img


def render_body(slide, t, meta, idx, total, is_last):
    img = Image.new("RGB", (W, H), t["bg"])
    d = ImageDraw.Draw(img)
    lines = slide.splitlines()
    heading = ""
    if lines and lines[0].startswith("#"):
        heading = lines[0].lstrip("# ").strip()
        lines = lines[1:]
    fh = font(72, "Bold")
    fb = font(50, "Regular")
    fbb = font(50, "Bold")
    inner = W - 2 * MARGIN

    # 1) 배치 계산
    ops = []  # (종류, 줄들, 높이)
    if heading:
        hl = wrap(d, heading, fh, inner)
        ops.append(("h", hl, int(len(hl) * 72 * 1.3) + 90))
    for raw in lines:
        s = raw.strip()
        if not s:
            ops.append(("gap", [], 28))
        elif s.startswith(("- ", "* ", "· ")):
            wl = wrap(d, s[2:].strip(), fb, inner - 44)
            ops.append(("li", wl, int(len(wl) * 50 * 1.45) + 22))
        elif s.startswith("> "):
            wl = wrap(d, s[2:].strip(), fbb, inner - 72)
            ops.append(("box", wl, int(len(wl) * 50 * 1.45) + 56 + 28))
        else:
            wl = wrap(d, s, fb, inner)
            ops.append(("p", wl, int(len(wl) * 50 * 1.45) + 14))

    small = font(26, "Regular")
    notes = []
    if meta.get("source"):
        notes.append(f"출처: {meta['source']}")
    if is_last and meta.get("affiliate"):
        notes.append(DISCLOSURE)
    note_lines = [wrap(d, n, small, inner) for n in notes]
    notes_h = sum(int(len(nl) * 26 * 1.45) + 8 for nl in note_lines)
    bottom = H - 140 - notes_h

    total_h = sum(o[2] for o in ops)
    top, avail = 150, bottom - 150 - 30
    y = top + max(0, (avail - total_h) // 2 - 40)
    if total_h > avail:
        print(f"  경고: {idx}번 장 글이 너무 깁니다({total_h}px > {avail}px). 줄이세요.", file=sys.stderr)

    # 2) 그리기
    for kind, wl, hgt in ops:
        if kind == "h":
            yy = draw_lines(d, wl, fh, MARGIN, y, t["fg"], 1.3)
            d.rectangle((MARGIN, yy + 18, MARGIN + 88, yy + 28), fill=t["accent"])
        elif kind == "li":
            d.ellipse((MARGIN, y + 24, MARGIN + 16, y + 40), fill=t["accent"])
            draw_lines(d, wl, fb, MARGIN + 44, y, t["fg"])
        elif kind == "box":
            d.rounded_rectangle((MARGIN, y + 8, W - MARGIN, y + hgt - 20), 28, fill=t["box"])
            draw_lines(d, wl, fbb, MARGIN + 36, y + 34, t["fg"])
        elif kind == "p":
            draw_lines(d, wl, fb, MARGIN, y, t["fg"])
        y += hgt

    yy = bottom
    for nl in note_lines:
        draw_lines(d, nl, small, MARGIN, yy, t["sub"])
        yy += int(len(nl) * 26 * 1.45) + 8
    footer(d, t, idx, total, meta.get("handle", ""))
    return img


def build(src: Path, out: Path | None = None, theme: str | None = None, force: bool = False) -> list[Path]:
    text = src.read_text(encoding="utf-8")
    meta, slides = parse(text)
    if not slides:
        raise SystemExit("슬라이드가 없습니다")
    problems = lint_text("\n".join(slides), affiliate=meta["affiliate"],
                         has_source=bool(meta.get("source")))
    if meta["affiliate"]:
        problems = [p for p in problems if "대가성" not in p]  # 마지막 장에 자동 삽입
    if problems:
        print("검수 결과:", file=sys.stderr)
        for p in problems:
            print("  -", p, file=sys.stderr)
        if not force:
            raise SystemExit("검수 실패: 원고를 고치거나 --force 로 미리보기만 하세요")
    t = THEMES[theme or meta.get("theme", "dark")]
    out = out or src.parent / src.stem
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.png"):
        old.unlink()
    paths = []
    total = len(slides)
    for i, s in enumerate(slides, 1):
        if i == 1:
            img = render_cover(s, t, meta, i, total)
        else:
            img = render_body(s, t, meta, i, total, i == total)
        p = out / f"{i:02d}.png"
        img.save(p, optimize=True)
        paths.append(p)
    print(f"{len(paths)}장 생성 → {out}")
    return paths


def main():
    ap = argparse.ArgumentParser(description="카드뉴스 생성기 (1080x1350)")
    ap.add_argument("src", type=Path, help="원고 .md 파일")
    ap.add_argument("--out", type=Path, help="출력 폴더 (기본: 원고 이름 폴더)")
    ap.add_argument("--theme", choices=list(THEMES), help="테마 (기본: 원고 설정 또는 dark)")
    ap.add_argument("--force", action="store_true", help="검수 실패해도 생성 (미리보기용)")
    a = ap.parse_args()
    build(a.src, a.out, a.theme, a.force)


if __name__ == "__main__":
    main()
