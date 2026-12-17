# 06시까지 연속 회차(최소 대기). 루프 6 기준·후보 그대로, 내용 고정(디자인·캡션 변수만), 회차마다 변수 1개 → 재채점 → 채택/기각.
# 1000회차마다 상태 저장(states/sNNNNN.json)과 요약 1줄(progress.jsonl). 채택된 회차는 accepted.jsonl에 전부 기록.
# 30분마다 snapshot.py가 '그 시각 회차를 천 단위로 내린 회차'(예: 92,356회 → 92,000회차) 상태로 이미지를 만든다.
import json, copy, random, time, sys
from pathlib import Path
exec(open(Path(__file__).with_name("loop6.py")).read().split("\nprev = json.load")[0])
OUT = Path(__file__).resolve().parent.parent / "continuous"; (OUT / "states").mkdir(parents=True, exist_ok=True)
STOP_UTC = sys.argv[1] if len(sys.argv) > 1 else "2026-12-17T20:55"
def phase_c(n):
    m = n % 1000
    return "이미지 형태" if m < 300 else "캡션" if m < 500 else "컬러" if m < 700 else "구도"
s = json.load(open(Path(__file__).resolve().parent.parent / "loop06" / "log.json"))["final"]
n = 6000; rng = random.Random(29); r = engine.score(s); cur = engine.total(r); blk_acc = 0
json.dump(dict(n=n, state=s), open(OUT / "states" / f"s{n:06d}.json", "w"), ensure_ascii=False)
acc_f = open(OUT / "accepted.jsonl", "a"); prog_f = open(OUT / "progress.jsonl", "a")
while time.strftime("%Y-%m-%dT%H:%M", time.gmtime()) < STOP_UTC:
    n += 1; ph = phase_c(n); k, vals = rng.choice(ops6(ph) if ph != "캡션" else ops5("캡션")); old = engine.get(s, k)
    v = rng.choice([x for x in vals if x != old]); t = copy.deepcopy(s); engine.put(t, k, v); r2 = engine.score(t); new = engine.total(r2)
    lost = [i for i in r2 if r[i] and not r2[i]]; gained = [i for i in r2 if r2[i] and not r[i]]
    ok = new > cur or (new == cur and not lost and engine.soft(t) > engine.soft(s) + 1e-9)
    if ok:
        acc_f.write(json.dumps(dict(n=n, phase=ph, var=engine.label(k), before=engine.show(k, old), after=engine.show(k, v), gained=gained, lost=lost, score=new), ensure_ascii=False) + "\n"); acc_f.flush()
        s, r, cur = t, r2, new; blk_acc += 1
    if n % 1000 == 0:
        json.dump(dict(n=n, state=s), open(OUT / "states" / f"s{n:06d}.json", "w"), ensure_ascii=False)
        prog_f.write(json.dumps(dict(n=n, utc=time.strftime("%H:%M:%S", time.gmtime()), accepted=blk_acc, score=cur, x=[i for i in r if not r[i]]), ensure_ascii=False) + "\n"); prog_f.flush(); blk_acc = 0
print("stop", n)
