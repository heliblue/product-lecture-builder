"""비교표 생성기: 제품 CSV → 장당(개당) 단가 계산 + 표 이미지(1080x1350) + 마크다운 표.

사용법:
    python tools/compare.py content/p2_patch/비교_예시.csv
    python tools/compare.py 제품.csv --title "집중력 패치 장당 가격 비교" --affiliate

CSV 열 (첫 줄은 열 이름):
    제품명, 주요성분, 가격, 수량, 단위, 판매처, 확인일, 비고
    - 가격: 원 단위 숫자 (쉼표 가능)
    - 수량: 한 상품에 든 개수 (패치 30매면 30)
    - 단위: 매, 개, ml 등 (기본 '개')
    - 판매처·확인일: 가격을 본 곳과 날짜. 비어 있으면 그 행은 '미확인'으로 표시되고
      이미지에 '예시·미확인 데이터' 표시가 붙는다. (CLAUDE.md 8번: 출처 없는 수치 금지)

효능은 적지 않는다. 성분·가격·수량만 비교한다.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import DISCLOSURE, font, lint_text, read_csv, to_num  # noqa: E402
from cardnews import THEMES, wrap  # noqa: E402

W, H = 1080, 1350
M = 64


def load(path: Path) -> list[dict]:
    rows = []
    for r in read_csv(path):
        name = (r.get("제품명") or "").strip()
        if not name:
            continue
        price, qty = to_num(r.get("가격")), to_num(r.get("수량"))
        unit = (r.get("단위") or "개").strip() or "개"
        verified = bool((r.get("판매처") or "").strip() and (r.get("확인일") or "").strip())
        rows.append({
            "제품명": name,
            "주요성분": (r.get("주요성분") or "").strip(),
            "가격": price,
            "수량": qty,
            "단위": unit,
            "단가": price / qty if qty else None,
            "판매처": (r.get("판매처") or "").strip(),
            "확인일": (r.get("확인일") or "").strip(),
            "비고": (r.get("비고") or "").strip(),
            "확인됨": verified,
        })
    rows.sort(key=lambda x: (x["단가"] is None, x["단가"] or 0))
    return rows


def won(v: float | None) -> str:
    if v is None:
        return "-"
    return f"{v:,.0f}원" if v >= 100 else f"{v:,.1f}원"


def to_markdown(rows, title) -> str:
    out = [f"## {title}", "", "| 순위 | 제품 | 주요 성분 | 가격 | 수량 | 단가 | 가격 확인 |",
           "|---|---|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        chk = f"{r['판매처']} {r['확인일']}" if r["확인됨"] else "미확인"
        out.append(f"| {i} | {r['제품명']} | {r['주요성분'] or '-'} | {won(r['가격'])} | "
                   f"{r['수량']:g}{r['단위']} | {won(r['단가'])}/{r['단위']} | {chk} |")
    if len(rows) >= 2 and rows[0]["단가"] and rows[-1]["단가"]:
        lo, hi = rows[0], rows[-1]
        out += ["", f"- 단가 최저 {lo['제품명']} {won(lo['단가'])}/{lo['단위']}, "
                    f"최고 {hi['제품명']} {won(hi['단가'])}/{hi['단위']} "
                    f"(차이 {hi['단가'] / lo['단가']:.1f}배)"]
    out += ["- 효능은 비교하지 않았습니다. 성분·가격·수량만 비교합니다."]
    return "\n".join(out) + "\n"


def render(rows, title, theme="light", handle="", affiliate=False) -> Image.Image:
    t = THEMES[theme]
    img = Image.new("RGB", (W, H), t["bg"])
    d = ImageDraw.Draw(img)
    ft = font(60, "ExtraBold")
    y = 90
    for ln in wrap(d, title, ft, W - 2 * M):
        d.text((M, y), ln, font=ft, fill=t["fg"])
        y += 76
    d.text((M, y + 10), "개당 가격이 낮은 순 · 효능 비교 아님", font=font(30), fill=t["sub"])
    y += 80

    cols = [("순위", 80), ("제품 / 성분", 430), ("가격·수량", 250), ("단가", 192)]
    x = M
    d.rounded_rectangle((M, y, W - M, y + 64), 16, fill=t["accent"])
    for name, w in cols:
        d.text((x + 18, y + 14), name, font=font(30, "Bold"), fill=t["bg"])
        x += w
    y += 80

    row_h = min(170, max(120, (H - y - 230) // max(1, len(rows))))
    for i, r in enumerate(rows[:8], 1):
        if i % 2 == 1:
            d.rounded_rectangle((M, y, W - M, y + row_h - 10), 16, fill=t["box"])
        x = M
        d.text((x + 28, y + 22), str(i), font=font(44, "ExtraBold"),
               fill=t["accent"] if i == 1 else t["fg"])
        x += cols[0][1]
        nl = wrap(d, r["제품명"], font(34, "Bold"), cols[1][1] - 24)[:2]
        yy = y + 18
        for ln in nl:
            d.text((x + 12, yy), ln, font=font(34, "Bold"), fill=t["fg"])
            yy += 42
        if r["주요성분"]:
            d.text((x + 12, yy + 2), wrap(d, r["주요성분"], font(26), cols[1][1] - 24)[0],
                   font=font(26), fill=t["sub"])
        x += cols[1][1]
        d.text((x + 12, y + 22), won(r["가격"]), font=font(32, "Bold"), fill=t["fg"])
        d.text((x + 12, y + 64), f"{r['수량']:g}{r['단위']}", font=font(28), fill=t["sub"])
        x += cols[2][1]
        d.text((x + 12, y + 22), won(r["단가"]), font=font(36, "ExtraBold"), fill=t["fg"])
        d.text((x + 12, y + 68), f"/{r['단위']}", font=font(26), fill=t["sub"])
        if not r["확인됨"]:
            d.text((x + 12, y + 98), "미확인", font=font(22, "Bold"), fill=(220, 60, 60))
        y += row_h

    notes = []
    srcs = sorted({f"{r['판매처']}({r['확인일']})" for r in rows if r["확인됨"]})
    if srcs:
        notes.append("가격 출처: " + ", ".join(srcs) + " · 가격은 바뀔 수 있음")
    if affiliate:
        notes.append(DISCLOSURE)
    small = font(24)
    by = H - 120
    for n in reversed(notes):
        wl = wrap(d, n, small, W - 2 * M)
        by -= len(wl) * 34 + 6
        for k, ln in enumerate(wl):
            d.text((M, by + k * 34), ln, font=small, fill=t["sub"])
    d.text((M, H - 70), handle, font=font(26), fill=t["sub"])

    if any(not r["확인됨"] for r in rows):
        stamp = "예시·미확인 데이터 — 게시 금지"
        fs = font(40, "ExtraBold")
        tw = d.textlength(stamp, font=fs)
        d.rounded_rectangle((W - M - tw - 40, H - 92, W - M, H - 36), 14, fill=(220, 60, 60))
        d.text((W - M - tw - 20, H - 86), stamp, font=fs, fill=(255, 255, 255))
    return img


def main():
    ap = argparse.ArgumentParser(description="비교표 생성기")
    ap.add_argument("csv", type=Path)
    ap.add_argument("--title", default=None, help="표 제목 (기본: CSV 파일 이름)")
    ap.add_argument("--theme", default="light", choices=list(THEMES))
    ap.add_argument("--handle", default="")
    ap.add_argument("--affiliate", action="store_true", help="제휴 링크 게시물 → 대가성 문구 삽입")
    ap.add_argument("--out", type=Path, help="출력 파일 이름 앞부분 (기본: CSV와 같은 위치·이름)")
    a = ap.parse_args()

    rows = load(a.csv)
    if not rows:
        raise SystemExit("제품 행이 없습니다")
    title = a.title or a.csv.stem.replace("_", " ")
    for p in lint_text(title + "\n" + "\n".join(r["비고"] + " " + r["주요성분"] for r in rows),
                       has_source=True):
        print("  검수:", p, file=sys.stderr)
    base = a.out or a.csv.with_suffix("")
    md = to_markdown(rows, title)
    base.with_suffix(".md").write_text(md, encoding="utf-8")
    render(rows, title, a.theme, a.handle, a.affiliate).save(base.with_suffix(".png"), optimize=True)
    print(md)
    unverified = sum(not r["확인됨"] for r in rows)
    if unverified:
        print(f"주의: {unverified}개 제품의 가격 출처(판매처·확인일)가 비어 있습니다. 게시 전에 채우세요.",
              file=sys.stderr)
    print(f"저장: {base.with_suffix('.png')}, {base.with_suffix('.md')}")


if __name__ == "__main__":
    main()
