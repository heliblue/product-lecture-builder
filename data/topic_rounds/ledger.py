# 주제 순환 루프 장부 관리 (append-only). 저장소 루트에서 실행.
# python3 data/topic_rounds/ledger.py setup | next | ingest <round.json> | stats
import csv, json, sys, os, subprocess, collections
from datetime import datetime, timezone, timedelta
D = os.environ.get("LEDGER_DIR", "data/topic_rounds"); P = os.environ.get("LEDGER_PREFIX", "T"); KST = timezone(timedelta(hours=9))
IDEAS = ["ID","생성시각","라운드","구역","방법","출처","트랙","주제","통념","사실","행동","혜택숫자","훅","훅유형","적용대상","출처URL","검증상태"]
EVENTS = ["ID","시각","이벤트","G1","G2","G3","G4","G5","G6","G7","합계","사유코드","사유문장","결정메모"]
ZONES = {1:"안 찾아간 돈",2:"기본값 바꾸기",3:"새는 돈",4:"무료 공공 서비스",5:"가진 물건의 숨은 기능",6:"순서·습관 바꾸기",7:"몸이 바로 아는 것",8:"와 진짜? 과학·동물·자연",9:"음식·주방",10:"경제·뉴스 상식",11:"(누구)에게 (언제) 하기 좋은 것"}
METHODS = {"M1":"통념 뒤집기","M2":"기본값 추적","M3":"통계 역추적","M4":"FAQ 역추적","M6":"관심 역추적"}  # M5 불만 역추적은 v3에서 뺌(R91·R92 기록만)
VRANK = {"원문확인":3,"보도2곳일치":2,"보도1곳(미확인)":1}
now = lambda: datetime.now(KST).strftime("%Y-%m-%d %H:%M")
def st(): return json.load(open(f"{D}/state.json"))
def save(s): json.dump(s, open(f"{D}/state.json","w"), ensure_ascii=False, indent=1)
def rows(f): return list(csv.DictReader(open(f"{D}/{f}", encoding="utf-8-sig")))
def append(f, cols, recs):
    new = not os.path.exists(f"{D}/{f}")
    with open(f"{D}/{f}", "a", newline="", encoding="utf-8-sig" if new else "utf-8") as fh:
        w = csv.DictWriter(fh, cols);
        if new: w.writeheader()
        for r in recs: w.writerow({k: r.get(k, "") for k in cols})
def ensure_g7():
    f = f"{D}/events.csv"
    if not os.path.exists(f): return
    with open(f, encoding="utf-8-sig") as fh: rd = list(csv.DictReader(fh))
    with open(f, encoding="utf-8-sig") as fh: head = fh.readline().strip().split(",")
    if "G7" in head: return
    with open(f, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, EVENTS); w.writeheader()
        for r in rd: w.writerow({k: r.get(k, "") for k in EVENTS})
def setup():
    if os.path.exists(f"{D}/state.json"): print("이미 있음"); return
    save({"round":0,"patterns":[],"champions":[],"zero_streak":0,"used_combos":[],"rest_zones":{},"force_method_change":False,"next_id":1})
    append("ideas.csv", IDEAS, []); append("events.csv", EVENTS, []); print("setup ok")
def survival_rate():
    ev = rows("events.csv"); idea = {r["ID"]: r for r in rows("ideas.csv")}
    tot = collections.Counter(); sv = collections.Counter()
    for r in ev:
        i = idea.get(r["ID"]);
        if not i: continue
        k = (i["구역"], i["방법"])
        if r["이벤트"] == "생성": tot[k] += 1
        if r["이벤트"] == "생존확정": sv[k] += 1
    return tot, sv
