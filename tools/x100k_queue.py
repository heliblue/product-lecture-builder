"""게시 대기 묶음 104편 → 운영자 승인 큐(상위 30) + 90일 게시 일정표 초안

우선순위 점수 = 장부 점수 + 검증상태 가점(원문확인 2, 보도2곳일치 1, 2차출처 0)
               + 시기 가점(마감 있는 것 10, 날짜 맞춤 5, 겨울 2)
일정: 날짜가 정해진 소재는 그 날 근처에 먼저 놓고, 나머지는 점수 순서로 채우되
      같은 구역이 이틀 연속 나오지 않게 한다. 게시는 운영자가 직접 한다(이 표는 초안).
사용: python3 tools/x100k_queue.py
"""
import csv
import datetime as dt
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "content" / "x100k"
START = dt.date(2026, 12, 26)
DAYS = 90
# 날짜가 정해진 소재: (가장 이른 날, 가장 늦은 날, 사유)
FIXED = {
    "T-1907": ("2026-12-26", "2026-12-29", "올해분 마감 12/31"),
    "T-1940": ("2026-12-26", "2026-12-30", "올해 공제 마감 12/31"),
    "T-1930": ("2026-12-26", "2026-12-31", "2026년 사업 기준, 해 넘기면 재확인"),
    "T-1949": ("2026-12-27", "2026-12-31", "연말 회식"),
    "T-1906": ("2026-12-27", "2026-12-31", "연말 모임"),
    "T-1858": ("2026-12-26", "2026-12-28", "연말 선물"),
    "T-1874": ("2027-01-04", "2027-01-04", "동지 직후, 아침이 제일 어두운 무렵"),
    "T-1870": ("2027-01-01", "2027-01-01", "새해"),
    "T-1836": ("2027-01-02", "2027-01-03", "1월 3일 근일점"),
    "T-1972": ("2027-01-04", "2027-01-15", "연초 계획"),
    "T-1954": ("2027-01-05", "2027-01-20", "1월 노로바이러스"),
}
WINTER = set("T-1863 T-1864 T-1900 T-1901 T-1915 T-1950 T-1951 T-1948 T-1964 T-1896 T-1895 T-1873 T-1882 T-1871 T-1845 T-1859".split())
NEEDS_RECHECK = {"T-1930": "2027년 대상·백신 변경 추진"}


# 독립 비평·재확인에서 보류 권장(장부 보강 필요·얻는 것 약함·2차 출처에 효능처럼 읽힘)
HOLD = {"T-1967": "핵심 행동(물로 헹구기)이 장부 사실 칸에 없음", "T-1964": "독자가 얻는 것이 약함",
        "T-1948": "2차 출처, 환기가 졸음 해결로 읽힐 위험"}


def main():
    pool = {r["ID"]: r for r in json.loads((BASE / "pool.json").read_text(encoding="utf-8"))}
    scripts = {}
    for p in sorted((BASE / "scripts").glob("*.json")):
        for s in json.loads(p.read_text(encoding="utf-8")):
            scripts[s["id"]] = s
    rows = []
    for i, r in pool.items():
        if i in HOLD:
            continue
        v = {"원문확인": 2, "보도2곳일치": 1}.get(r["검증상태"], 0)
        t = 10 if i in ("T-1907", "T-1940", "T-1930") else 5 if i in FIXED else 2 if i in WINTER else 0
        rows.append({"ID": i, "제목": scripts[i]["title"], "구역": r["구역"], "장부점수": r["점수"] or 0,
                     "검증상태": r["검증상태"], "시기": FIXED.get(i, ("", "", "겨울" if i in WINTER else ""))[2],
                     "우선순위점수": int(r["점수"] or 0) + v + t})
    rows.sort(key=lambda x: (-x["우선순위점수"], x["ID"]))
    for k, x in enumerate(rows, 1):
        x["순위"] = k

    # 일정 배치
    days = [START + dt.timedelta(d) for d in range(DAYS)]
    plan = {}
    for i, (a, b, why) in sorted(FIXED.items(), key=lambda kv: kv[1][1]):
        a, b = dt.date.fromisoformat(a), dt.date.fromisoformat(b)
        for d in days:
            if a <= d <= b and d not in plan:
                plan[d] = i
                break
    rest = [x["ID"] for x in rows if x["ID"] not in plan.values()]
    for d in days:
        if d in plan:
            continue
        prev = plan.get(d - dt.timedelta(1))
        pz = pool[prev]["구역"] if prev else None
        pick = next((i for i in rest if pool[i]["구역"] != pz), rest[0] if rest else None)
        if pick:
            plan[d] = pick
            rest.remove(pick)
    reserve = rest

    q = rows[:30]
    with (BASE / "승인큐_상위30.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["순위", "ID", "제목", "구역", "장부점수", "검증상태", "시기", "우선순위점수", "승인(O/X/수정)", "메모"])
        w.writeheader()
        for x in q:
            w.writerow(x)
    by = {x["ID"]: x for x in rows}
    with (BASE / "게시일정_90일.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["날짜", "요일", "ID", "제목", "구역", "검증상태", "시기", "주의", "게시여부(운영자)"])
        for d in days:
            i = plan[d]
            w.writerow([d.isoformat(), "월화수목금토일"[d.weekday()], i, by[i]["제목"], pool[i]["구역"],
                        pool[i]["검증상태"], by[i]["시기"], NEEDS_RECHECK.get(i, ""), ""])
    print("보류:", " ".join(f"{k}({v})" for k, v in HOLD.items()))
    print(f"승인 큐 {len(q)}편, 일정 {len(days)}일 ({days[0]}~{days[-1]}), 예비 {len(reserve)}편: {' '.join(reserve)}")
    zs = [pool[plan[d]]["구역"] for d in days]
    print("연속 같은 구역:", sum(1 for a, b in zip(zs, zs[1:]) if a == b))


if __name__ == "__main__":
    main()
