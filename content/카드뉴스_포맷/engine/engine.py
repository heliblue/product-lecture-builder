# 카드뉴스 1000회차 자문자답 엔진: 한 회차 = 변수 1개 변경(93번) → 100개 점검표 중 자동 측정 항목 재채점 → 점수가 오르면 채택, 아니면 기각
import copy, re, json, random
from content import *
PALETTES = {  # (배경, 글자, 강조)
 "흰바탕·빨강(시작)": ((255,255,255),(25,25,25),(229,57,53)),
 "검정·노랑": ((18,18,18),(245,245,245),(255,210,0)),
 "검정·빨강": ((18,18,18),(245,245,245),(240,70,60)),
 "크림·주황": ((250,245,232),(30,30,30),(232,110,20)),
 "크림·청록": ((250,245,232),(30,30,30),(0,128,128)),
 "진초록·크림": ((22,48,38),(246,240,224),(255,196,60)),
}
REF_BLUE = (40,40,230)
def lum(c):
    def ch(v):
        v /= 255; return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = map(ch, c); return 0.2126 * r + 0.7152 * g + 0.0722 * b
def contrast(a, b):
    la, lb = sorted([lum(a), lum(b)], reverse=True); return (la + 0.05) / (lb + 0.05)
START = dict(
 # 이미지 형태
 pagenum=False, arrow=False, header=False, footer=False, margin=50, cover_title_size=104, title_size=70, body_size=110, src_size=32, alt_text=False,
 # 문구
 cover_title=0, cover_sub=0, cover_badge=0,
 slots={"alt":0, "col":0, "speed":0, "bite":0, "cat":0, "note":0, "cta":0}, use_sum=False, use_cat_sub=True, use_cta_sub=True,
 cap_first=0, cap_tags=0, cap_q=0, cap_op=0,
 # 컬러
 palette="흰바탕·빨강(시작)", illus_mono=False, hl=True,
 # 구도
 text_pos="bottom", align="center", illus_scale=1.0,
)
ORDER = ["cover", "alt", "col", "speed", "bite", "cat", "note", "sum", "cta"]
def cards(s):
    out = [dict(slot="cover", pic="cover", badge=COVER_BADGES[s["cover_badge"]], title=COVER_TITLES[s["cover_title"]], body=COVER_SUBS[s["cover_sub"]], source="", sub="")]
    for k in ORDER[1:]:
        if k == "sum" and not s["use_sum"]: continue
        pic, vs = SLOTS[k]; t, b, src, sub = vs[s["slots"].get(k, 0)]
        if k == "cat" and not s["use_cat_sub"]: sub = ""
        if k == "cta" and not s["use_cta_sub"]: sub = ""
        out.append(dict(slot=k, pic=pic, badge="저장" if k == "cta" and s.get("cta_badge", True) else "", title=t, body=b, source=src, sub=sub, source_short=SHORT_SRC.get(k, "")))
    return out
def caption(s):
    parts = [CAP_FIRST[s["cap_first"]], CAP_BODY]
    if CAP_Q[s["cap_q"]]: parts.append(CAP_Q[s["cap_q"]])
    if CAP_OPINION[s["cap_op"]]: parts.append(CAP_OPINION[s["cap_op"]])
    parts.append(CAP_TAGS[s["cap_tags"]]); return "\n\n".join(parts)
def clen(x): return len(re.sub(r"[\s|·,?!.→①②③()'’]", "", x))
JARGON = ["가속도", "PNAS", "G "]
ENDS = ("야", "어", "래", "봐", "까?", "지?", "줘", "아", "와", "자", "거든", "해", "대", "톡", "꺽", "석", "배", "쑥")
_GCACHE = {}
def glyph_ok(text, fontfile):
    # 폰트에 없는 글자(□로 찍히는 글자)가 있으면 False. 없는 글자 '\uffff'와 같은 모양이면 없는 글자로 본다
    from PIL import ImageFont
    from pathlib import Path
    fp = str(Path(__file__).resolve().parents[3] / "tools" / "fonts" / fontfile)
    if fp not in _GCACHE: _GCACHE[fp] = (ImageFont.truetype(fp, 40), {})
    f, memo = _GCACHE[fp]
    def sig(ch): return (f.getbbox(ch), bytes(f.getmask(ch)))
    nd = memo.setdefault("__nd", sig("\uffff"))
    for ch in set(text) - set(" |"):
        if ch not in memo: memo[ch] = sig(ch) != nd
        if not memo[ch]: return False
    return True
