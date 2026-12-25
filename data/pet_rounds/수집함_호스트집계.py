# 수집함 1·2순위 출처URL → 원문 확인에 필요한 호스트 집계 → 수집함_원문확인_호스트.md
import csv
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlparse
B = Path(__file__).parent
I = list(csv.DictReader(open(B / "수집함.csv", encoding="utf-8")))
blocked = {"aaha.org", "akc.org", "cats.org.uk", "vet.cornell.edu", "vetmedbiosci.colostate.edu", "vetmed.auburn.edu", "petmd.com", "hospital.vetmed.wsu.edu"}
H = defaultdict(dict)
for r in I:
    if r.get("우선순위") not in ("1", "2"): continue
    for u in r["출처URL"].split():
        h = urlparse(u).netloc.lower()
        if h: H[h][r["번호"]] = r["우선순위"]
rows = sorted(H.items(), key=lambda kv: (-sum(1 for p in kv[1].values() if p == "1"), -len(kv[1]), kv[0]))
L = ["# 수집함 원문 확인에 필요한 접속 허용 호스트 (1·2순위 기준, python 자동 집계)", "",
     "- 이 세션은 대부분의 수의 기관 사이트에 접속이 막혀 원문 확인을 못 함 → 운영자가 환경 설정에서 허용하면 확인 가능.",
     "- '막힘 확인'은 오늘 실제로 접속을 시도해 막힌 호스트. '미시험'은 시도하지 않음(시험 삼아 접속해 보지 않는 원칙).", "",
     "| 호스트 | 1순위 아이디어 수 | 2순위 아이디어 수 | 상태 | 아이디어 |", "|---|---|---|---|---|"]
for h, v in rows:
    p1 = sum(1 for p in v.values() if p == "1"); p2 = sum(1 for p in v.values() if p == "2")
    st = "막힘 확인" if h.replace("www.", "") in blocked else "미시험"
    L.append(f"| {h} | {p1} | {p2} | {st} | {', '.join(sorted(v))} |")
L += ["", f"- 호스트 {len(rows)}곳. 1순위가 걸린 호스트부터 허용하면 확인 효율이 높음."]
(B / "수집함_원문확인_호스트.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("hosts", len(rows))