def next_combo():
    s = st(); used = s["used_combos"]; rest = {int(z): n for z, n in s.get("rest_zones", {}).items() if n > 0}
    allc = [(z, m) for z in ZONES for m in METHODS]
    last_m = used[-1][1] if used else None
    cand = [c for c in allc if list(c) not in used and c[0] not in rest]
    if s.get("force_method_change") and last_m: cand = [c for c in cand if c[1] != last_m] or cand
    if cand:
        # 구역을 번갈아: 최근에 안 쓴 구역 우선
        recent = [u[0] for u in used[-6:]]
        cand.sort(key=lambda c: (c[0] < 7, recent.count(c[0]), -recent[::-1].index(c[0]) if c[0] in recent else -99))  # v3: 새 구역 7~11 먼저
        z, m = cand[0]; sub = ""
    else:
        tot, sv = survival_rate()
        pool = [(z, m) for m in METHODS for z in ZONES if z not in rest]  # 24개 이후엔 구역이 번갈아 나오게(방법 우선 정렬)
        if s.get("force_method_change") and last_m: pool = [c for c in pool if c[1] != last_m] or pool
        n = len(used) - 24
        z, m = pool[n % len(pool)]
        sub = f"하위 주제 쪼개기 {n // len(pool) + 1}회차: '{ZONES[z]}' 구역을 하위 주제 3개로 나눠 그중 덜 다룬 하나에 집중"
    return {"round": s["round"] + 1, "zone": z, "zoneName": ZONES[z], "method": m, "methodName": METHODS[m],
            "sub": sub, "patterns": s["patterns"][-8:], "review": (s["round"] + 1) % 3 == 2,
            "champions": champs_view(s)}
def champs_view(s):
    idea = {r["ID"]: r for r in rows("ideas.csv")}
    return [dict(c, 주제=idea.get(c["ID"], {}).get("주제", ""), 훅=idea.get(c["ID"], {}).get("훅", "")) for c in s["champions"]]
def key(c): return (c["total"], VRANK.get(c["verify"], 0), c["breadth"], c["hook"])
def felt(g):  # v2 체감 규칙(spec.md): 길① G3=2·G6>=1, 길② G6=2
    if (g[2] == 2 and g[5] >= 1) or g[5] == 2: return 2
    return 1 if max(g[2], g[5]) >= 1 else 0
RULE = "v2"  # ingest 때 라운드 JSON의 "rule"로 바뀜(v3: 7관문 합 14점, 12점 통과)
def total(g):  # 6관문=예전 합계, 7관문 v2=G1+G2+G4+G5+G7+체감, v3=7관문 합
    if len(g) == 6 or RULE == "v3": return sum(g)
    return g[0] + g[1] + g[3] + g[4] + g[6] + felt(g)
def passes(g):
    if len(g) == 6: return sum(g) >= 10 and min(g) > 0
    if RULE == "v3": return sum(g) >= 12 and min(g) > 0
    return total(g) >= 10 and felt(g) == 2 and min(g[0], g[1], g[3], g[4], g[6]) > 0