SHORT_SRC = {}
CRIT = dict(loss_signal=False, glyph=False, t13=13, t14=(9, 14), card=40, line=15, white=0.70, contrast=7, sub_min=0, sub_check=False)
def score(s):
    cs = cards(s); n = len(cs); P = PALETTES[s["palette"]]; bg, fg, ac = P; r = {}
    cov = cs[0]; title = cov["title"]
    # ② 첫 장 훅
    r[13] = clen(title) <= CRIT["t13"] and s["cover_title_size"] >= 120
    r[14] = CRIT["t14"][0] <= clen(title) <= CRIT["t14"][1]
    r[15] = bool(re.search(r"\d", title + cov["body"]))
    r[16] = any(w in title + cov["badge"] for w in ("견주", "강아지 키우면", "우리 개", "우리 강아지"))
    r[18] = title.endswith("?") or "이유" in title
    r[19] = not any(w in title + cov["body"] for w in ("탁", "물기둥", "덥석"))
    r[20] = s["cover_title_size"] >= 120 and s["cover_title_size"] * 0.62 >= CRIT["sub_min"]
    r[21] = bg != (255,255,255) and contrast(ac, REF_BLUE) > 1.5
    r[24] = cs[1]["title"].endswith("?") or "너네" in cs[1]["title"]
    # ③ 구성·흐름
    r[25] = s["arrow"] and all(c["title"].endswith("?") or c["slot"] in ("cover", "cta", "sum") or "근데" in c["title"] or "반전" in c["title"] or "왜" in c["title"] for c in cs)
    r[26] = all(len(c["body"].split("|")) <= 2 for c in cs)
    r[27] = 7 <= n <= 10
    r[28] = True
    r[29] = any(("반전" in c["title"] or c["title"].endswith("?")) for c in cs[2:4])
    r[30] = s["pagenum"]; r[31] = s["arrow"]
    r[33] = s["use_sum"] and cs[-2]["slot"] == "sum"
    r[35] = not any(j in c["title"] + c["body"] for c in cs for j in JARGON)
    # ④ 문장
    r[37] = all(clen(c["title"] + c["body"] + c["sub"]) <= CRIT["card"] for c in cs)
    r[38] = all(clen(x) <= CRIT["line"] for c in cs for x in [c["title"]] + c["body"].split("|") + ([c["sub"]] if CRIT["sub_check"] and c["sub"] else []))
    r[39] = all(x.rstrip("?!.").endswith(ENDS) or x.endswith("?") for c in cs[1:] for x in [c["body"].split("|")[-1]])
    r[41] = any(re.search(r"(초|분|시간|원)", c["body"]) for c in cs)
    r[42] = any("너" in c["title"] + c["body"] for c in cs)
    if CRIT["loss_signal"]: r[3] = any("수의사" in c["sub"] for c in cs)  # 모르면 놓치는 신호를 카드에 적었나
    if CRIT["glyph"]:
        r[44] = all(glyph_ok(c["title"], "BlackHanSans-Regular.ttf" if c["slot"] == "cover" else "Pretendard-Bold.otf") and glyph_ok(c["body"], "BlackHanSans-Regular.ttf")
                    and glyph_ok(c["sub"] + c["badge"], "Pretendard-Bold.otf") for c in cs)
    r[45] = len({c["body"] for c in cs}) == n and sum(("덜렁" in c["title"] + c["body"]) for c in cs) <= 1
    # ⑤ 디자인
    colors = {bg, fg, ac} | (set() if s["illus_mono"] else {(95,150,215), (250,247,240)}) | ({(255,236,140)} if s["hl"] else set())
    r[48] = s["body_size"] >= 90 and s["title_size"] >= 60 and s["src_size"] >= 28
    r[49] = contrast(fg, bg) >= CRIT["contrast"] and contrast(ac, bg) >= 3
    r[50] = len(colors) <= 3
    head = 110 if s["header"] else 0; foot = 80 if s["footer"] else 0
    text_h = s["title_size"] * 1.3 + s["body_size"] * 1.3 * 2 + 60
    ill_h = 620 * s["illus_scale"]
    used = head + foot + text_h + ill_h; avail = 1350 - 2 * s["margin"]
    r[52] = (ill_h * 760 * s["illus_scale"] + text_h * 900 + (head + foot) * 1080) / (1080 * 1350) <= CRIT["white"]
    r[53] = s["margin"] >= 64
    r[54] = s["margin"] >= 40 and (s["align"] == "center" or s["margin"] >= 64)
    r[55] = s["header"] and s["footer"] and s["pagenum"]
    r[56] = used <= avail
    r[58] = s["footer"]
    # ⑥ 저장·공유
    r[59] = any("친구" in c["sub"] for c in cs)
    r[60] = s["use_sum"]
    r[61] = s["use_sum"]
    r[63] = bool(CAP_Q[s["cap_q"]]) or any("댓글" in c["sub"] for c in cs)
    r[65] = bool(CAP_OPINION[s["cap_op"]])
    r[66] = "강아지" in title or "개" in title
    r[67] = sum(bool(x) for x in (cs[-1]["body"], "댓글" in cs[-1]["sub"] and cs[-1]["sub"])) == 1
    r[68] = "계속 모아" in cs[-1]["sub"]
    # ⑦ 캡션
    cap = caption(s); tags = cap.split("\n")[-1].split()
    r[69] = CAP_FIRST[s["cap_first"]].split("?")[0] not in title
    r[71] = 3 <= len(tags) <= 5
    r[72] = s["alt_text"]
    r[73] = all(any(k in c["title"] + c["body"] for k in ("강아지", "개", "혀", "물", "고양이")) for c in cs)
    return r
