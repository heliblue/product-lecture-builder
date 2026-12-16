"""주간 재판정 리포트: metrics.csv를 읽어 CLAUDE.md 5번 기준으로 판정 초안을 만든다.

사용법:
    python tools/weekly_review.py --hours P0=2,P2=3,P3=1.5 --done P0=4/5,P2=2/4,P3=3/3
    python tools/weekly_review.py --date 2026-12-29 --hours ... --done ... --save

입력:
    --hours  프로젝트별 이번 주 쓴 시간 (운영자 기록)
    --done   프로젝트별 실행/계획 개수 (예: 4/5)
판정:
    계획 실행률 ◎ 70% 이상 / △ 50~70% / ✕ 50% 미만
    선행지표    ◎ 클릭·저장 모두 지난주보다 늘음 / △ 하나만 늘음 / ✕ 둘 다 그대로거나 줄음 (지난주 기록 없으면 △)
    시간 여유   전체 합계 7시간 이하 ◎ / 7~8시간 △ / 8시간 초과 ✕ (전체 기준이라 모든 프로젝트에 같게)
    ✕ 0~1개 계속 / 2개 축소·보류 / 3개 중단
--save 를 주면 weekly_review.csv에 기록한다(초안이므로 운영자 확인 후 저장 권장).
"""
from __future__ import annotations

import argparse
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import METRICS_CSV, PROJECTS, WEEKLY_COLS, WEEKLY_CSV, append_csv  # noqa: E402
from metrics import rows_between, summarize, today, week_range  # noqa: E402

WEEK_LIMIT = 7.0


def parse_kv(s: str) -> dict[str, str]:
    out = {}
    for part in filter(None, (s or "").split(",")):
        k, v = part.split("=", 1)
        out[k.strip().upper()] = v.strip()
    return out


def grade_exec(done: str | None) -> tuple[str, str]:
    if not done:
        return "△", "계획 기록 없음"
    a, b = (float(x) for x in done.split("/"))
    r = a / b if b else 0
    g = "◎" if r >= 0.7 else "△" if r >= 0.5 else "✕"
    return g, f"{r * 100:.0f}% ({done})"


def grade_lead(cur: dict | None, prev: dict | None) -> tuple[str, str]:
    if not cur:
        return "✕", "이번 주 기록 없음"
    if not prev:
        return "△", f"클릭 {cur['클릭']:.0f}, 저장 {cur['저장']:.0f} (지난주 기록 없음)"
    up = [cur["클릭"] > prev["클릭"], cur["저장"] > prev["저장"]]
    g = "◎" if all(up) else "△" if any(up) else "✕"
    return g, f"클릭 {prev['클릭']:.0f}→{cur['클릭']:.0f}, 저장 {prev['저장']:.0f}→{cur['저장']:.0f}"


def grade_time(total: float) -> str:
    return "◎" if total <= WEEK_LIMIT else "△" if total <= WEEK_LIMIT + 1 else "✕"


def verdict(grades: list[str]) -> str:
    x = grades.count("✕")
    return "계속" if x <= 1 else "축소·보류" if x == 2 else "중단"


def build(d: date, hours: dict, done: dict, path: Path = METRICS_CSV) -> tuple[str, list[dict]]:
    a, b = week_range(d)
    cur = summarize(rows_between(a, b, path))
    prev = summarize(rows_between(a - timedelta(days=7), b - timedelta(days=7), path))
    total_h = sum(float(v) for v in hours.values()) if hours else 0.0
    tg = grade_time(total_h)
    projects = sorted(set(cur) | set(hours) | set(done) | ({"P0", "P1", "P2", "P3"} if not (cur or hours or done) else set()))
    lines = [f"# 주간 재판정 초안 {b + timedelta(days=1)} (대상 {a}~{b})", "",
             f"- 전체 시간: {total_h:g}시간 / 한도 {WEEK_LIMIT:g}시간 → {tg}", "",
             "| 프로젝트 | 실행률 | 선행지표 | 시간 여유 | ✕ 수 | 판정 | 근거 |", "|---|---|---|---|---|---|---|"]
    rows = []
    for p in projects:
        eg, en = grade_exec(done.get(p))
        lg, ln = grade_lead(cur.get(p), prev.get(p))
        gs = [eg, lg, tg]
        v = verdict(gs)
        lines.append(f"| {p} {PROJECTS.get(p, '')} | {eg} | {lg} | {tg} | {gs.count('✕')} | **{v}** | {en}; {ln} |")
        rows.append({"판정일": (b + timedelta(days=1)).isoformat(), "프로젝트": p, "판정": v,
                     "쓴 시간": hours.get(p, ""), "실행률": eg, "선행지표": lg, "시간 여유": tg,
                     "메모": f"{en}; {ln}"})
    lines += ["", "## 반대 근거·주의",
              "- 선행지표는 절대량 비교라 게시물 수가 다르면 왜곡된다. 게시물당 값도 함께 본다.",
              "- 한 주 표본은 작다. 2주 연속 ✕일 때만 중단을 확정하는 것도 방법이다.",
              "- 판정은 초안이다. 운영자가 확인한 뒤 --save 로 기록한다."]
    return "\n".join(lines) + "\n", rows


def main():
    ap = argparse.ArgumentParser(description="주간 재판정 리포트")
    ap.add_argument("--date", help="판정 주에 속한 날짜 (기본: 지난주 화~월)")
    ap.add_argument("--hours", default="", help="예: P0=2,P2=3")
    ap.add_argument("--done", default="", help="예: P0=4/5,P2=2/4")
    ap.add_argument("--save", action="store_true")
    a = ap.parse_args()
    d = date.fromisoformat(a.date) if a.date else today() - timedelta(days=7)
    md, rows = build(d, parse_kv(a.hours), parse_kv(a.done))
    print(md)
    if a.save:
        for r in rows:
            append_csv(WEEKLY_CSV, WEEKLY_COLS, r)
        print(f"weekly_review.csv에 {len(rows)}행 기록")


if __name__ == "__main__":
    main()