def gl(g): return {f"G{i+1}": g[i] for i in range(len(g))} | {"합계": total(g)}
def ingest(path):
    global RULE
    ensure_g7(); R = json.load(open(path)); RULE = R.get("rule", "v2"); s = st(); rnd = R["round"]; t = now(); ev = []; ideas = []
    tr = {}  # 임시번호 → ID
    for c in R["candidates"]:
        i = f"{P}-{s['next_id']:04d}"; s["next_id"] += 1; tr[c["tmp"]] = i
        ideas.append({"ID": i, "생성시각": t, "라운드": rnd, "구역": R["zone"], "방법": R["method"], "출처": c.get("origin", "AI"),
            "트랙": c["track"], "주제": c["topic"], "통념": c["myth"], "사실": c["fact"], "행동": c["action"], "혜택숫자": c["benefit"],
            "훅": c["hook"], "훅유형": c["hook_type"], "적용대상": c["target"], "출처URL": " ".join(c["urls"]), "검증상태": c["verify"]})
        ev.append({"ID": i, "시각": t, "이벤트": "생성", "결정메모": c.get("memo", "")})
    attacked = {a["tmp"]: a for a in R.get("attack", [])}
    passed = []
    for c in R["candidates"]:
        i = tr[c["tmp"]]; g = c["gates"]
        if c.get("dup"):
            ev.append({"ID": i, "시각": t, "이벤트": "중복", **gl(g), "사유코드": "D-DUP", "사유문장": c["reason"][:30], "결정메모": c.get("dup_of", "")}); continue
        if c.get("excluded"):
            ev.append({"ID": i, "시각": t, "이벤트": "제외", **gl(g), "사유코드": "D-EXC", "사유문장": c["reason"][:30], "결정메모": c.get("memo", "")}); continue
        ok = passes(g)
        if c["track"] == "B":
            ev.append({"ID": i, "시각": t, "이벤트": "1차통과" if ok else "1차탈락", **gl(g), "사유코드": c["code"], "사유문장": ("트랙B(제휴용) " + c["reason"])[:30], "결정메모": "트랙B: 생존 수·챔피언 제외"}); continue
        ev.append({"ID": i, "시각": t, "이벤트": "1차통과" if ok else "1차탈락", **gl(g), "사유코드": c["code"], "사유문장": c["reason"][:30], "결정메모": c.get("memo", "")})
        if ok: passed.append(c)
    surv = []
    for c in passed:
        i = tr[c["tmp"]]; a = attacked.get(c["tmp"])
        if not a:
            ev.append({"ID": i, "시각": t, "이벤트": "반박탈락", **gl(c["gates"]), "사유코드": "D-ETC", "사유문장": "반박 검수 결과 누락(미검증)", "결정메모": "다음 재심에서 다시 볼 것"}); continue
        g = a["gates"]
        if a["drop"] or not passes(g):
            ev.append({"ID": i, "시각": t, "이벤트": "반박탈락", **gl(g), "사유코드": a["code"], "사유문장": a["reason"][:30], "결정메모": a.get("memo", "")})
        else:
            surv.append({"tmp": c["tmp"], "ID": i, "g": g, "a": a})
        if a.get("target"): pass
    surv.sort(key=lambda x: (total(x["g"]), VRANK.get(x["a"]["verify"], 0), x["a"]["breadth"], x["a"]["hook_strength"]), reverse=True)
    keep, over = surv[:4], surv[4:]
    for x in over:
        ev.append({"ID": x["ID"], "시각": t, "이벤트": "반박탈락", **gl(x["g"]), "사유코드": "D-ETC", "사유문장": "라운드 생존 상한 4개 초과", "결정메모": x["a"].get("memo", "")})
    for x in keep:
        a = x["a"]
        ev.append({"ID": x["ID"], "시각": t, "이벤트": "생존확정", **gl(x["g"]), "사유코드": a["keep_code"], "사유문장": a["keep_reason"][:30],
                   "결정메모": f"압축: {a['compressed']} | 적용대상: {a['target']} | 검증: {a['verify']}"})
        c = {"ID": x["ID"], "total": total(x["g"]), "verify": a["verify"], "breadth": a["breadth"], "hook": a["hook_strength"], "round": rnd}
        ch = s["champions"]
        if len(ch) < 5:
            ch.append(c); ev.append({"ID": x["ID"], "시각": t, "이벤트": "챔피언진입", **gl(x["g"]), "사유코드": a["keep_code"], "사유문장": "빈자리 진입", "결정메모": ""})
        else:
            low = min(ch, key=key)
            if key(c) > key(low):
                ch.remove(low); ch.append(c)
                why = next(n for n, (p, q) in zip(["합계", "검증상태", "적용대상 넓이", "훅 강도"], zip(key(c), key(low))) if p != q)
                ev.append({"ID": x["ID"], "시각": t, "이벤트": "챔피언진입", **gl(x["g"]), "사유코드": a["keep_code"], "사유문장": f"{low['ID']}에 {why}로 승리"[:30], "결정메모": a["keep_reason"]})
                ev.append({"ID": low["ID"], "시각": t, "이벤트": "챔피언탈락", "합계": low["total"], "사유코드": "D-LOSE", "사유문장": f"{x['ID']}에 {why}로 패배"[:30]})
                s["patterns"].append(f"R{rnd} {x['ID']}>{low['ID']}({why}): {a.get('win_line', a['keep_reason'])}")
                s.setdefault("swaps", 0); s["swaps"] += 1
            else:
                ev.append({"ID": x["ID"], "시각": t, "이벤트": "생존확정", "합계": total(x["g"]), "사유코드": "D-LOSE", "사유문장": f"방어전 {low['ID']}에 패배, 장부만"[:30]})
    # 재심
    rv = R.get("review")
    if rv:
        for d in rv.get("demote", []):
            ev.append({"ID": d["ID"], "시각": t, "이벤트": "재심강등", "합계": d.get("total", ""), "사유코드": d["code"], "사유문장": d["reason"][:30], "결정메모": d.get("memo", "")})
            s["champions"] = [c for c in s["champions"] if c["ID"] != d["ID"]]
        for z in rv.get("rest_zones", []): s.setdefault("rest_zones", {})[str(z)] = 2
        open(f"{D}/review_{rnd:02d}.md", "w").write(rv["md"])
        s["learned"] = rv.get("learned", [])
    for z in list(s.get("rest_zones", {})):
        if str(R["zone"]) != z: s["rest_zones"][z] = max(0, s["rest_zones"][z] - 1)
    append("ideas.csv", IDEAS, ideas); append("events.csv", EVENTS, ev)
    s["used_combos"].append([R["zone"], R["method"]]); s["round"] = rnd
    s["zero_streak"] = 0 if keep else s["zero_streak"] + 1
    s["force_method_change"] = s["zero_streak"] >= 2
    save(s)
    if rnd % 3 == 2 or rv: stats()
    report(rnd, R, len(ideas), len(keep), ev, t)