STAR = {1,2,3,13,14,25,59,60,87}
def total(r): return sum((2 if k in STAR else 1) for k, v in r.items() if v)
def soft(s):
    # 동점일 때만 쓰는 보조 점수: 아직 X인 항목에 얼마나 가까워졌나(색 수, 템플릿 요소 수, 넘김 이유 있는 장 비율)
    cs = cards(s); bg, fg, ac = PALETTES[s["palette"]]
    colors = {bg, fg, ac} | (set() if s["illus_mono"] else {(95,150,215), (250,247,240)}) | ({(255,236,140)} if s["hl"] else set())
    nxt = sum(c["title"].endswith("?") or c["slot"] in ("cover", "cta", "sum") or any(w in c["title"] for w in ("근데", "반전", "왜")) for c in cs) / len(cs)
    head = 110 if s["header"] else 0; foot = 80 if s["footer"] else 0
    slack = (1350 - 2 * s["margin"]) - (head + foot + s["title_size"] * 1.3 + s["body_size"] * 1.3 * 2 + 60 + 620 * s["illus_scale"])
    text_h = s["title_size"] * 1.3 + s["body_size"] * 1.3 * 2 + 60
    ratio = (620 * s["illus_scale"] * 760 * s["illus_scale"] + text_h * 900 + (head + foot) * 1080) / (1080 * 1350)
    fit = sum(clen(c["title"] + c["body"] + c["sub"]) <= CRIT["card"] for c in cs) / len(cs) + sum(all(clen(x) <= CRIT["line"] for x in [c["title"]] + c["body"].split("|") + ([c["sub"]] if CRIT["sub_check"] and c["sub"] else [])) for c in cs) / len(cs)
    return -len(colors) + (s["header"] + s["footer"] + s["pagenum"]) / 3 + nxt + fit + min(max(slack, -300), 120) / 1000 - max(0, ratio - 0.62)
# 변수 1개씩 바꾸는 연산(단계별)
def ops_for(phase):
    O = []
    if phase == "이미지 형태":
        O += [("pagenum", [True, False]), ("arrow", [True, False]), ("header", [True, False]), ("footer", [True, False]),
              ("margin", [40, 50, 64, 80, 96]), ("cover_title_size", [104, 120, 136, 150]), ("title_size", [56, 64, 70, 80]),
              ("body_size", [80, 96, 110, 120]), ("src_size", [24, 28, 32]), ("alt_text", [True, False])]
    if phase == "페이지 문구":
        O += [(f"slots.{k}", list(range(len(SLOTS[k][1])))) for k in SLOTS if len(SLOTS[k][1]) > 1]
        O += [("use_sum", [True, False]), ("use_cat_sub", [True, False]), ("use_cta_sub", [True, False]),
              ("cap_first", [0, 1]), ("cap_tags", [0, 1, 2]), ("cap_q", [0, 1]), ("cap_op", [0, 1])]
    if phase == "훅":
        O += [("cover_title", list(range(len(COVER_TITLES)))), ("cover_sub", list(range(len(COVER_SUBS)))), ("cover_badge", list(range(len(COVER_BADGES)))),
              ("slots.alt", list(range(len(SLOTS["alt"][1]))))]
    if phase == "컬러":
        O += [("palette", list(PALETTES)), ("illus_mono", [True, False]), ("hl", [True, False])]
    if phase == "구도":
        O += [("text_pos", ["bottom", "top"]), ("align", ["center", "left"]), ("illus_scale", [0.7, 0.8, 0.9, 1.0]), ("margin", [64, 80, 96]), ("header", [True, False])]
    return O
