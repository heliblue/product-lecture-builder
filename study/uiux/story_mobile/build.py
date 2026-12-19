"""UI/UX 스토리 모바일판 생성기: 챕터 데이터 → 폰 화면 크기(390x844) PDF.
사용: python3 build.py  → UIUX_8주_스토리_모바일.pdf
화면마다 내용이 넘치면 실패하고 어느 화면인지 알려준다.
"""
import json, subprocess, os, html
W, H = 390, 844
E = html.escape

CH = [
 dict(id="w1", wk="1주차", title="UI와 UX는 뭐가 달라요?",
  scene="미션을 받은 첫날 오후. 하나는 도윤 선배를 붙잡고 제일 기초부터 물었다.",
  talk=[("h","선배, UI랑 UX요… 솔직히 같은 말 아니에요?"),
        ("d","카페 가봤지? <b>메뉴판, 버튼, 컵 디자인</b>처럼 눈에 보이는 게 <b>UI</b>야."),
        ("d","주문하고 커피 받아 나올 때까지 <b>편했다·짜증났다는 느낌 전체</b>가 <b>UX</b>고."),
        ("h","메뉴판은 예쁜데 줄이 엉망이면…?"),
        ("d","UI는 좋은데 UX는 나쁜 거지.")],
  key="UI = 보이는 것<br>UX = 겪는 것",
  fig='<div class="box"><b>UI</b> · 버튼 색, 글자 크기, 아이콘, 배치</div><div class="box"><b>UX</b> · 헤매지 않았나? 빨랐나? 또 쓰고 싶나?</div>',
  try_="오늘 쓴 앱 하나를 떠올리고 적기<br>① 눈에 띈 화면 요소 1개 → UI<br>② 짜증났던 순간 1개 → UX",
  done="UI·UX 구분", next="그날 밤, 하나는 카드콕 첫 화면을 밤새 그렸다…"),
 dict(id="w2", wk="2주차", title="그래서 누가 쓰는데?",
  scene="밤새 그린 예쁜 첫 화면. 도윤은 딱 한 마디만 했다.",
  talk=[("d","예쁘네. 근데 이거 <b>누가, 어디서</b> 써?"),
        ("h","어… 그냥 사람들이요?"),
        ("d","키오스크 앞에서 헤매는 어르신들 봤지? 넌 쉬워도 누군가는 어려워."),
        ("h","아, <b>제 기준</b>이었구나.")],
  key="내가 아니라<br>쓰는 사람 기준으로",
  fig='<div class="box bad"><b>✕ 만드는 사람 기준</b><br>첫 화면에 회사 소개<br>가입부터 하라고 함</div><div class="box good"><b>○ 쓰는 사람 기준</b><br>첫 화면에 시작 버튼<br>먼저 써보고 나중에 가입</div>',
  try_="내 앱 사용자를 한 문장으로<br>“___가 ___에서 ___하려고 쓴다”",
  done="사용자 정하기", next="사용자를 정했다. 이제 화면을 그려도 될까?"),
 dict(id="w3", wk="3주차", title="화면보다 순서가 먼저",
  scene="“이제 화면 그려도 되죠?” 도윤이 펜을 뺏었다.",
  talk=[("d","라면 끓일 때 순서 있지? 물 → 끓이기 → 면 → 스프."),
        ("d","앱도 <b>시작부터 끝까지 순서</b>를 먼저 쓰고, 칸마다 화면을 붙여."),
        ("h","순서가 10개면요?"),
        ("d","많아. <b>5개 이하</b>로. 빼도 되는 칸이 꼭 있어.")],
  key="화면 그리기 전에<br>순서 5칸부터",
  fig='<div class="flow"><div>① 앱 열기</div><div>② 글 넣기</div><div>③ 디자인 고르기</div><div>④ 미리보기</div><div>⑤ 저장 ✓</div></div><p class="cap">카드콕의 순서</p>',
  try_="내 앱 순서를 5칸으로 쓰고<br>칸마다 “없어도 되나?” 묻기",
  done="순서 5칸 완성", next="순서대로 그렸다. 그런데 버튼이 너무 많다."),
 dict(id="w4", wk="4주차", title="눈이 먼저 가는 곳",
  scene="카드콕 첫 화면에 버튼 5개. 전부 파란색이었다.",
  talk=[("d","사용자가 <b>제일 많이 누를 버튼</b>이 뭐야?"),
        ("h","‘만들기’요."),
        ("d","다 똑같이 생겨서 못 찾겠어. <b>주인공 버튼은 하나만</b> 크고 진하게.")],
  key="주인공 버튼은<br>한 화면에 하나",
  fig='''<div class="two"><div class="box bad c"><b>✕ 다 주인공</b><svg width="120" height="150"><rect x="10" y="4" width="100" height="142" rx="12" fill="none" stroke="#777" stroke-width="2"/><g fill="#2b59c3"><rect x="20" y="22" width="80" height="18" rx="4"/><rect x="20" y="48" width="80" height="18" rx="4"/><rect x="20" y="74" width="80" height="18" rx="4"/><rect x="20" y="100" width="80" height="18" rx="4"/></g></svg></div>
<div class="box good c"><b>○ 주인공 하나</b><svg width="120" height="150" font-family="NanumGothic" font-size="12"><rect x="10" y="4" width="100" height="142" rx="12" fill="none" stroke="#777" stroke-width="2"/><g fill="#ccc"><rect x="20" y="22" width="80" height="9" rx="3"/><rect x="20" y="38" width="55" height="9" rx="3"/></g><rect x="20" y="106" width="80" height="28" rx="7" fill="#2b59c3"/><text x="60" y="125" fill="#fff" text-anchor="middle">만들기</text></svg></div></div>''',
  try_="자주 쓰는 앱 캡처 1장에<br>눈 가는 순서대로 1, 2, 3 붙이기<br>1번이 주인공 버튼인가?",
  done="첫 화면 정리", next="“이거 폰에서도 돼요?” 팀장의 한마디."),
 dict(id="w5", wk="5주차", title="폰, PC, 미니앱은 다르다",
  scene="“카드콕, 폰에서도 되죠? 카톡 미니앱도 생각 중이에요.”",
  talk=[("h","PC 화면을 그냥 줄이면 되지 않아요?"),
        ("d","폰은 <b>엄지</b>, PC는 <b>마우스</b>로 써. 손이 다르면 버튼 위치도 달라."),
        ("d","미니앱은 남의 앱 안에서 잠깐 쓰는 거라 <b>열자마자</b> 뭘 하는지 보여야 해.")],
  key="기기마다<br>손과 시간이 다르다",
  fig='<div class="box"><b>📱 폰</b> · 엄지로, 중요 버튼은 아래쪽</div><div class="box"><b>💻 PC</b> · 왼쪽 메뉴 + 넓은 본문, 표 OK</div><div class="box"><b>🧩 미니앱</b> · 한 화면 한 가지 일, 가입 없이</div>',
  try_="배달앱을 폰과 PC로 열어<br>‘주문하기’ 버튼 위치 비교하기",
  done="기기별 화면 설계", next="베타 테스트 첫날, 문제가 터졌다."),
 dict(id="w6", wk="6주차", title="안 될 때도 설계한다",
  scene="베타 테스트 첫날. 지하철에서 쓰던 동료의 화면이 하얗게 멈췄다.",
  talk=[("h","잘 될 때 화면만 만들었어요…"),
        ("d","식당도 재료 떨어지면 “품절이에요, 대신 이거 어때요?” 하잖아."),
        ("d","앱도 <b>안 될 때 할 말</b>이 있어야 해.")],
  key="화면 하나에<br>상태 4가지",
  fig='<div class="box"><b>① 비었을 때</b> · “첫 카드를 만들어볼까요?”</div><div class="box"><b>② 기다릴 때</b> · “거의 다 됐어요”</div><div class="box"><b>③ 실패했을 때</b> · “인터넷이 끊겼어요” + 다시 시도</div><div class="box"><b>④ 성공했을 때</b> · “저장 완료!” + 다음 할 일</div>',
  try_="내 앱 ‘저장’ 화면의<br>4가지 상태 문장 한 줄씩 쓰기",
  done="4가지 상태 추가", next="시연까지 2주. “AI로 속도 내자.”"),
 dict(id="w7", wk="7주차", title="AI에게 설명하는 법",
  scene="하나가 AI에 입력했다. “카드뉴스 앱 예쁘게 만들어줘.” 결과는 평범했다.",
  talk=[("h","제가 원한 게 아니에요."),
        ("d","AI는 네 머릿속을 몰라. <b>지난 6주에 배운 걸 그대로 말해주면 돼.</b>"),
        ("h","누가 쓰는지, 순서, 주인공 버튼, 기기, 안 될 때…!")],
  key="배운 것 = AI 요청문",
  fig='<div class="box tpl"><b>5줄 요청문</b><br>1. 누가·어디서: 초보 운영자가 PC에서<br>2. 순서: 글 넣기→디자인→미리보기→저장<br>3. 주인공 버튼: ‘저장’만 크게<br>4. 기기: PC, 왼쪽 입력·오른쪽 미리보기<br>5. 안 될 때: 글자 넘치면 빨간 표시</div>',
  try_="결과가 별로면 다시 시키지 말고<br><b>틀린 줄만</b> 고쳐달라고 하기<br>“3번이 안 됐어. 저장만 진하게.”",
  done="AI로 화면 완성", next="시연 일주일 전, 마지막 관문."),
 dict(id="w8", wk="8주차", title="남에게 써보게 하기",
  scene="하나는 카드콕을 엄마에게 건넸다. 엄마는 첫 화면에서 30초 동안 멈췄다.",
  talk=[("h","이렇게 쉬운데 왜…? 아니다. <b>멈춘 곳이 고칠 곳</b>이구나."),
        ("d","전문가는 정답을 아는 사람이 아니야. <b>써보게 하고, 막힌 곳을 고치는 사람</b>이지.")],
  key="설명하지 말고 지켜본다<br>멈춘 곳 = 고칠 곳",
  fig='<div class="box"><b>하나의 8주</b><br>보이는 것·겪는 것 → 쓰는 사람 → 순서 → 주인공 버튼 → 기기 → 안 될 때 → AI에게 말하기 → 써보게 하기</div>',
  try_="가족·친구에게 화면을 주고<br>“○○ 해보세요”만 말하기<br>도와주지 말고 멈춘 곳 적기",
  done="시연 준비 끝", next="그리고, 시연 날."),
]

