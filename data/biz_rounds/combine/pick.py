# 조합 세션 추첨 (COMBINE_PROMPT.md <step2_pick>). 머리로 고르지 않는다.
# 사용: python3 data/biz_rounds/combine/pick.py <세션번호> <본루프 라운드번호>
#  - 같은 세션이 pairs.csv 에 이미 있으면 다시 뽑지 않고 그 추첨을 출력만 한다(<resume>).
#  - slots.csv 에 상위(S·A·B) 재료의 7칸·태그가 먼저 있어야 한다(<step1>).
import csv, json, os, random, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pool import pool, rows, C, GR
OPS = ["+", "−", "×", "÷", "⇄", "↔"]
PC = ["세션","seed","쌍번호","구분","부모1","등급1","부모2","등급2","뼈대","연산","같은태그수"]
TAGS = ["태그_구역","태그_고객","태그_결과","태그_결제"]
SLOT7 = ["누구","아픔","넣는것","AI가하는일","나오는것","돈받는법","데려오는길"]
def main(sess, rnd):
    old = [p for p in rows(f"{C}/pairs.csv") if int(p["세션"]) == sess]
    if old: print(json.dumps(old, ensure_ascii=False)); return
    rng = random.Random(sess * 1000 + rnd)
    P = {x["ID"]: x for x in pool()}
    S = {s["ID"]: s for s in rows(f"{C}/slots.csv")}
    blanks = lambda i: sum(1 for k in SLOT7 if S.get(i, {}).get(k, "빈칸") in ("", "빈칸"))
    past = {frozenset((p["부모1"], p["부모2"])) for p in rows(f"{C}/pairs.csv")}
    use = collections.Counter(); out = []
    def same(a, b):
        if a not in S or b not in S: return None
        return sum(S[a][t] == S[b][t] for t in TAGS)
    def ok(a, b):
        return a != b and use[a] < 2 and use[b] < 2 and frozenset((a, b)) not in past and all(frozenset((a, b)) != frozenset((o[0], o[1])) for o in out)
    top = sorted(i for i, x in P.items() if x["등급"] in "SAB" and x["자리"] == "일반" and i in S and blanks(i) < 3)
    heirs = [i for i in top if P[i]["종류"] == "자식"]
    # [상위 12쌍] 계승 4쌍 이상(2세션부터) → 나머지 상위
    want_heir = 4 if sess >= 2 else 0
    for kind, src_a in (("계승", heirs), ("상위", top)):
        tries = 0
        while len(out) < 12 and tries < 2000:
            if kind == "계승" and sum(o[2] == "계승" for o in out) >= want_heir: break
            tries += 1
            if len(src_a) < 1 or len(top) < 2: break
            a = rng.choice(src_a); b = rng.choice(top)
            if not ok(a, b): continue
            st = same(a, b)
            if st is None or st > 2: continue          # 거리 규칙: 같은 태그 2개 이하만
            use[a] += 1; use[b] += 1; out.append((a, b, kind, st))
    # [무작위] 모자란 상위 쌍은 무작위로 넘김. 2세션부터 2쌍은 부활전
    # slots.csv 에 이미 빈칸 3개 이상으로 적힌 재료는 무작위에서도 뺀다(step1, 1세션 교훈: 18쌍이 빈칸으로 조합불가)
    allids = sorted(i for i, x in P.items() if x["자리"] == "일반" and not (i in S and blanks(i) >= 3))
    kept = sorted(i for i, x in P.items() if x["자리"] == "부활전")
    need_rev = 2 if (sess >= 2 and kept) else 0
    tries = 0
    while len(out) < 20 and tries < 5000:
        tries += 1
        rev = sum(o[2] == "부활" for o in out) < need_rev
        a = rng.choice(kept if rev else allids); b = rng.choice(allids)
        if not ok(a, b): continue
        use[a] += 1; use[b] += 1; out.append((a, b, "부활" if rev else "무작위", same(a, b)))
    # [연산 배정]
    if sess == 1:
        ops = OPS * 3 + rng.sample(OPS, 2)
    else:
        n = collections.Counter(); k = collections.Counter()
        dec = {d["자식ID"]: d["판정"] for d in rows(f"{C}/decisions.csv")}
        for c in rows(f"{C}/combos.csv"):
            n[c["연산"]] += 1; k[c["연산"]] += dec.get(c["자식ID"]) in ("채택", "유지")
        rate = {o: (k[o] + 1) / (n[o] + 2) for o in OPS}
        ops = OPS + rng.choices(OPS, k=4) + rng.choices(OPS, weights=[rate[o] for o in OPS], k=10)
        cnt = collections.Counter(ops)
        for o in OPS:                                   # 세션당 2번 미만 금지
            while cnt[o] < 2:
                j = max(range(len(ops)), key=lambda i: cnt[ops[i]]); cnt[ops[j]] -= 1; ops[j] = o; cnt[o] += 1
    rng.shuffle(ops)
    new = not os.path.exists(f"{C}/pairs.csv")
    with open(f"{C}/pairs.csv", "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, PC)
        if new: f.write("﻿"); w.writeheader()
        res = []
        for n_, (a, b, kind, st) in enumerate(out, 1):
            ga, gb = P[a]["등급"], P[b]["등급"]
            key = lambda i: (GR[P[i]["등급"]], P[i]["합계"])
            bone = a if key(a) > key(b) else b if key(b) > key(a) else rng.choice([a, b])
            r = dict(세션=sess, seed=sess * 1000 + rnd, 쌍번호=n_, 구분=kind, 부모1=a, 등급1=ga, 부모2=b, 등급2=gb,
                     뼈대=bone, 연산=ops[n_ - 1] if n_ <= len(ops) else rng.choice(OPS), 같은태그수="" if st is None else st)
            w.writerow(r); res.append(r)
    print(json.dumps(res, ensure_ascii=False))
    print(f"상위 {sum(o[2]=='상위' for o in out)} / 계승 {sum(o[2]=='계승' for o in out)} / 무작위 {sum(o[2]=='무작위' for o in out)} / 부활 {sum(o[2]=='부활' for o in out)} (상위 재료 {len(top)}개)", file=sys.stderr)
if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]))
