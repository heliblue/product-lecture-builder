"""실적 기록기: 클릭·구매·저장 수를 metrics.csv에 누적하고 요약을 보여준다.

사용법:
    # 기록 (날짜 생략 시 오늘, 한국 시간)
    python tools/metrics.py add P2 --channel 인스타 --post "패치 비교 1편" --views 1200 --clicks 30 --saves 12 --shares 3 --buys 0
    # 이번 주(화요일 시작) 요약
    python tools/metrics.py week
    # 특정 날짜가 든 주 요약
    python tools/metrics.py week --date 2026-12-29
    # 전체 누적
    python tools/metrics.py total

숫자는 직접 확인한 값만 넣는다(인스타 인사이트, 제휴 대시보드 등). 모르면 비워둔다.
"""
from __future__ import annotations

import argparse
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import METRICS_COLS, METRICS_CSV, PROJECTS, append_csv, read_csv, to_num  # noqa: E402

KST = timezone(timedelta(hours=9))
FIELDS = [("노출", "views"), ("클릭", "clicks"), ("저장", "saves"), ("공유", "shares"), ("구매", "buys")]


def today() -> date:
    return datetime.now(KST).date()


def week_range(d: date) -> tuple[date, date]:
    """재판정 주기(매주 화요일)에 맞춘 화~월 한 주."""
    start = d - timedelta(days=(d.weekday() - 1) % 7)
    return start, start + timedelta(days=6)


def rows_between(a: date, b: date, path: Path = METRICS_CSV) -> list[dict]:
    out = []
    for r in read_csv(path):
        try:
            d = date.fromisoformat(r["날짜"].strip())
        except (ValueError, KeyError):
            continue
        if a <= d <= b:
            out.append(r)
    return out


def summarize(rows: list[dict]) -> dict[str, dict[str, float]]:
    agg: dict[str, dict[str, float]] = {}
    for r in rows:
        p = r.get("프로젝트", "").strip() or "?"
        s = agg.setdefault(p, {k: 0.0 for k, _ in FIELDS} | {"게시물": 0})
        for k, _ in FIELDS:
            s[k] += to_num(r.get(k))
        s["게시물"] += 1
    return agg


def rate(a: float, b: float) -> str:
    return f"{a / b * 100:.1f}%" if b else "-"


def table(agg: dict, prev: dict | None = None) -> str:
    lines = ["| 프로젝트 | 게시물 | 노출 | 클릭 | 클릭률 | 저장 | 공유 | 구매 | 클릭 변화 | 저장 변화 |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for p in sorted(agg):
        s = agg[p]
        pv = (prev or {}).get(p)

        def delta(k):
            if pv is None:
                return "-"
            dv = s[k] - pv[k]
            return f"{dv:+.0f}"
        lines.append(f"| {p} {PROJECTS.get(p, '')} | {s['게시물']:.0f} | {s['노출']:.0f} | {s['클릭']:.0f} | "
                     f"{rate(s['클릭'], s['노출'])} | {s['저장']:.0f} | {s['공유']:.0f} | {s['구매']:.0f} | "
                     f"{delta('클릭')} | {delta('저장')} |")
    return "\n".join(lines)


def cmd_add(a):
    row = {"날짜": a.date or today().isoformat(), "프로젝트": a.project.upper(), "채널": a.channel,
           "게시물": a.post, "메모": a.memo}
    for k, attr in FIELDS:
        v = getattr(a, attr)
        row[k] = "" if v is None else str(v)
    append_csv(METRICS_CSV, METRICS_COLS, row)
    print("기록:", ", ".join(f"{k}={row[k]}" for k in ["날짜", "프로젝트", "게시물"] + [k for k, _ in FIELDS] if row.get(k)))


def week_report(d: date, path: Path = METRICS_CSV) -> str:
    a, b = week_range(d)
    pa, pb = a - timedelta(days=7), b - timedelta(days=7)
    cur, prev = summarize(rows_between(a, b, path)), summarize(rows_between(pa, pb, path))
    head = f"## 주간 실적 {a}~{b} (지난주 {pa}~{pb} 대비)\n"
    if not cur:
        return head + "\n이번 주 기록 없음\n"
    return head + "\n" + table(cur, prev) + "\n"


def cmd_week(a):
    print(week_report(date.fromisoformat(a.date) if a.date else today()))


def cmd_total(a):
    rows = read_csv(METRICS_CSV)
    if not rows:
        print("기록 없음")
        return
    print("## 전체 누적\n")
    print(table(summarize(rows)))


def main():
    ap = argparse.ArgumentParser(description="실적 기록기")
    sub = ap.add_subparsers(dest="cmd", required=True)
    ad = sub.add_parser("add", help="한 줄 기록")
    ad.add_argument("project", help="P0~P3")
    ad.add_argument("--date")
    ad.add_argument("--channel", default="인스타")
    ad.add_argument("--post", default="")
    ad.add_argument("--memo", default="")
    for _, attr in FIELDS:
        ad.add_argument(f"--{attr}", type=int)
    ad.set_defaults(fn=cmd_add)
    wk = sub.add_parser("week", help="주간 요약")
    wk.add_argument("--date")
    wk.set_defaults(fn=cmd_week)
    tt = sub.add_parser("total", help="전체 누적")
    tt.set_defaults(fn=cmd_total)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
