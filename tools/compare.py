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


def clip_lines(d, text, f, width, n):
    """줄바꿈 후 n줄까지만 쓰고, 잘린 게 있으면 마지막 줄 끝에 '…'을 붙인다(말없이 자르지 않음)."""
    lines = wrap(d, text, f, width)
    if len(lines) <= n:
        return lines
    out = lines[:n]
    last = out[-1].rstrip(" (") + "…"
    while d.textbbox((0, 0), last, font=f)[2] > width and len(last) > 2:
        last = last[:-2].rstrip(" (") + "…"
    out[-1] = last
    return out

W, H = 1080, 1350
M = 64


def load(path: Path) -> list[dict]:
    rows = []
    for r in read_csv(path):
        name = (r.get("제품명") or "").strip()
        if not name:
            continue
        price, qty = to_num(r.get("가격")), to_num(r.get("수량"))
        # 배송비 열(선택): 숫자면 단가에 포함, 비어 있으면 '미확인'. 열이 없으면 예전처럼 상품가만 계산
        has_ship = "배송비" in r
        ship_raw = (r.get("배송비") or "").strip() if has_ship else ""
        ship = to_num(ship_raw) if ship_raw else None
        unit = (r.get("단위") or "개").strip() or "개"
        verified = bool((r.get("판매처") or "").strip() and (r.get("확인일") or "").strip())
        rows.append({
            "제품명": name,
            "주요성분": (r.get("주요성분") or "").strip(),
            "가격": price,
            "수량": qty,
            "단위": unit,
            "단가": (price + (ship or 0)) / qty if qty else None,
            "배송비": ship,
            "배송비열": has_ship,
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
    ship_mode = any(r.get("배송비열") for r in rows)
    if ship_mode:
        out = [f"## {title}", "", "| 순위 | 제품 | 주요 성분 | 가격 | 배송비 | 수량 | 배송비 포함 단가 | 가격 확인 |",
               "|---|---|---|---|---|---|---|---|"]
    else:
        out = [f"## {title}", "", "| 순위 | 제품 | 주요 성분 | 가격 | 수량 | 단가 | 가격 확인 |",
               "|---|---|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        chk = f"{r['판매처']} {r['확인일']}" if r["확인됨"] else "미확인"
        if ship_mode:
            sh = won(r["배송비"]) if r["배송비"] else ("무료" if r["배송비"] == 0 else "미확인(제외)")
            out.append(f"| {i} | {r['제품명']} | {r['주요성분'] or '-'} | {won(r['가격'])} | {sh} | "
                       f"{r['수량']:g}{r['단위']} | {won(r['단가'])}/{r['단위']} | {chk} |")
        else:
            out.append(f"| {i} | {r['제품명']} | {r['주요성분'] or '-'} | {won(r['가격'])} | "
                       f"{r['수량']:g}{r['단위']} | {won(r['단가'])}/{r['단위']} | {chk} |")
    if len(rows) >= 2 and rows[0]["단가"] and rows[-1]["단가"]:
        lo, hi = rows[0], rows[-1]
        out += ["", f"- 단가 최저 {lo['제품명']} {won(lo['단가'])}/{lo['단위']}, "
                    f"최고 {hi['제품명']} {won(hi['단가'])}/{hi['단위']} "
                    f"(차이 {hi['단가'] / lo['단가']:.1f}배)"]
    if ship_mode:
        out += ["- 단가는 (가격 + 배송비) ÷ 수량입니다. 배송비가 '미확인'인 제품은 배송비를 빼고 계산했으므로 실제보다 낮게 보일 수 있습니다."]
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

    shown = rows[:8]
    reserve = 210 + (90 if affiliate else 0) + (40 if any(r.get("배송비열") for r in rows) else 0)
    row_h = min(170, (H - y - reserve) // max(1, len(shown)))  # 아래 출처·대가성 문구 자리를 비워 둔다
    compact = row_h < 120  # 행이 많으면 한 줄 모드
    for i, r in enumerate(shown, 1):
        if i % 2 == 1:
            d.rounded_rectangle((M, y, W - M, y + row_h - 8), 14, fill=t["box"])
        x = M
        d.text((x + 28, y + (14 if compact else 22)), str(i), font=font(38 if compact else 44, "ExtraBold"),
               fill=t["accent"] if i == 1 else t["fg"])
        x += cols[0][1]
        if compact:
            nf = font(28, "Bold")
            name = r["제품명"]
            while d.textbbox((0, 0), name, font=nf)[2] > cols[1][1] - 24 and len(name) > 4:
                name = name[:-2] + "…"
            d.text((x + 12, y + 12), name, font=nf, fill=t["fg"])
            if r["주요성분"]:
                d.text((x + 12, y + 50), r["주요성분"], font=font(22), fill=t["sub"])
        else:
            nl = clip_lines(d, r["제품명"], font(34, "Bold"), cols[1][1] - 24, 2)
            yy = y + 18
            for ln in nl:
                d.text((x + 12, yy), ln, font=font(34, "Bold"), fill=t["fg"])
                yy += 42
            if r["주요성분"]:
                d.text((x + 12, yy + 2), clip_lines(d, r["주요성분"], font(26), cols[1][1] - 24, 1)[0],
                       font=font(26), fill=t["sub"])
        x += cols[1][1]
        d.text((x + 12, y + (12 if compact else 22)), won(r["가격"]), font=font(28 if compact else 32, "Bold"), fill=t["fg"])
        sub = f"{r['수량']:g}{r['단위']}"
        if r.get("배송비열"):
            sub += f" +배송 {won(r['배송비'])}" if r["배송비"] else (" 무료배송" if r["배송비"] == 0 else " 배송비?")
        d.text((x + 12, y + (50 if compact else 64)), sub, font=font(22 if compact else 24), fill=t["sub"])
        x += cols[2][1]
        d.text((x + 12, y + (12 if compact else 22)), won(r["단가"]), font=font(32 if compact else 36, "ExtraBold"), fill=t["fg"])
        if not compact:
            d.text((x + 12, y + 68), f"/{r['단위']}", font=font(26), fill=t["sub"])
        if not r["확인됨"]:
            d.text((x + 12, y + (52 if compact else 98)), "미확인", font=font(22, "Bold"), fill=(220, 60, 60))
        y += row_h
    if len(rows) > len(shown):
        d.text((M, y + 4), f"외 {len(rows) - len(shown)}개는 표(.md)에 있음", font=font(22), fill=t["sub"])

    notes = []
    srcs = sorted({f"{r['판매처']}({r['확인일']})" for r in rows if r["확인됨"]})
    if srcs:
        notes.append("가격 출처: " + ", ".join(srcs) + " · 가격은 바뀔 수 있음")
    if any(r.get("배송비열") and r["배송비"] is None for r in rows):
        notes.append("배송비? = 배송비를 빼고 계산한 값(실제 단가는 더 높을 수 있음)")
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
    ap.add_argument("--ship-known", action="store_true", help="배송비를 확인한 제품만 비교(미확인 행 제외)")
    ap.add_argument("--note", action="append", default=[], help="마크다운 끝에 붙일 주의 문구(여러 번 가능). 다시 만들어도 사라지지 않게 여기로 넣는다")
    ap.add_argument("--out", type=Path, help="출력 파일 이름 앞부분 (기본: CSV와 같은 위치·이름)")
    a = ap.parse_args()

    rows = load(a.csv)
    if a.ship_known:
        dropped = [r["제품명"] for r in rows if r.get("배송비열") and r["배송비"] is None]
        rows = [r for r in rows if not (r.get("배송비열") and r["배송비"] is None)]
        if dropped:
            print(f"배송비 미확인 {len(dropped)}개 제외: {', '.join(dropped)}", file=sys.stderr)
    if not rows:
        raise SystemExit("제품 행이 없습니다")
    title = a.title or a.csv.stem.replace("_", " ")
    for p in lint_text(title + "\n" + "\n".join(r["비고"] + " " + r["주요성분"] for r in rows),
                       has_source=True):
        print("  검수:", p, file=sys.stderr)
    base = a.out or a.csv.with_suffix("")
    md = to_markdown(rows, title)
    for n in a.note:
        for p in lint_text(n, has_source=True):
            print("  검수(주의 문구):", p, file=sys.stderr)
        md = md.rstrip("\n") + f"\n- {n}\n"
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