CSS = f"""
@page {{ size: {W}px {H}px; margin: 0; }}
* {{ box-sizing: border-box; }}
body {{ margin:0; font-family:'NanumGothic',sans-serif; font-size:18px; line-height:1.6; color:#1a1a1a; }}
.s {{ width:{W}px; height:{H}px; padding:28px 24px; page-break-after:always; overflow:hidden; position:relative; }}
.s:last-child {{ page-break-after:auto; }}
.wk {{ display:inline-block; background:#2b59c3; color:#fff; font-size:15px; font-weight:bold; padding:3px 12px; border-radius:12px; }}
.step {{ float:right; font-size:15px; color:#555; }}
h1 {{ font-family:'NanumSquareRound','NanumGothic'; font-size:27px; line-height:1.3; margin:14px 0 10px; }}
.scene {{ color:#555; margin:0 0 18px; }}
.t {{ display:flex; gap:10px; margin:12px 0; align-items:flex-start; }}
.who {{ flex:0 0 44px; height:44px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:14px; font-weight:bold; }}
.h .who {{ background:#f5b52e; color:#1a1a1a; }} .d .who {{ background:#2b59c3; color:#fff; }}
.b {{ background:#f2f3f6; border-radius:14px; padding:10px 14px; flex:1; }}
.d .b {{ background:#eaf0fc; }}
.key {{ border:3px solid #1a1a1a; border-radius:16px; padding:22px 12px; font-size:25px; font-weight:bold; text-align:center; line-height:1.45; margin:18px 0 22px; }}
.box {{ border:2px solid #bbb; border-radius:12px; padding:12px 14px; margin:10px 0; }}
.box.good {{ border-color:#2e8a52; }} .box.bad {{ border-color:#c0392b; }}
.c {{ text-align:center; }} .c svg {{ display:block; margin:6px auto 0; }}
.two {{ display:flex; gap:10px; }} .two .box {{ flex:1; margin:0; font-size:16px; }}
.flow div {{ border:2px solid #2b59c3; background:#eaf0fc; border-radius:10px; padding:8px 14px; margin:0 auto; width:80%; text-align:center; }}
.flow div + div {{ margin-top:22px; position:relative; }}
.flow div + div::before {{ content:'↓'; position:absolute; top:-24px; left:0; right:0; color:#2b59c3; font-weight:bold; }}
.cap {{ text-align:center; color:#555; font-size:15px; }}
.tpl {{ font-size:16.5px; line-height:1.75; }}
.try {{ background:#fff6dd; border-left:6px solid #e0a000; border-radius:8px; padding:16px; margin-top:18px; }}
.try .tt {{ color:#8a5300; font-weight:bold; display:block; margin-bottom:6px; }}
.prog {{ margin-top:28px; font-size:15px; color:#555; }}
.bar {{ height:12px; background:#e6e6e6; border-radius:6px; overflow:hidden; margin-top:6px; }}
.bar i {{ display:block; height:100%; background:#2e8a52; }}
.next {{ margin-top:26px; padding:16px; border-radius:12px; background:#2b59c3; color:#fff; font-weight:bold; }}
.next small {{ display:block; font-weight:normal; font-size:14px; opacity:.9; }}
.home {{ position:absolute; bottom:12px; left:24px; right:24px; display:flex; justify-content:space-between; font-size:15px; }}
.home a {{ color:#2b59c3; text-decoration:none; padding:14px 8px; min-width:64px; display:inline-block; text-align:center; }}
.cover {{ display:flex; flex-direction:column; justify-content:center; }}
.cover h1 {{ font-size:32px; }}
.pro {{ background:#f2f3f6; border-radius:14px; padding:16px; margin:18px 0; }}
.cta {{ display:block; text-align:center; background:#2b59c3; color:#fff; text-decoration:none; font-weight:bold; padding:16px; border-radius:12px; margin-top:12px; }}
.toc a {{ display:flex; justify-content:space-between; align-items:center; color:#1a1a1a; text-decoration:none; border-bottom:1px solid #ddd; min-height:56px; padding:6px 0; }}
.toc span {{ color:#2b59c3; font-weight:bold; width:56px; flex:0 0 56px; }}
.toc em {{ flex:1; font-style:normal; }}
.toc i {{ color:#2b59c3; font-style:normal; }}
"""

