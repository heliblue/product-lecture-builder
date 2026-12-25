# 수집함 각 행을 장부(ideas.csv) 주제·사실과 단어 겹침으로 비교 (csv 파서 사용: 따옴표 안 쉼표로 칸 밀림 방지)
import csv, re, sys
from pathlib import Path
B = Path(__file__).parent
L = list(csv.DictReader(open(B / "ideas.csv", encoding="utf-8-sig")))
I = list(csv.DictReader(open(B / "수집함.csv", encoding="utf-8")))
stop = set("고양이 강아지 반려견 반려동물 하기 않기 아님 없음 있음 따로 매번 바로 정상 뜻은 함께 하나 두기 안에 위로 넣기 피하기".split())
only = sys.argv[1:]
for i in I:
    if only and i["번호"] not in only: continue
    ws = [w for w in re.findall(r"[가-힣A-Za-z0-9.]{2,}", i["주제"]) if w not in stop]
    hits = sorted(((sum(w in r["주제"] + " " + r["사실"] for w in ws), r["ID"], r["주제"][:30]) for r in L), reverse=True)
    print(i["번호"], i["주제"][:25], "|", [h for h in hits[:3] if h[0] >= 2])
