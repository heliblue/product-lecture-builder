# 조합 세션 누적 풀 계산 (COMBINE_PROMPT.md <pool>). 파일을 고치지 않고 읽어서 계산만 한다.
# 사용: python3 data/biz_rounds/combine/pool.py [--json]
import csv, json, os, re, sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
C = os.path.dirname(os.path.abspath(__file__))
def rows(p): return list(csv.DictReader(open(p, encoding="utf-8-sig"))) if os.path.exists(p) else []
# 운영자 개인 아이디어(발수코팅·집중력 패치·넛지)에서 나온 교배는 풀에서 뺀다(v2 <operator>).
OPER = re.compile(r"운영자 ?:?(발수|집중력|P1)|^운영자 넛지$|^e1, 운영자 넛지$")
GR = {"S": 5, "A": 4, "B": 3, "C": 2, "D": 1, "보류": 0}
def pool():
    ev = {}
    for e in rows(f"{D}/events.csv"):
        if e["이벤트"] != "생성": ev[e["ID"]] = e
    P = {}
    for r in rows(f"{D}/ideas.csv"):
        e = ev.get(r["ID"])
        if not e or e["이벤트"] in ("중복", "제외") or e.get("사유코드") in ("D-DUP", "D-EXC"): continue
        if r.get("출처") == "운영자" or OPER.search(r["갈고리"].strip()): continue
        P[r["ID"]] = dict(ID=r["ID"], 등급=e.get("등급") or "D", 합계=int(e["합계"] or 0), 세대=0, 종류="본루프", 자리="일반")
    dec = {}
    for d in rows(f"{C}/decisions.csv"): dec[d["자식ID"]] = d
    for c in rows(f"{C}/combos.csv"):
        d = dec.get(c["자식ID"]); g = int(c["세대"] or 0)
        if not d or d["판정"] == "폐기" or g >= 5: continue
        if c.get("본장부ID"):                       # 채택작은 본 장부 ID 기준 1개로 센다
            if c["본장부ID"] in P: P[c["본장부ID"]]["세대"] = g
            continue
        grade = {"채택": "A", "유지": "B", "보존": "C"}[d["판정"]]
        P[c["자식ID"]] = dict(ID=c["자식ID"], 등급=grade, 합계=int(c["합계"] or 0), 세대=g, 종류="자식",
                              자리="부활전" if d["판정"] == "보존" else "일반", 세션=int(c["세션"]))
    return list(P.values())
if __name__ == "__main__":
    p = pool()
    if "--json" in sys.argv: print(json.dumps(p, ensure_ascii=False)); sys.exit()
    top = [x for x in p if x["등급"] in "SAB" and x["자리"] == "일반"]
    print(f"풀 {len(p)}개 / 상위(S·A·B) {len(top)}개 / 보존(부활전) {sum(x['자리']=='부활전' for x in p)}개")
    for x in sorted(top, key=lambda x: (-GR[x["등급"]], -x["합계"])): print(" ", x["ID"], x["등급"], x["합계"], x["종류"])