def nav(prev_id=None, next_id=None):
    l = f'<a href="#{prev_id}">‹ 이전</a>' if prev_id else '<span></span>'
    r = f'<a href="#{next_id}">다음 ›</a>' if next_id else '<span></span>'
    return f'<div class="home">{l}<a href="#toc">목차</a>{r}</div>'

def talk(who, txt):
    name = "하나" if who == "h" else "도윤"
    return f'<div class="t {who}"><div class="who">{name}</div><div class="b">{txt}</div></div>'

screens = []
screens.append(f'''<div class="s cover" id="cover"><span class="wk" style="align-self:flex-start">8주 스토리</span>
<h1>신입 하나의<br>UI/UX 8주 성장기</h1>
<p class="scene">UI·UX를 하나도 모르는 신입이<br>AI에게 화면을 정확히 설명하는 사람이 되기까지</p>
<div class="pro"><b>프롤로그</b><br>입사 첫날, 팀장이 말했다.<br>“8주 뒤, 카드뉴스 앱 <b>카드콕</b>을 사장님 앞에서 시연해요.”<br><br>하나의 속마음: <b>‘UI랑 UX가 뭔지도 모르는데…’</b></div>
<p class="cap">한 주 = 3화면 · 읽기 3분 + 해보기 5분</p>
<a class="cta" href="#w1">1주차부터 시작하기</a></div>''')
toc = "".join(f'<a href="#{c["id"]}"><span>{c["wk"][:-1]}</span><em>{c["title"]}</em><i>›</i></a>' for c in CH)
screens.append(f'<div class="s" id="toc"><h1>목차</h1><div class="toc">{toc}<a href="#epi"><span>끝</span><em>시연 날, 그리고 6개월 뒤</em><i>›</i></a></div></div>')