def get(s, k): return s["slots"].get(k[6:], 0) if k.startswith("slots.") else s[k]
def put(s, k, v):
    if k.startswith("slots."): s["slots"][k[6:]] = v
    else: s[k] = v
def phase_of(n): return "이미지 형태" if n <= 100 else "페이지 문구" if n <= 400 else "훅" if n <= 600 else "컬러" if n <= 800 else "구도"
LABEL = {"pagenum":"순번 표시","arrow":"넘김 화살표","header":"상단 띠(분류·계정)","footer":"하단 계정 아이디","margin":"가장자리 여백(px)","cover_title_size":"표지 제목 크기","title_size":"장 제목 크기","body_size":"강조 문구 크기","src_size":"출처 글씨 크기","alt_text":"대체 텍스트",
 "use_sum":"요약(저장용) 장","use_cat_sub":"고양이 장 공유 문구","use_cta_sub":"마지막 장 보조 줄","cap_first":"캡션 첫 줄","cap_tags":"해시태그 묶음","cap_q":"캡션 댓글 질문","cap_op":"캡션 의견 갈림 질문",
 "cover_title":"표지 제목","cover_sub":"표지 부제","cover_badge":"표지 배지","palette":"색 조합","illus_mono":"그림 단색(3색 이내)","hl":"형광펜 강조","text_pos":"글 위치","align":"정렬","illus_scale":"그림 크기"}
def show(k, v):
    if isinstance(v, bool): return "켬" if v else "끔"
    if k == "cover_title": return COVER_TITLES[v]
    if k == "cover_sub": return COVER_SUBS[v]
    if k == "cover_badge": return COVER_BADGES[v]
    if k.startswith("slots."): t = SLOTS[k[6:]][1][v]; return f"{t[0]} / {t[1]}"
    if k == "cap_first": return CAP_FIRST[v]
    if k == "cap_tags": return CAP_TAGS[v]
    if k == "cap_q": return CAP_Q[v] or "(없음)"
    if k == "cap_op": return CAP_OPINION[v] or "(없음)"
    return str(v)
def label(k): return LABEL.get(k, {"slots.alt":"2장(대체 훅) 문구","slots.col":"원리 장 문구","slots.speed":"재훅(속도) 장 문구","slots.bite":"결정적 순간 장 문구","slots.cat":"고양이 비교 장 문구","slots.note":"반대 근거 장 문구","slots.cta":"마지막 장 문구","slots.sum":"요약 장 문구"}.get(k, k))
def run(N=1000, seed=7, start=None, offset=0):
    rng = random.Random(seed); s = copy.deepcopy(start or START); r = score(s); cur = total(r); log = []; snaps = {0: copy.deepcopy(s)}
    for n in range(1, N + 1):
        ph = phase_of(n); k, vals = rng.choice(ops_for(ph)); old = get(s, k)
        cand = [v for v in vals if v != old]; v = rng.choice(cand)
        t = copy.deepcopy(s); put(t, k, v); r2 = score(t); new = total(r2)
        gained = sorted(i for i in r2 if r2[i] and not r[i]); lost = sorted(i for i in r2 if r[i] and not r2[i])
        ok = new > cur or (new == cur and not lost and soft(t) > soft(s) + 1e-9)
        q = f"{label(k)}을(를) '{show(k, old)}' → '{show(k, v)}'로 바꾸면 점검표가 나아지나?"
        a = (f"채택: +{new-cur}점" + (" (동점, 보조 점수 상승)" if new == cur else "") + (f", 새로 O: {gained}" if gained else "") + (f", 잃음: {lost}" if lost else "")) if ok else \
            (f"기각: {'점수 하락 ' + str(new-cur) if new < cur else '점수 변화 없음'}" + (f", 잃을 항목 {lost}" if lost else ""))
        log.append(dict(n=n + offset, phase=ph, var=label(k), before=show(k, old), after=show(k, v), q=q, a=a, accepted=ok, score_before=cur, score_after=new if ok else cur, gained=gained if ok else [], lost=lost if ok else []))
        if ok: s, r, cur = t, r2, new
        if n % 100 == 0: snaps[n] = copy.deepcopy(s)
    return log, snaps
if __name__ == "__main__":
    log, snaps = run()
    acc = [l for l in log if l["accepted"]]
    print("채택", len(acc), "최종점수", log[-1]["score_after"], "/", total({k: True for k in score(START)}))
    for l in acc: print(l["n"], l["phase"], l["var"], "→", l["after"][:30], l["a"][:60])
    print({k: v for k, v in score(snaps[1000]).items() if not v})