def report(rnd, R, ngen, nkeep, ev, t):
    s = st()
    codes = collections.Counter(e.get("사유코드", "") for e in ev if e.get("사유코드", "").startswith("D-"))
    nc = next_combo()
    rep = [f"R{rnd} 구역{R['zone']}×{R['method']}: 생성 {ngen} / 생존 {nkeep}",
           f"탈락 1위 사유: {codes.most_common(1)[0] if codes else '-'}",
           f"챔피언 교체: {'있음' if any(e.get('이벤트')=='챔피언탈락' for e in ev) else '없음'} (명단 {len(s['champions'])}개)",
           f"다음: 구역{nc['zone']} {nc['zoneName']} × {nc['method']} {nc['methodName']}"]
    print("\n".join(rep)); open(f"{D}/round_reports.md", "a").write(f"\n## R{rnd} ({t})\n" + "\n".join("- " + x for x in rep) + "\n")
def stats():
    ev = rows("events.csv"); idea = {r["ID"]: r for r in rows("ideas.csv")}; s = st()
    dc = collections.Counter(e["사유코드"] for e in ev if e["사유코드"].startswith("D-"))
    kc = collections.Counter(e["사유코드"] for e in ev if e["사유코드"].startswith("K-") and e["이벤트"] == "생존확정")
    tot, sv = survival_rate()
    L = [f"# 통계 (갱신 {now()}, 라운드 {s['round']})", "", "## 1. 사유코드별 건수", "버린 이유: " + ", ".join(f"{k} {v}" for k, v in dc.most_common()),
         "살린 이유: " + ", ".join(f"{k} {v}" for k, v in kc.most_common()), "", "## 2. 구역 × 방법 생존율(생존/생성)", "| 구역 | M1 | M2 | M3 | M4 |", "|---|---|---|---|---|"]
    for z in ZONES:
        L.append(f"| {z} {ZONES[z]} | " + " | ".join(f"{sv[(str(z), m)]}/{tot[(str(z), m)]}" if tot[(str(z), m)] else "-" for m in METHODS) + " |")
    first = {}
    for e in ev:
        if e["이벤트"] in ("1차통과", "1차탈락") and e["G1"]: first[e["ID"]] = e
    L += ["", "## 3. 관문별 평균(1차 채점)"]
    if first: L.append(" / ".join(f"G{i} {sum(int(e[f'G{i}']) for e in first.values())/len(first):.2f}" for i in range(1, 7)))
    L += ["", "## 4. 이번 묶음에서 배운 것"] + [f"- {x}" for x in s.get("learned", [])[:3]]
    open(f"{D}/stats.md", "w").write("\n".join(L) + "\n")
if __name__ == "__main__":
    os.chdir(subprocess.check_output(["git", "rev-parse", "--show-toplevel"]).decode().strip())
    cmd = sys.argv[1]
    if cmd == "setup": setup()
    elif cmd == "next": print(json.dumps(next_combo(), ensure_ascii=False))
    elif cmd == "ingest": ingest(sys.argv[2])
    elif cmd == "stats": stats()
    elif cmd == "report":  # 이미 반영된 라운드의 보고만 다시 출력
        rnd = int(sys.argv[2]); R = json.load(open(f"{D}/rounds/R{rnd:02d}.json"))
        ids = {r["ID"] for r in rows("ideas.csv") if r["라운드"] == str(rnd)}
        ev = [e for e in rows("events.csv") if e["ID"] in ids]
        report(rnd, R, len(ids), sum(e["이벤트"] == "생존확정" and e["사유코드"].startswith("K") for e in ev), ev, now())
