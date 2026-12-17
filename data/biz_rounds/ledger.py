# AI 1인 사업 아이디어 루프 장부 도구 (append-only). 저장소 루트에서 실행.
# python3 data/biz_rounds/ledger.py setup
#   | next                        다음 구역x방법
#   | add-ideas <json>            후보 추가(ID 자동 부여, 생성 이벤트 포함) → 부여된 ID 출력
#   | add-events <json>           이벤트 행 추가
#   | phase <이름>                state.phase 변경
#   | tick                        active_min 갱신(라운드 끝에)
#   | resume                      재개 처리(pause_log 추가, session_start 갱신)
#   | tail                        행 수와 마지막 40행 요약
#   | stats                       stats.md 다시 계산
#   | status                      종료 조건 확인
#   | xlsx [경로]                 전체 아이디어·유지/탈락 사유·등급 사유 엑셀 저장(biz_ideas.xlsx)
#   | src [라운드]                출처 해외 비율·크몽 건수 점검(해외 50% 이상, 크몽 2건 이하)
import csv, json, sys, os, subprocess, collections
from datetime import datetime, timezone, timedelta
D = "data/biz_rounds"; KST = timezone(timedelta(hours=9))
BUDGET, DEADLINE_H, PASS = float("inf"), float("inf"), 10  # 운영자 "제한 없애고 계속 돌려"(2026-12-17 20:47 KST): 예산·마감 없음, 운영자가 멈추라 할 때까지
IDEAS = ["ID","생성시각","라운드","구역","방법","출처","한줄정의","대상","지금쓰는대안","대안가격","10배근거","월수입산식","가정3개","사용AI툴","기간·투자금","첫100명채널","유형","등급","갈고리","검색어3개","출처URL","검증상태"]
EVENTS = ["ID","시각","이벤트","G1","G2","G3","G4","G5","G6","합계","등급","사유코드","사유문장","결정메모"]
ZONES = {1:"바꿔 주기",2:"실물로 나오기",3:"묶기·골라 주기",4:"한국에만 있는 귀찮음",5:"가게·매장 현장",6:"기다림·확인"}
METHODS = {"M1":"원가 분해","M2":"요구사항 삭제","M3":"끝에서 거꾸로","M4":"불만 역추적","M5":"강제 교배"}
FMT = "%Y-%m-%d %H:%M"
now = lambda: datetime.now(KST).strftime(FMT)
P = lambda f: f"{D}/{f}"
def st(): return json.load(open(P("state.json")))
def save(s): json.dump(s, open(P("state.json"), "w"), ensure_ascii=False, indent=1)
def rows(f): return list(csv.DictReader(open(P(f), encoding="utf-8-sig")))
def append(f, cols, recs):
    new = not os.path.exists(P(f))
    with open(P(f), "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, cols)
        if new: fh.write("﻿"); w.writeheader()
        for r in recs: w.writerow({k: r.get(k, "") for k in cols})
def mins(a, b): return int((datetime.strptime(b, FMT) - datetime.strptime(a, FMT)).total_seconds() // 60)
def setup():
    if os.path.exists(P("state.json")): print("state.json 있음: resume 하세요"); return
    t = now()
    save({"first_start": t, "active_min": 0, "session_start": t, "round": 0, "phase": "대기", "patterns": [], "champions": [],
          "zero_streak": 0, "used_combos": [], "pause_log": [], "next_id": 1, "rest_zones": {}, "counted_until": t})
    append("ideas.csv", IDEAS, []); append("events.csv", EVENTS, [])
    if not os.path.exists(P("thinking_log.md")): open(P("thinking_log.md"), "w").write(f"# 사고 기록 (첫 시작 {t} KST)\n")
    print("setup ok", t)
def tick():
    s = st(); t = now(); s["active_min"] += max(0, mins(s.get("counted_until", s["session_start"]), t)); s["counted_until"] = t; save(s)
    print(s["active_min"])
def resume():
    s = st(); t = now()
    last = subprocess.run(["git", "log", "-1", "--format=%cd", "--date=format-local:%Y-%m-%d %H:%M", "--", D], capture_output=True, text=True, env=dict(os.environ, TZ="Asia/Seoul")).stdout.strip()
    s["pause_log"].append({"멈춘추정": last, "재개": t}); s["session_start"] = t; s["counted_until"] = t; save(s)
    print(json.dumps({"phase": s["phase"], "round": s["round"], "active_min": s["active_min"], "last_commit": last}, ensure_ascii=False))
def survival():
    ev = rows("events.csv"); idea = {r["ID"]: r for r in rows("ideas.csv")}
    tot, sv = collections.Counter(), collections.Counter()
    for e in ev:
        i = idea.get(e["ID"])
        if not i: continue
        k = (i["구역"], i["방법"])
        if e["이벤트"] == "생성": tot[k] += 1
        if e["이벤트"] == "생존확정": sv[k] += 1
    return tot, sv
def next_combo():
    s = st(); used = [tuple(u) for u in s["used_combos"]]
    rest = {int(z) for z, n in s.get("rest_zones", {}).items() if n > 0}
    last_m = used[-1][1] if used else None
    allc = [(z, m) for m in METHODS for z in ZONES if z not in rest]
    cand = [c for c in allc if c not in used]
    if s.get("zero_streak", 0) >= 2 and last_m: cand = [c for c in cand if c[1] != last_m] or cand
    sub = ""
    if cand:
        recent = [u[0] for u in used[-6:]]
        cand.sort(key=lambda c: recent.count(c[0])); z, m = cand[0]
    else:
        tot, sv = survival()
        zr = collections.Counter(); zt = collections.Counter()
        for (z, m), n in tot.items(): zt[int(z)] += n; zr[int(z)] += sv[(z, m)]
        top3 = sorted(ZONES, key=lambda z: -(zr[z] / zt[z] if zt[z] else 0))[:3]
        n = len(used) - 30; z = top3[n % 3]
        ms = [m for m in METHODS if m != last_m]; m = ms[n % len(ms)]
        sub = f"하위 주제 쪼개기 {n // 3 + 1}회차: '{ZONES[z]}'를 하위 주제 3개로 나눠 덜 다룬 하나에 집중"
    return {"round": s["round"] + 1, "zone": z, "zoneName": ZONES[z], "method": m, "methodName": METHODS[m], "sub": sub,
            "patterns": s["patterns"][-8:], "review": (s["round"] + 1) % 3 == 2, "champions": s["champions"], "zero_streak": s["zero_streak"]}
def add_ideas(path):
    s = st(); t = now(); recs = json.load(open(path)); out = []; ev = []
    for r in recs:
        i = f"B-{s['next_id']:04d}"; s["next_id"] += 1; r = dict(r, ID=i, 생성시각=t); out.append(r)
        ev.append({"ID": i, "시각": t, "이벤트": "생성", "결정메모": r.get("_memo", "")})
    append("ideas.csv", IDEAS, out); append("events.csv", EVENTS, ev); save(s)
    print(json.dumps([[r.get("_tmp", ""), r["ID"]] for r in out], ensure_ascii=False))
def add_events(path):
    t = now(); recs = json.load(open(path))
    for r in recs:
        r.setdefault("시각", t)
        if "gates" in r:
            g = r.pop("gates"); r.update({f"G{k+1}": g[k] for k in range(6)}); r["합계"] = sum(g)
    append("events.csv", EVENTS, recs); print(len(recs), "행")
def tail():
    i = rows("ideas.csv"); e = rows("events.csv")
    print(f"ideas {len(i)}행, events {len(e)}행")
    for r in i[-40:]: print(r["ID"], r["라운드"], r["구역"], r["방법"], r["한줄정의"])
def grade_now():
    g = {}
    for e in rows("events.csv"):
        if e["등급"]: g[e["ID"]] = e["등급"]
    return g
def stats():
    ev = rows("events.csv"); s = st()
    dc = collections.Counter(e["사유코드"] for e in ev if e["사유코드"].startswith("D-"))
    kc = collections.Counter(e["사유코드"] for e in ev if e["사유코드"].startswith("K-") and e["이벤트"] == "생존확정")
    tot, sv = survival()
    L = [f"# 통계 (갱신 {now()}, 라운드 {s['round']}, 누적 {s['active_min']}분)", "", "## 1. 사유코드별 건수",
         "버린 이유: " + (", ".join(f"{k} {v}" for k, v in dc.most_common()) or "-"),
         "살린 이유: " + (", ".join(f"{k} {v}" for k, v in kc.most_common()) or "-"), "",
         "## 2. 구역 x 방법 생존율(생존/생성)", "| 구역 | " + " | ".join(METHODS) + " |", "|---|" + "---|" * len(METHODS)]
    for z in ZONES:
        L.append(f"| {z} {ZONES[z]} | " + " | ".join(f"{sv[(str(z), m)]}/{tot[(str(z), m)]}" if tot[(str(z), m)] else "-" for m in METHODS) + " |")
    first = {}
    for e in ev:
        if e["이벤트"] in ("1차통과", "1차탈락") and e["G1"]: first[e["ID"]] = e
    L += ["", "## 3. 관문별 평균(1차 채점), 등급별 개수"]
    if first: L.append(" / ".join(f"G{k} {sum(int(e[f'G{k}']) for e in first.values())/len(first):.2f}" for k in range(1, 7)))
    gc = collections.Counter(grade_now().values()); L.append("등급: " + " / ".join(f"{k} {gc.get(k, 0)}" for k in ["S","A","B","C","D","보류"]))
    L += ["", "## 4. 이번 묶음에서 배운 것"] + [f"- {x}" for x in s.get("learned", [])[:3]]
    open(P("stats.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L[:12]))
KR_DOM = ("kmong.com","naver.com","daum.net","11st.co.kr","soomgo.com","tossplace.com","glasswallet.com","ajd.co.kr","bizforms.co.kr",
          "yugacrew.com","miso.kr","i-boss.co.kr","jab-guyver.co.kr","eopla.net","kyobobook.co.kr","ridibooks.com","brunch.co.kr","ssg.com","marpple.com","postype.com",
          "coupang.com","tistory.com","kakao.com","kakaocorp.com","yes24.com","musinsa.com","ohou.se","tumblbug.com","idus.com","misik.io","toss.im",
          "baemin.com","yanolja.com","goodchoice.kr","zigbang.com","dabangapp.com","wanted.co.kr","sooldamhwa.com","inflearn.com","class101.net","snaps.com","redprinting.co.kr","ajunews.com","oding.co.kr","sinbuya.com","weddingday.kr","naewoeilbo.com","dominilbo.com","smarthaccp.io","ewangmart.com","marpple.com","mrtee.co.kr","ddaily.co.kr","asiae.co.kr","reci.menu","liptong.com","nongmin.com","ihopenews.com","sesang-file.com","newsis.com","hankyung.com","venturesquare.net","dandiplan.com","sellmath.com","marketup.kr","sellernow.co.kr","clobe.ai","sellermoim.com","yesg2m.com","11st.co.kr","biigyo.com","copymon.com","aitimes.com","g-enews.com","booktory.com","foryoubooks.com","novahwp.com","qanda.ai","inflow-ai.io","magnabiz.com","qnector.kr","sajangbu.com","deli-go.co.kr","oemkorea.com","selfcos.com","hyunjintrading.com","suchulnote.com","kita.net","myungdongsoosun.com","daangn.com","dongnaejangin.kr","zibsuri.com","moongori.com","clien.net","talkorder.net","worknong.com","ddtalk.co","maeilsaeot.com","computerlaundry.com","flori.ai.kr","idomin.com","tadsmart.co.kr","munhwa.com","apps.apple.com/kr","domeprinting.com","gongbiz.kr","handsos.com","doberman.kr","mowatool.com","baeyong.com","1propack.com","worldnapkin.com","motin.co.kr","thescoop.co.kr","botn.app","quto.kr","aitimes.com","wonynote.com","studioplan.kr","bodycodi.com","excload.com","farmfree.co.kr","songjang.com","ulmadna.com","euro-tile.vercel.app","groomernote.com","posle.kr","pyonblix.com","junsungki.com","safeean.com","mombusan.org","jangkki.com","easypick.co.kr","byline.network","qgosu.com","grow-space.io","printmigo.com/ko","lunawhale.com","teacherville.co.kr","issamgpt.com","linkoneai.io","marketbom.com","foodrain.com","foodlogic.co.kr","margofoodlab.com","hiworker.com","zdnet.co.kr","ekw.co.kr","siruya.co.kr","costnote.app","mgdj.co.kr","alphaca.kr","anyonecompany.kr","momentums-app.com","pixpics.io","pickshot.app","rootrix.com","dasansoft.com","frefins.com","uton-ai.com","idus.com","hankyung.com","cclim.kr","bongpallabs.github.io","liptong.com","ecopermshop.com","tronicsshop.co.kr","pairinggo.kr","enewstoday.co.kr","platum.kr","repairparadise.co.kr","modo.io.kr","cleandysoft.com","lifoli.co.kr","eggcode.co.kr","wekkuklive.com","bkalive.com","courtx.co.kr","match.allinfoland.com","onulfish.com","jabapos.co.kr","kluboapp.com","gongbiz.kr","billi.co.kr","miso.kr","mediatoday.co.kr","korilife.com","nextgennews.co.kr","carwashmanage.kr","beauty.yonggam.com","carefor.co.kr","thoy.co.kr","worijip.com","ssople.com","spacecloud.kr","eventdeco.co.kr","cornsoft.co.kr","ko.wikipedia.org","startup.publicworkjob.com","easycoffee.kr","coffeelikus.com","isucoffeefactory.co.kr","parea.co.kr","soolhanjan.com","ideaboom.net","m.cafe.daum.net","daangn.com","ceo.baemin.com","depthscoffee.com","biz.odeopan.co.kr","skcleantec.com","cleanbell.co.kr","airplan.co.kr","jipguide.com","giftrg.kr","87sarang.com","giftoday.co.kr","ntnsystems.com","erpia.net","wine21.com","brunch.co.kr","fashionbiz.co.kr","hoyatool.com","dojangmart.net","cardoutlet.co.kr","interiorteacher.com","lifebase.kr","dailypop.kr","studionol.co.kr","sounddream.co.kr","totalrecord.co.kr","flori.ai.kr","flower.at.or.kr","buza.biz","donghaecheongjung.com","oasis.co.kr","danawa.com","foodnews.news","pf.kakao.com","newyorkmill.com","shortstar.kr","photomon.com","acza.co.kr","taesystem.co.kr","bokjinow.com","easypanme.com","coolenjoy.net","quasarzone.com","kbdmania.net","ruliweb.com","dvdprime.com","etoland.co.kr","yjinews.com","mygoyang.com","wj1news.com","jutkal.com","igimpo.com","welchon.com","domisol.net","82cook.com","news33.net","sharpiehub.com","xn--o39a1r88koy7a.com","todayan.com","1gobig.com","bomulsang.com","dcinside.com","storyofseoul.com","tenniseye.com","techinso.com","allycamera.com","saewoom.net","yumyumspoon.com","view.nate.com","tpirates.com","ranknews.net","honeytoc.com","youthlevelup.com","banaknits.com","www.uptoinfo.com","uptoinfo.com","nursemomkr.com","cleaveliving.com","routinelab.net","dailyinsight24.com","yorecipi.com","unpa.me","www.marieclairekorea.com","marieclairekorea.com","www.univ20.com","univ20.com","cellomon.com","simplelifeguide.com","zoommastory.com","pink29ana.com","www.bbororong.com","boorank.com","holinen.com","lab.maisondecoffee.com","www.briantracy2.com","briantracy2.com","nosearch.com","www.homehappyhelper.com","k.sseayo.com","dailyinsightforyou.com","maniakj.com","allways.kg-mobility.com","m.kbchachacha.com","mobile.newsis.com","sports.ambitstock.com","www.sotongsamsung.com","www.kgosu.com","luvjin.com","www.sisajournal.com","informmer.com","centertopia.com","topten-blog.com","rebtion.net","cart-rank.com","pickly.blog","wiseroute100.com","www.10000recipe.com","10000recipe.com","nextnormallife.com","magazine.lboas.com","rikareport.com","www.rikareport.com","tip.daum.net","www.ajunews.com","naw.kosmos13.com","babayo.co.kr","pandarank.net","beforepick.com","honeyranking.com","lucewpblog.com","honeytipp.com","blog.stayformspace.store","blog.signifykorea.com","arayop.com","cat-yang.com","display.cjonstyle.com","adulting.gwanho.com","daynote.blog","cash2tube.com","totalog.net","insight-stream-log.com","www.fmkorea.com","content.v.kakao.com","www.jejutwn.com","jejutwn.com","www.offyou.net","offyou.net","wikidocs.net","www.ambitstock.com","soma.titamoa.com","wanbo-kr.com","kr.xgimi.com","pages.wisely.store","todaymemory.net","community.samsung.com","r1.community.samsung.com","digi-royal.com","np-eco.com","picklinker.com","search.danawa.com","www.lowchart.com","lowchart.com","contents.kakaopay.com","m.news.nate.com","www.hiking-beginner.com","help.pe.kr","pwkor.com","www.prodartskorea.com","prodartskorea.com","mingtory.com","ymavenue.com","blog.wooricamp.com","cubeem.com","kinyu.blog","www.milemoa.com","milemoa.com","www.newspim.com","newspim.com","dabosiu.com","jelluya.com","tasty-tales.wealth-wis.com","foxcg.com","seoulkoreanman.com","www.electimes.com","electimes.com","icemaster.kr","cafe.daangn.com","www.charmsew.com","charmsew.com","20editora.com","blog.pod.shop","misulbook.com","herb-masters.com","syscallshop.com","ssjum.com","nailstartup.com","momolabdesign.com","business.roovook.com","eventpft.com","littlehomepicks.com","gasnews.com","homehappyhelper.com","teamtestdrive.com","zzantechlife.com","mylifehouse.glowfly08.com","mompickdaily.com","www.reshoe.com","reshoe.com","gulgul.co.kr","fottontuxedo.co.kr","hwst.co.kr","myweddingtip.com","bigstem.co.kr","rarokorea.com","dtpia.co.kr","wagle.knowledgedep.com","cozymake.kr","info-rainmaker.co.kr","tools.devcomma.com","studio1st.kr","babybilly.app","fnbplanet.com","wepick.kr","sblog.i-scream.co.kr","ssam.teacherville.co.kr","hobbada.github.io","kixxman.com","ahomecare.kr","seroclean.com","ziumclean.com","bchium.com","bangsoo119.com","connara.com","repairhomecheck.com","m.sedaily.com","gasik.kr","lamiconvention.com","kosinnews.com","santarally.net","gsrotary.or.kr","www.ri3680.org","ri3680.org","www.ri3590.org","ri3590.org","rental-labs.com","jinsungstan.com","hasugumaster.com","drainpro.co.kr","m.ruliweb.com","m.dcinside.com","m.musicmeca.com","mckumdo.com","idaegu.com","issueground.com","golfjournal.co.kr","theideas.co.kr","groundgolfkorea.com","chordtool.com","11ukul.com","tcatmon.com","cboard.net","kumchon.es.kr","enews.sen.go.kr","school.cbe.go.kr","vip.himentor.co.kr","busan.go.kr","info.childcare.go.kr","busan.childcare.go.kr","gwangju.childcare.go.kr","newsmeta.kr","mom-mom.net","themomstory.co.kr","signai.elyssia.co.kr","0xsolpi.com","panissue.com","www.panissue.com","kidsname.co.kr","ceojhn.com","www.ceojhn.com","ynenews.kr","www.ynenews.kr","enjoiyourlife.com","tagproduction.kr","interis.co.kr","baduk.hangame.com","www.kbaduk.or.kr","kbaduk.or.kr","okbaduk.com","promobank.infobuying.com","seouland.com","www.seouland.com","fpn119.co.kr","www.fpn119.co.kr","cctimes.kr","www.cctimes.kr","kfenc.com","enuri.com","www.enuri.com","foxun.net","dasaja.co.kr","www.khan.co.kr","mt.co.kr","www.mt.co.kr","www.marpple.com","www.wikitree.co.kr","zippoom.com","opm.kr","www.opm.kr","7777car.com","motorcube.co.kr","www.motorcube.co.kr","7269.kr","blog.tpick.kr","h-yeoun.com","mmovenews.co.kr","sdgn.co.kr","infotipguide.com","kbthink.com","tripsoda.com","inahora.com","www.inahora.com","hangang.seoul.go.kr","kyeongin.com","www.kyeongin.com","iusm.co.kr","www.iusm.co.kr","iexceller.com","www.iexceller.com","zulgun.com","jhnsoft.co.kr","www.jhnsoft.co.kr","daabie.com","tali.kr","moneyroan.com","www.nongmin.com","iwjnews.com","www.iwjnews.com","catholictimes.org","www.catholictimes.org","mdsd.or.kr","www.mdsd.or.kr","cagiheung.or.kr","www.cagiheung.or.kr","plan.danawa.com","bestshop.lge.co.kr","kotopranking.com","smartlifebook.com","www.womancs.co.kr","www.enewstoday.co.kr","www.consumernews.co.kr","imnews.imbc.com","e2news.com","www.e2news.com","gkg.co.kr","www.gkg.co.kr","pressian.com","www.pressian.com","www.clien.net","thetrippick.com","www.thetrippick.com","www.sedaily.com","sisajournal-e.com","www.sisajournal-e.com","momstalk.hansnara.pe.kr","westart.or.kr","diary73.com","www.mowatool.com","newsfarm.co.kr","www.newsfarm.co.kr","farmnmarket.com","www.farmnmarket.com","view.asiae.co.kr","kado.net","www.kado.net","www.hankyung.com","news.mt.co.kr","bokjiro.go.kr","www.bokjiro.go.kr","www.idomin.com","ibabynews.com","www.ibabynews.com","mozenrent.co.kr","lotterentacar.net","www.lotterentacar.net","www.010-5402-7518.com","rent-24.co.kr","gjdream.com","www.gjdream.com","www.hapt.co.kr","www.kihoilbo.co.kr","www.ohmynews.com","koreascience.kr","www.ccdailynews.com","newsfreezone.co.kr","www.newsfreezone.co.kr","ikpnews.net","www.ikpnews.net","splendino.com","nonghim.com","jigecha.kr","flbank.co.kr","www.flbank.co.kr","pay0-diy.com","www.ib612.com","wood24.kr","magnicad.com","mediahub.seoul.go.kr","icfoodnews.com","www.icfoodnews.com","www.82cook.com","joongboo.com","www.joongboo.com","www.civicnews.com","opengov.seoul.go.kr","www.100ssd.co.kr","100ssd.co.kr","www.incheonnews.com","incheonnews.com","www.hsnews.co.kr","hsnews.co.kr","intramagazine.com","supple.kr","kisti.re.kr","scienceon.kisti.re.kr","heraldcorp.com","biz.heraldcorp.com","www.dghma.org","dghma.org","www.munhwa.com","www.incheonilbo.com","incheonilbo.com","www.aptn.co.kr","aptn.co.kr","www.newswire.co.kr","www.shinailbo.co.kr","shinailbo.co.kr","www.aipostkorea.com","aipostkorea.com","www.venturesquare.net","www.oreumse.com","oreumse.com","dabori.co.kr","chorigol.net","www.4cu.com","4cu.com","www.a-ha.io","the-edit.co.kr","www.beer2day.com","beer2day.com","raonkong.com","hope.raonkong.com","bongeunsa.org","temple.bongeunsa.org","www.make2t.kr","monglemap.com","youth.incheon.go.kr","culture.seoul.go.kr","seoulzine.com","www.openads.co.kr","openads.co.kr","camp-road.co.kr","www.onestoprent.kr","onestoprent.kr","thorkit.kr","dpg.danawa.com","www.ajd.co.kr","www.vegannews.co.kr","vegannews.co.kr","nabelec.com","nareune.com","picdam.com","3boon1.com","blog.3boon1.com","bemypet.kr","ilovecatcare.com","mypetlife.co.kr","fandit.net","info.fandit.net","jetlag.co.kr","yeopkerphone.co.kr","lifetag.fnnews.com","www.smalllibrary.org","trevari.co.kr","bulldogclub.kr","hysk1222.com","senoman.co.kr","koreacarcare.com","brainblg.com","totalpickleball.kr","yaguanmoon.co.kr","bbs.ruliweb.com","jogisoccer.com","www.mhns.co.kr","mhns.co.kr","pitch-master.app","sbs.co.kr","news.sbs.co.kr","wisa.co.kr","bizesm.com","enetnews.co.kr","hanmogm.com","whiskyweview.com","bottle-note.com","hottrend.news","bigyocalc.com","prod.danawa.com","yeojusports.co.kr","academing.kr","m.seoul.co.kr","seoul.co.kr","designnote.kr","binkan.store","eventmoa.kr","helpsns.com","sotongsamsung.com","packingmove.com","pianoworld.co.kr","tomatodosirak.co.kr","m1.animalplanet.co.kr","modoonet.kr","weekly.cnbnews.com","seoulilbo.com","hapt.co.kr","azit.aptners.com","aptners.com","goodservice.kr","aaro.kr","hagwonon.co.kr","hocument.com","sssd.co.kr","ynoblesse.com","etoday.co.kr","keeper.ceo","rappomanager.info","fittobe.oopy.io","hadaworks.com","hanablind-studio.com","shakilabs.com","toolvil.com","thepublic.kr","amoo21.com","curtainmaster.kr","freecurtain.kr","athouse.co.kr","openon.kr","eventboot.net","guidezang.com","cashnote.zendesk.com","lensprice.kr","eyeopt.co.kr","science.ytn.co.kr","asiatime.co.kr","shinmoongo.net","chordoncode.com","yamoo.ai.kr","zerocall.kr","make2t.kr","starctmall.com","sjfmc.or.kr","mycle.co.kr","jijipapa.com","lge.co.kr","mimmi.co.kr","floxync.com","makeshop.co.kr","sabangnet.co.kr","fanfanseller.kr","goodmorningcc.com","flyairseoul.com","hansem.com","omangaziweb.com","blackyak.com","needslabs.com","licensezip.com","aptville.com","letspl.me","orcharte.com","hapzoo.live","klming.com","fassto.ai","dcf-fulfillment.com","careyounews.org","newscj.com","newspenguin.com","cooknchefnews.com","bizhankook.com","inhapress.com","hiking-beginner.com","smilecat.com","ephotoview.com","waterkiwoogi.com","petazit.com","weekendfarm.net","ib612.com","lifejoyfull.com","i-screammedia.com","civicnews.com","enolasoft.com","jijimingo.com","kokacharm.com","auroratidee.com","kyeonggi.com","cakeit.kr","feriastudio.kr","scenekoong.com","oneclicktip.com","select-helpers.com","ev7.net","unidago.com","mirimeong.com","chouchou-closet.com","dolbokhouse.com","hanboknam.com","yoondesign-m.com","saegimsori.com","sanhasi.com","daejinstone.com","gamsadream.com","msadprint.com","stackcube.io","goodsflow.com","cashplan.link","uttu.me","mhsee.com","meosidda.com","semibasement.com","hindworkshop.com","togglecraft.com","mrjt.kr","haenamgol.cafe24.com","chaisplay.com","kidkids.net","zicsong.com","atle.co.kr","korea-a.com","saf2026.com","8dogam.com","joo92.com","jirisankayak.com","chogumji.com","hansfactory.co.kr","uaballet.com","petitaile.com","byplie.com","flagstory.co.kr","2xkorea.com","honchui.com","leatherrang.com","ytn.co.kr","vircle.co.kr","weddingbook.com","mentorski.com","mujusilk.com","kgosu.com","sansuhwa.com","teahouseilji.com","megatea.co.kr","slrclub.com","campline.co.kr","superbite.net","rawside.kr","familyof5.kr","damaqua.com","helloaqua.com","art111.net","goodballoon.com","partyhae.com","partybungbung.com","life8m.com","jinstring.com","jyelabs.com","billipos.com","hannah-hong.co.kr","dalnaratoki.com","nemodi.com","yeil21.net","onumgagu.com","39steel.co.kr","topbiz.co.kr","rackhouse.kr","ambyuk.com","byjeanne.com","artincafe.com","isart.kr","jasonbarbershop.com","koreabybike.com","runmedalrun.com","matrixshop.kr","mosports.co.kr","wemakevoice.com","crobamusic.com","musicmeca.com","thepastime.net","dreamtape.net","matestory.com","delightpool.com","papiercorp.com","nypojang.com","kimcaddie.com","myclubmakers.com","ekkong2.com","bestgodoc.com","pann.nate.com","gaguyu.com","cndgagu.com","kbmaeil.com","viewus.co.kr","groovemap.io","helppang.com","khan.co.kr","hungryboarder.com","hwabang.net","baleunmoongori.com","beompick.com","saybooks.net","bunjang.co.kr","healthumer.com","bwissue.com","doumlog.com","nnnn.company","crepe.cm","dmzpaju.com","woowarhanclean.com","mungori.com","jeonjuphoto.cafe24.com","barundoor.com","pet.mcafe.me","dosinong.net","likethix.com","porypiano.com","infokakao.com","dadamoa.net","greenworldprint.com","kbizin.com","chukguwang.com","yesform.com","gogostamp.com","beanoners.com","choicemon.com","grandartmusic.com","jejunews.com","webeconomy.co.kr","smalllibrary.org","news.nate.com","bizhows.com","jaenung.net","akbobada.com","mapianist.com","midibada.com","dk-on.com","songwol-towel.com","towelst.com","marketsongwol.com","towelguide.net","towelhouse.com","ulsantkd.org","eomeo.net","drivingteacher.co.kr","rempliz.com","airday.kr","costpedia.co.kr","koreapas.com","da-gym.co.kr","tkdcon.net","taekwonnote.com","taekwonworld.net","taekwonmaru.com","koreatkdnews.com","kukinews.com","xn--2e0bkb008dn2ccuj184a.com","sisajournal.com","martin78.com","hasugubaksa.com","thefixxers.com","barohasugu.co.kr","todaysppc.com","vittzlighting.com","thecomfunny.com","printingkorea.net","moment-s.co.kr","209fa.com","unclesamsik.kr","wassada.com","xn--l89ay3u1zbu8u.com","lefkasound.com","joongna.com","beauty-sarang.net","selfcaresudal.com","jeollailbo.com","etnews.com","newstong.co.kr","publog.co.kr","dongne.gift","spantasticplace.com","helloneon.cafe24.com","minorlaser.com","ddubi0524.com","malibe.net","silver1004.com","capepool.com","flaretime.com","myfacestory.net","hanacrystal.com","giftheaven.co.kr","extrafly100.com","gigglehd.com","shinsegaegroupnewsroom.com","nantena.net","doorkitchen.info","classkim.com","btnanda.com","koreaapp.net","sciencenet.co.kr","sciencezone.co.kr","ideascience.co.kr","ijejutoday.com","sciencenara.co.kr","masterscience.co.kr","moascience.com","changjoscience.cafe24.com","hangyo.com","kiwoomedushop.co.kr","sallim-begin.com","the-rank.co.kr","foodrecipe.co.kr","getwashswat.com","myclean21.com","allibee.ai","lifeclean.kr","realpacking.com","dugoboja.com","beneinfos.com","trendofkorea.com","daehanlaw.com","shcomms12.com","issuebe.com","koramdeo.biz","ypost.kr","bbegi.com","harumall.com","infoarounds.com","noblessegold.com","upstore.kr","goldie.co.kr","roastix.co.kr","yourfactory.kr","lifejoa.com","josangnim.com","hyolove.net","beolchoman.com","mule.co.kr","wooriakki.com","bomfilm.mycafe24.com","interiorspring.com","sulfit.cloud","mababy.xyz","lunabubble.com","tilnote.io","plbees.com","printingting.com","petglet.com","kanggadintaxi.shop","pettaxicall.com","pentacongames.com","stibee.com","eunhaejune.com","edgecounting.com","recipick.cloud","kitchencost.app","snackwang.com","workmarket9.com","wefuncorp.com","chatum.io","blinkad.kr","rivervalley.uos.ac.kr","yh.syf.or.kr","teamstay.kr","eomisae.co.kr","cokemill.com","doggrade.com","cottonvillage.co.kr","blog.daum.net","todayhumor.co.kr","namu.wiki","healthbeautytips.net","xn--o39a11ottoiub69p34g.com","realuniform.co.kr","uniform-nara.com","wzggt.co.kr","ohprint.me","kyunggigown.co.kr","v.daum.net","daflsharp.com","lawsection.kr","kdrco.net","frip.co.kr","soonwidot.co.kr","oremi.co.kr","goso.co.kr","newspost.kr","consumer.go.kr","caferun.co.kr","foodtruckhouse.co.kr","picjjang.com","content.univstore.com","wellnesshub.kr","amimo.co.kr","ahairmo.com","ejewelry.co.kr","goldkeep.soavela.click","womancs.co.kr","kmib.co.kr","rgoba.kr","runningwikii.com","gardenbom.com","consumernews.co.kr","ttokttok365.com","jlhabit.com","leenafrs.co.kr","toyvillage.net","store.cafe24.com","alicekitchen.co.kr","joyofkitchen.co.kr","albup.co.kr","beautynury.com","moduapp.kr","banjjakpet.com","animalplanet.co.kr","ccdailynews.com","pet-news.or.kr","tsisalaw.com","peoplewatch.co.kr","sazinlife.com","gstudio.photo","jakestudio.net","studiopeople.kr","inno-frame.com","ksw-news.com","wikitree.co.kr","twig24.com","joeunmoon.com","filumi.co.kr","sigongplus.com","mommyestimate.com","lawtalk.co.kr","ilyosisa.co.kr","lxzin.com","newswire.co.kr","hairnury.com","yonggam.com","a-ha.io","edaily.co.kr","instiz.net","consumuch.com","kizmom.com","thefairnews.co.kr","getcash.kr","suleesuleemasulee.com","mysmallday.com","glass-record.com","gqkorea.co.kr","jinblog.kr","laromily.com","do-have.com","ppomppu.win","ocx.kr","interiorcost.kr","handsroom.co.kr","knockdog.net","dialodog.com","fmkorea.com","mustarddata.com","bobaedream.co.kr","carmanager2024.com","molkang.com","blog-korea.com","behindmark.com","dealbada.com","ai-fortunate.com","ambitstock.com","xportsnews.com","sobilife.com","beetlekim.com","emjun.com","emibaji.com","modoo.at","eqlstore.com","c-straw.com","repairandlounge.com","plumguitars.com","arca.live","illcycle.com","metroseoul.co.kr","ksilbo.co.kr","dynews.co.kr","sedaily.com","segye.com","knn.co.kr","giver.gift","ryoenjoy.com","oduk83.com","ddolmang.com","sunsang24.com","fnnews.com","domin.co.kr","nailmoa.shop","nailpreview.com","imaeil.com","seobifood.com","supplecue.com","libraryt.com","diningcode.com","polle.com","jungdawoon.net","curblhouse.com","happycampus.com","roovook.com","enddler.com","thinkingcatworks.com","on-hi.com","classup.io","rohhq.com","asomemusic.com","3octavevocal.com","theqoo.net","goojic.com","beautyinfra.com","handsos.com","ohou.se","ntnsystems.com","reactiveworks.dev","zugzag.xyz","koreailc.org","mirae-biz.com","dagym-manager.com","teamblind.com","hairzzang.com","drhanji.com","jeonju-hanokvillage.com","yeongnam.com","kongnews.net","wiselife1975.com","koreaherald.com","sulsulkorea.com","yesolbonsai.com","mowatool.com","keyzard.cc","jeongdamculture.com","jayden81.com","cafe24.com","joomoon.net","notemori.com","chi-hoo.com","claztec.net","debutbien.com","makyeparfum.com","mochaclass.com","kptc-edu.com","gamebizclub.com","tmgsmd.com","pcbang.com","ilovepcbang.com","jbnews.com","kns.tv","bookis.store","cafecomma.com","surfyangyang.com","gmarket.co.kr","k-onggi.com","egloos.com","krgem.com","hankookilbo.com","tinyticket.net","thegnnews.com","dmitory.com","koreagift.com","cemtree.com","tablemanager.io","sebastian-space.com","sigerowatch.com","peace-love-belief.com","nhasfarmland.com","sonofeliceeclub.com","ppomppu.co.kr","story.kakao.com","lefttable.com","myrealtrip.com","tourtoctoc.com","nate.com","lghellovision.net","busan.com","insight.co.kr","kihoilbo.co.kr","gogotak.com","ohmynews.com","daum.net","autohos.imweb.me","play.google.com/store/apps/details?id=kr.")
def is_kr(u):
    h = u.split("//")[-1].split("/")[0].lower()
    if "apps.apple.com/kr" in u or "/sec/" in u or "play.google.com" in u and "hl=ko" in u: return True
    return h.endswith(".kr") or any(h == d or h.endswith("." + d) for d in KR_DOM)
def src(rnd=None):
    # 라운드별 출처 검사. 운영자 규칙(2026-12-17): 해외 50% 이상, 크몽 2건 이하.
    # 서칭 규칙 개선(2026-12-17): 같은 URL은 라운드당 1번만 센다, 국내 출처(크몽 제외) 2개 이상 필수.
    R = collections.defaultdict(set); rid = {}
    def cnt(k, text):
        for u in text.split():
            if u.startswith("http"): R[k].add(u.rstrip(".,)"))
    for r in rows("ideas.csv"): rid[r["ID"]] = r["라운드"]; cnt(r["라운드"], r["출처URL"])
    for e in rows("events.csv"):   # 보강 URL은 결정메모에 적는다
        if e["ID"] in rid: cnt(rid[e["ID"]], e["결정메모"])
    out = {}
    for k, us in sorted(R.items(), key=lambda kv: int(kv[0])):
        n = len(us); km = sum("kmong.com" in u for u in us); kr = sum(is_kr(u) and "kmong.com" not in u for u in us)
        ov = n - kr - km; new_rule = int(k) >= 184
        ok = bool(n) and ov / n >= 0.5 and km <= 2 and (kr >= 2 or not new_rule)
        out[k] = {"URL(고유)": n, "해외": ov, "국내": kr, "해외비율": round(ov / n, 2) if n else 0, "크몽": km, "통과": ok}
    if rnd: out = {rnd: out.get(rnd)}
    print(json.dumps(out, ensure_ascii=False))
CODE = {"H-NOEV":"근거 부족(보류)","D-G1":"아픔 없음","D-G2":"이미 있음","D-G3":"10배 아님","D-G4":"혼자 못 함","D-G5":"고객 경로 없음","D-G6":"돈 안 됨",
        "D-A1":"재검색서 발견","D-A2":"삼켜짐","D-A3":"법·규제","D-A4":"산식 붕괴","D-A5":"시간 초과","D-DUP":"중복","D-EXC":"제외"}
def grade_reason(e):
    g = [int(e[f"G{i}"]) if e.get(f"G{i}", "").strip() else None for i in range(1, 7)]
    if None in g: return ""
    tot = sum(g); zeros = [f"G{i+1}" for i, v in enumerate(g) if v == 0]; rec = e.get("등급", "")
    if e["이벤트"] == "중복": r, rule = "중복 처리 → D", "D"
    elif len(zeros) >= 2: r, rule = f"0점 관문 {len(zeros)}개({','.join(zeros)}) → D", "D"
    elif tot >= 11: r, rule = f"합계 {tot}(11~12) + 반박 통과 시 S", "S"
    elif tot >= 10: r, rule = f"합계 {tot}(10 이상) + 반박 통과 시 A", "A"
    elif tot >= 8: r, rule = f"합계 {tot}(8~9) → B", "B"
    elif tot >= 6: r, rule = f"합계 {tot}(6~7) → C", "C"
    else: r, rule = f"합계 {tot}(5 이하) → D", "D"
    if rec and rec != rule: r += f" / 기록 등급 {rec}: 결정메모 참조"
    return r
IMPORTANT_FILL = "FFE699"
REVENUE_FILL = "C6EFCE"  # 운영자 요청 수익화 구조 분석: 별도 연두 음영 (2026-12-18)
def xlsx(out=None):
    # 모든 아이디어 + 유지·탈락 사유 + 등급 사유를 엑셀로 (운영자 2026-12-17 요청)
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    out = out or P("biz_ideas.xlsx")
    ev = {}
    for e in rows("events.csv"):
        if e["이벤트"] != "생성": ev[e["ID"]] = e          # 마지막 판정 이벤트
    picks = {r["ID"]: r for r in rows("miniapp_picks.csv")} if os.path.exists(P("miniapp_picks.csv")) else {}
    wb = Workbook(); ws = wb.active; ws.title = "전체 아이디어"
    H = ["ID","출처","라운드","구역","방법","한줄정의","대상","지금쓰는대안","대안가격","10배근거","월수입산식","유형","갈고리",
         "G1","G2","G3","G4","G5","G6","합계","등급","판정(유지/탈락)","사유코드","사유코드 뜻","유지·탈락 사유","등급 사유","결정메모",
         "미니앱 채택","검색어3개","출처URL","검증상태","생성시각"]
    ws.append(H)
    for r in rows("ideas.csv"):
        e = ev.get(r["ID"], {}); code = e.get("사유코드", "")
        verdict = "" if not e else ("탈락" if code.startswith("D-") or e["이벤트"] in ("1차탈락","중복","반박탈락") else "유지")
        ws.append([r["ID"], r["출처"], int(r["라운드"]), f'{r["구역"]} {ZONES.get(int(r["구역"]), "")}', f'{r["방법"]} {METHODS.get(r["방법"], "")}',
                   r["한줄정의"], r["대상"], r["지금쓰는대안"], r["대안가격"], r["10배근거"], r["월수입산식"], r["유형"], r["갈고리"]]
                  + [int(e[f"G{i}"]) if e.get(f"G{i}", "").strip() else None for i in range(1, 7)]
                  + [int(e["합계"]) if e.get("합계", "").strip() else None, e.get("등급", ""), verdict, code, CODE.get(code, ""),
                     e.get("사유문장", ""), grade_reason(e) if e else "", e.get("결정메모", ""),
                     "Y" if r["ID"] in picks else "", r["검색어3개"], r["출처URL"], r["검증상태"], r["생성시각"]])
    if picks:
        w2 = wb.create_sheet("미니앱 트랙"); c = list(next(iter(picks.values())).keys()); w2.append(c)
        for v in picks.values(): w2.append([v[k] for k in c])
    w3 = wb.create_sheet("라운드 요약"); w3.append(["라운드","구역","방법","생성","유지","탈락","최고 합계","등급 분포","미니앱 채택"])
    byr = collections.defaultdict(list)
    for r in rows("ideas.csv"): byr[int(r["라운드"])].append(r)
    for k in sorted(byr):
        L = byr[k]; es = [ev.get(r["ID"], {}) for r in L]
        tots = [int(e["합계"]) for e in es if e.get("합계", "").strip()]
        gd = collections.Counter(e.get("등급", "") for e in es)
        keep = sum(1 for e in es if e and not e.get("사유코드", "").startswith("D-"))
        w3.append([k, L[0]["구역"], L[0]["방법"], len(L), keep, len(L) - keep, max(tots) if tots else None,
                   " ".join(f"{g}{gd[g]}" for g in ["S","A","B","C","D","보류"] if gd[g]), sum(1 for r in L if r["ID"] in picks)])
    w4 = wb.create_sheet("사유코드·등급 기준"); w4.append(["코드","뜻"])
    for k, v in CODE.items(): w4.append([k, v])
    for k, v in [("S","합계 11~12 + 반박 통과 + 챔피언"),("A","합계 10 이상 + 반박 통과"),("B","합계 8~9 또는 반박에서 1관문만 깎여 탈락"),("C","합계 6~7"),("D","합계 5 이하, 0점 관문 2개 이상, 중복, 제외")]: w4.append([k, v])
    for s in wb.worksheets:
        for cell in s[1]: cell.font = Font(bold=True, color="FFFFFF"); cell.fill = PatternFill("solid", fgColor="305496"); cell.alignment = Alignment(wrap_text=True)
        s.freeze_panes = "B2"
        for col in s.columns:
            s.column_dimensions[col[0].column_letter].width = min(45, max(8, max(len(str(c.value or "")) for c in col[:60]) * 1.3))
    # 운영자 아이디어(출처가 '운영자'로 시작)는 중요 표시: 행 전체 노란 음영 + 굵게 (운영자 2026-12-18 요청)
    for row in ws.iter_rows(min_row=2):
        src = str(row[1].value or "")
        if src.startswith("운영자(수익화"):
            for c in row: c.fill = PatternFill("solid", fgColor=REVENUE_FILL); c.font = Font(bold=True)
        elif src.startswith("운영자"):
            for c in row: c.fill = PatternFill("solid", fgColor=IMPORTANT_FILL); c.font = Font(bold=True)
    ws.auto_filter.ref = ws.dimensions
    wb.save(out); print(out, ws.max_row - 1, "행")
def status():
    s = st(); h = mins(s["first_start"], now()) / 60
    print(json.dumps({"active_min": s["active_min"], "hours_since_first": round(h, 1), "done": s["active_min"] >= BUDGET or h >= DEADLINE_H,
                      "phase": s["phase"], "round": s["round"]}, ensure_ascii=False))
if __name__ == "__main__":
    os.chdir(subprocess.check_output(["git", "rev-parse", "--show-toplevel"]).decode().strip())
    c = sys.argv[1]
    if c == "setup": setup()
    elif c == "next": print(json.dumps(next_combo(), ensure_ascii=False))
    elif c == "add-ideas": add_ideas(sys.argv[2])
    elif c == "add-events": add_events(sys.argv[2])
    elif c == "phase": s = st(); s["phase"] = sys.argv[2]; save(s); print(s["phase"])
    elif c == "tick": tick()
    elif c == "resume": resume()
    elif c == "tail": tail()
    elif c == "stats": stats()
    elif c == "status": status()
    elif c == "xlsx": xlsx(sys.argv[2] if len(sys.argv) > 2 else None)
    elif c == "src": src(sys.argv[2] if len(sys.argv) > 2 else None)