for i, c in enumerate(CH):
    head = f'<span class="wk">{c["wk"]}</span>'
    nid = CH[i+1]["id"] if i + 1 < len(CH) else "epi"
    screens.append(f'<div class="s" id="{c["id"]}">{head}<span class="step">1/3 이야기</span><h1>{c["title"]}</h1><p class="scene">{c["scene"]}</p>{"".join(talk(*t) for t in c["talk"])}{nav((CH[i-1]["id"]+"c") if i else "toc", c["id"]+"b")}</div>')
    screens.append(f'<div class="s" id="{c["id"]}b">{head}<span class="step">2/3 핵심</span><div class="key">{c["key"]}</div>{c["fig"]}{nav(c["id"], c["id"]+"c")}</div>')
    pct = round((i + 1) / 8 * 100)
    screens.append(f'<div class="s" id="{c["id"]}c">{head}<span class="step">3/3 해보기</span><div class="try"><span class="tt">5분 해보기</span>{c["try_"]}</div><div class="prog">카드콕 진행도 {i+1}/8 · {c["done"]}<div class="bar"><i style="width:{pct}%"></i></div></div><div class="next"><small>다음 화</small>{c["next"]}</div>{nav(c["id"]+"b", nid)}</div>')

screens.append(f'''<div class="s" id="epi"><span class="wk">에필로그</span><h1>시연 날</h1>
<p class="scene">엄마가 멈췄던 첫 화면을 고친 카드콕. 하나는 설명 대신 노트북을 건넸다.</p>
{talk("h","사장님, 오늘 올릴 카드뉴스 직접 만들어 보시겠어요?")}
<div class="pro">사장님은 한 번도 멈추지 않고 카드뉴스 5장을 저장했다. 회의실에 박수가 나왔다.</div>{nav("w8c","epi2")}</div>''')
screens.append(f'''<div class="s" id="epi2"><span class="wk">에필로그</span><h1>6개월 뒤</h1>
<p class="scene">새로 온 신입이 하나를 붙잡았다.</p>
<div class="t h"><div class="who" style="background:#555;color:#fff">신입</div><div class="b">선배, UI랑 UX요… 솔직히 같은 말 아니에요?</div></div>
{talk("h","카페 가봤죠?")}
<div class="key">받았던 질문에<br>이제 내가 답한다</div>
<p class="cap">— 끝 —<br>다음 시즌: 하나, 사용자 인터뷰에 도전하다</p>{nav("epi", None)}</div>''')

doc = f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(screens)}</body></html>'
open("story_mobile.html", "w", encoding="utf-8").write(doc)

js = f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:{W},height:{H}}}}});
await p.goto('file://{os.path.abspath("story_mobile.html")}');await p.evaluate(()=>document.fonts.ready);
const bad=await p.evaluate(()=>[...document.querySelectorAll('.s')].filter(s=>{{const nav=s.querySelector('.home');const limit=nav?nav.offsetTop:s.clientHeight;
return [...s.children].some(ch=>ch!==nav&&ch.offsetTop+ch.offsetHeight>limit-8);}}).map(s=>s.id));
if(bad.length){{console.error('넘침/버튼 겹침 화면: '+bad.join(', '));process.exit(1);}}
await p.pdf({{path:'UIUX_8주_스토리_모바일.pdf',width:'{W}px',height:'{H}px',printBackground:true}});await b.close();console.log('화면 수 '+(await 0||'')+'OK');}})();"""
subprocess.run(["node", "-e", js], check=True)
print(f"screens={len(screens)}")
