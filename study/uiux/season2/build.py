"""시즌2 '말로 만드는 사람' 4주 20일 과정 — 샘플 1주차(5일) 모바일 PDF 생성기.
사용: python3 build.py  → 말로만드는사람_1주차_샘플.pdf
화면이 넘치거나 하단 버튼과 겹치면 실패하고 화면 id를 알려준다.
"""
import subprocess, os
W, H = 390, 844

TAG = {  # 지식 유형별 색 (흰 글자 대비 4.5:1 이상, tools/uiux_audit.py로 점검)
 "기본": "#2b59c3", "배경": "#6a3fb5", "학습": "#1f7a4d", "실전": "#b5401f", "참고": "#4a4a4a"}

def talk(who, txt):
    name = {"h": "하나", "y": "서윤"}[who]
    return f'<div class="t {who}"><div class="who">{name}</div><div class="b">{txt}</div></div>'

def tbl(head, rows, cls=""):
    th = "".join(f"<th>{h}</th>" for h in head)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<table class="{cls}"><tr>{th}</tr>{tr}</table>'

PHONE = '''<svg width="342" height="300" font-family="NanumGothic" font-size="13">
<rect x="10" y="4" width="150" height="290" rx="18" fill="#fff" stroke="#555" stroke-width="2"/>
<rect x="20" y="20" width="130" height="26" rx="4" fill="#dfe6f7"/>
<rect x="20" y="54" width="130" height="20" rx="10" fill="#eee"/>
<g fill="#fff" stroke="#bbb"><rect x="20" y="82" width="130" height="44" rx="6"/><rect x="20" y="132" width="130" height="44" rx="6"/><rect x="20" y="182" width="130" height="30" rx="6"/></g>
<rect x="20" y="222" width="130" height="28" rx="7" fill="#2b59c3"/>
<rect x="11" y="258" width="148" height="34" fill="#f2f3f6"/><g fill="#999"><circle cx="45" cy="275" r="6"/><circle cx="85" cy="275" r="6"/><circle cx="125" cy="275" r="6"/></g>
<g stroke="#b5401f" stroke-width="1.5"><line x1="152" y1="33" x2="190" y2="33"/><line x1="152" y1="64" x2="190" y2="64"/><line x1="152" y1="128" x2="190" y2="128"/><line x1="152" y1="236" x2="190" y2="236"/><line x1="160" y1="275" x2="190" y2="275"/></g>
<g fill="#1a1a1a"><text x="196" y="37">① 상단 앱바</text><text x="196" y="68">② 검색창</text><text x="196" y="132">③ 카드 리스트</text><text x="196" y="240">④ 하단 고정 CTA</text><text x="196" y="279">⑤ 하단 탭바</text></g></svg>'''

DAYS = [
dict(n=1, tag="기본", title="화면에도 이름이 있다",
 screens=[
  ("장면", '''<p class="scene">서윤이 AI에게 입력했다. “맨 위에 그 줄이랑, 아래 둥둥 떠 있는 버튼 좀 고쳐줘.” AI는 엉뚱한 곳을 바꿨다.</p>'''
   + talk("y","분명히 말했는데 왜 딴 데를 고치죠?")
   + talk("h","AI한테 화면은 <b>부품 이름의 묶음</b>이야. 이름을 모르면 멀리서 손가락으로 가리키는 거랑 같아.")
   + talk("y","부품에도 이름이 있어요?")
   + talk("h","그럼. 오늘 딱 12개만 외우자. 지시의 정확도가 바로 달라져.")),
  ("핵심", '<div class="key">부품 이름을 알면<br>지시가 정확해진다</div>' + PHONE),
  ("부품 사전 ①", tbl(["이름","무엇","언제 쓰나"],[
   ["앱바","화면 맨 위 제목 줄","현재 위치·뒤로가기"],
   ["탭바","맨 아래 아이콘 메뉴","주요 메뉴 3~5개 이동"],
   ["카드","정보를 담은 상자","상품·글 하나 단위"],
   ["리스트","같은 형식의 줄 나열","목록·검색 결과"],
   ["칩","작은 알약 모양 버튼","필터·태그 선택"],
   ["CTA","가장 중요한 행동 버튼","구매·저장·시작"]])),
  ("부품 사전 ②", tbl(["이름","무엇","언제 쓰나"],[
   ["바텀시트","아래서 올라오는 판","옵션 고르기·상세"],
   ["모달","화면 가운데 뜨는 창","꼭 확인할 때(삭제 등)"],
   ["토스트","잠깐 떴다 사라지는 알림","“저장됐어요”"],
   ["FAB","떠 있는 둥근 버튼","대표 행동 1개"],
   ["빈 상태","내용이 없을 때 화면","첫 사용·검색 결과 0"],
   ["스켈레톤","로딩 중 회색 자리표시","불러오는 동안"]])
   + '<p class="note">이름은 플랫폼마다 조금 달라요. 예: 토스트 = Material의 스낵바, 탭바 = 하단 내비게이션.</p>'),
  ("실전", '<div class="box bad"><b>✕ 가리키기</b><br>“위에 그 줄이랑 아래 버튼 좀 고쳐줘”</div>'
   '<div class="box good"><b>○ 이름 부르기</b><br>“<u>상단 앱바</u> 제목을 ‘단가 비교’로 바꾸고, <u>FAB</u>은 없애고 <u>하단 고정 CTA</u> ‘최저가 보기’ 하나만 남겨줘. <u>탭바</u>는 그대로.”</div>'
   '<p class="note">마지막 “그대로”가 중요해요. <b>바꾸지 않을 것</b>을 말해야 AI가 다른 곳을 건드리지 않아요.</p>'),
 ],
 mission="자주 쓰는 앱 캡처 1장에 오늘 배운 부품 이름 5개 붙이기",
 quiz=("“저장됐어요”처럼 잠깐 떴다 사라지는 알림의 이름은?", "토스트 (Material에서는 스낵바)"),
 next="이름을 알았다. 그런데 왜 어떤 버튼은 눈에 띄고, 어떤 건 안 보일까?"),

dict(n=2, tag="배경", title="눈은 규칙대로 움직인다",
 screens=[
  ("장면", '''<p class="scene">단가콕 결과 화면. 가장 싼 제품을 강조했는데, 테스트한 친구는 위쪽 배너만 보고 “어디가 제일 싸?”라고 물었다.</p>'''
   + talk("y","최저가에 빨간 글씨까지 넣었는데요…")
   + talk("h","눈은 네 의도가 아니라 <b>규칙</b>을 따라가. 크기, 대비, 위치, 여백. 이 넷이 시선 순서를 정해.")
   + talk("h","배너가 더 크고 더 위에 있었지? 그럼 눈은 거기 먼저 가.")),
  ("핵심", '<div class="key">시선 순서 =<br>크기 · 대비 · 위치 · 여백</div>'
   + tbl(["도구","원리","지시하는 말"],[
    ["크기","클수록 먼저 봄","“가격 28px, 이름 16px”"],
    ["대비","튀는 것 먼저","“주요 버튼만 채움, 나머진 테두리”"],
    ["위치","위·왼쪽부터 훑음","“핵심 숫자를 카드 왼쪽 위에”"],
    ["여백","둘레가 비면 돋보임","“1위 카드 위아래 24px”"]])),
  ("묶음의 원리", '<p>사람은 화면을 낱개가 아니라 <b>묶음</b>으로 봐요. 게슈탈트 원리 중 실전에 쓰는 3가지:</p>'
   '<div class="box"><b>근접</b> · 가까이 있으면 한 그룹<br><span class="say">→ “관련 항목 간 8px, 그룹 간 24px”</span></div>'
   '<div class="box"><b>유사</b> · 모양·색이 같으면 같은 종류<br><span class="say">→ “필터 칩은 모두 같은 모양”</span></div>'
   '<div class="box"><b>공통 영역</b> · 같은 상자 안이면 한 그룹<br><span class="say">→ “가격·수량·단가를 한 카드 안에”</span></div>'),
  ("훑어보기", '<p>사람은 화면 글을 다 읽지 않고 <b>훑어요</b>. 닐슨 노먼 그룹(NN/g)의 2006년 시선 추적 연구에서 글 위주 화면을 F자 모양으로 훑는 패턴이 관찰됐어요.</p>'
   '<div class="box"><b>지시로 바꾸면</b><br>· 각 줄의 <b>첫 단어</b>에 핵심을 둔다<br>· 숫자·키워드는 왼쪽에<br>· 긴 문단 대신 짧은 줄과 소제목</div>'
   '<p class="note">반대 근거: F자는 글이 많은 화면에서 나온 결과예요. 이미지·카드 위주 화면에서는 다른 패턴이 나와요. 원리로 쓰되 정답으로 쓰진 마세요.</p>'),
  ("실전", '<div class="box bad"><b>✕ 형용사</b><br>“최저가를 눈에 띄게 해줘”</div>'
   '<div class="box good"><b>○ 4도구로</b><br>“1위 카드만 연초록 배경에 ‘최저 단가’ 칩을 넣어줘. 장당 단가는 28px 굵게 카드 왼쪽 위에. 나머지 카드는 흰 배경, 단가 18px. 상단 배너는 없애줘.”</div>'
   '<p class="note">크기(28px)·대비(연초록)·위치(왼쪽 위)·여백(배너 제거)을 모두 썼어요.</p>'),
 ],
 mission="앱 화면 하나에서 가장 먼저 눈 간 곳이 4도구 중 무엇 때문인지 적기",
 quiz=("버튼 두 개 중 하나만 강조하려면 4도구 중 무엇을 가장 먼저 쓸까?", "대비 (주요 버튼만 색을 채우고 나머지는 테두리나 글자 버튼으로)"),
 next="원리를 알았다. 그럼 남이 잘 만든 화면에서는 어떻게 배울까?"),

dict(n=3, tag="학습", title="잘 만든 화면을 해부하는 법",
 screens=[
  ("장면", '''<p class="scene">서윤은 매일 인기 앱을 구경했다. 그런데 남는 말은 “예쁘다”뿐이었다.</p>'''
   + talk("y","많이 보면 감이 생길 줄 알았어요.")
   + talk("h","구경은 감상이고 <b>해부</b>는 공부야. 볼 때마다 질문 5개만 던져. 그 답이 그대로 지시문이 돼.")),
  ("핵심", '<div class="key">구경은 “예쁘다”<br>해부는 “왜?”</div>'
   '<ol class="steps"><li><b>목적</b> · 이 화면은 무엇을 하라고 있나? (한 문장)</li>'
   '<li><b>주인공 행동</b> · 가장 많이 누를 것 1개는?</li>'
   '<li><b>위계</b> · 눈이 가는 순서 1·2·3은?</li>'
   '<li><b>묶음</b> · 몇 개 그룹으로 나뉘나?</li>'
   '<li><b>뺀 것</b> · 있을 법한데 없는 것은?</li></ol>'),
  ("해부 예시", '<p class="cap">쇼핑앱 검색 결과 화면을 해부했다면</p>'
   + tbl(["질문","답"],[
    ["목적","같은 상품 중 원하는 조건의 것을 고르기"],
    ["주인공 행동","상품 카드 누르기"],
    ["위계","① 가격 ② 상품명 ③ 배송·리뷰 수"],
    ["묶음","검색창 / 필터 칩 줄 / 카드 리스트"],
    ["뺀 것","상세 설명, 긴 리뷰 본문"]])
   + '<p class="note">⑤ “뺀 것”이 제일 많이 배우는 질문이에요. 잘 만든 화면은 <b>안 넣은 것</b>으로 결정돼요.</p>'),
  ("해부 → 지시문", '<p>해부 노트는 그대로 AI 지시문이 돼요.</p>'
   '<div class="tpl">[목적] 같은 상품 중 장당 단가가 가장 싼 것 찾기<br>[주인공 행동] 상품 카드 탭 → 구매처 이동<br>[위계] ① 장당 단가 ② 상품명 ③ 총액·수량<br>[묶음] 검색창 / 필터 칩(묶음·단품) / 카드 리스트<br>[넣지 말 것] 상세 설명, 리뷰 본문, 배너</div>'
   '<p class="note">참고 화면을 모으려면 실제 앱 화면을 모아 둔 사이트(예: Mobbin)를 쓰면 좋아요. 화면을 베끼지 말고 <b>해부 노트</b>만 가져오세요.</p>'),
 ],
 mission="좋아하는 앱 화면 1개를 해부 5질문으로 노트 쓰기 (각 한 줄)",
 quiz=("해부 5질문 중 가장 먼저 묻는 것은?", "목적. 목적을 알아야 주인공 행동과 위계를 판단할 수 있어요."),
 next="해부할 줄 안다. 이제 내 화면을 말로 설계할 차례다."),

dict(n=4, tag="실전", title="숫자로 말하면 AI가 알아듣는다",
 screens=[
  ("장면", '''<p class="scene">서윤은 “깔끔하게, 여백 넉넉하게”라고 지시했다. AI는 물어볼 때마다 다른 화면을 내놨다.</p>'''
   + talk("y","같은 말을 했는데 매번 달라요.")
   + talk("h","“깔끔하게”는 사람마다, AI마다 뜻이 달라. <b>형용사 대신 숫자·부품 이름·우선순위</b>로 말해.")),
  ("핵심", '<div class="key">형용사 ✕<br>숫자 · 부품 · 우선순위 ○</div>'
   + tbl(["형용사","숫자로 바꾸면"],[
    ["여백 넉넉히","관련 항목 간 8px, 그룹 간 24px"],
    ["제목 크게","제목 24px / 본문 16px / 보조 13px"],
    ["버튼 누르기 쉽게","버튼 높이 48px 이상, 화면 폭 가득"],
    ["깔끔하게","강조색 1개, 글자 크기 3단계만"],
    ["눈에 띄게","이 화면의 주요 버튼은 이것 1개"]])
   + '<p class="note">여백을 8의 배수로 맞추는 방식은 Material 디자인의 4·8dp 격자에서 널리 쓰여요.</p>'),
  ("지시서 구조", '<p class="cap">위에서 아래로, 부품 이름 + 역할 + 숫자</p>'
   '<div class="tpl">[화면] 단가 비교 결과 · 모바일 390px<br>[목적] 장당 단가 최저 제품을 3초 안에 찾기<br>[위→아래]<br>1. 상단 앱바: 제목 ‘비교 결과’, 왼쪽 뒤로가기<br>2. 필터 칩: 전체·묶음·단품 (가로 스크롤)<br>3. 카드 리스트: 장당 단가 낮은 순<br>&nbsp;- 1위 카드만 연초록 배경 + ‘최저 단가’ 칩<br>&nbsp;- 단가 28px 굵게 / 상품명 16px / 총액·수량 13px 회색<br>4. 하단 고정 CTA: ‘구매처 보기’ 높이 48px, 강조색<br>[규칙] 여백 8의 배수 · 강조색 1개 · 배너 없음</div>'),
  ("고치는 지시", '<p>결과를 받은 뒤가 진짜 실력이에요. 수정 지시 3원칙:</p>'
   '<div class="box"><b>① 틀린 곳만</b> · 전체를 다시 시키지 않는다</div>'
   '<div class="box"><b>② 부품 이름으로</b> · “2번 칩 줄”처럼 지시서 번호도 좋다</div>'
   '<div class="box"><b>③ 유지할 것 명시</b> · “나머지는 그대로”</div>'
   '<div class="box good"><b>예시</b><br>“3번 카드 리스트에서 1위 카드만 강조돼야 하는데 모든 카드에 칩이 붙었어. 1위 카드에만 남겨줘. 나머지는 그대로.”</div>'),
 ],
 mission="내 앱(또는 만들고 싶은 앱) 화면 1개를 지시서 구조로 써보기",
 quiz=("“여백 넉넉하게”를 숫자로 바꾸면?", "예: 관련 항목 간 8px, 그룹 간 24px (8의 배수)"),
 next="숫자는 어디서 왔을까? 지시할 때 펼쳐 볼 기준표 한 장."),

dict(n=5, tag="참고", title="지시할 때 펼쳐 볼 한 장",
 screens=[
  ("장면", '''<p class="scene">서윤은 지시서를 쓸 때마다 숫자를 다시 검색했다. 하나가 카드 한 장을 건넸다.</p>'''
   + talk("h","외울 필요 없어. 전문가도 <b>펼쳐 보고</b> 써. 대신 숫자가 <b>어디서 왔는지</b>는 알아 둬. 그래야 AI가 틀렸을 때 잡아내.")),
  ("기준값 표", tbl(["항목","기준","출처"],[
    ["글자 대비","본문 4.5:1 이상<br>큰 글자 3:1 이상","WCAG 2.x"],
    ["누르는 영역","44×44pt","Apple HIG"],
    ["","48×48dp","Material"],
    ["","최소 24×24px","WCAG 2.2"],
    ["본문 크기","17pt (iOS 기본)","Apple HIG"],
    ["","16sp (Body Large)","Material 3"],
    ["여백 단위","4·8 배수 격자","Material"]], "ref")
   + '<p class="note">“주요 버튼은 한 화면에 1개”는 공식 수치가 아니라 널리 쓰이는 관행이에요.</p>'),
  ("UX 법칙 4", '<div class="box"><b>피츠의 법칙</b> · 크고 가까울수록 누르기 쉽다<br><span class="say">→ 주요 버튼은 크게, 엄지 닿는 아래쪽</span></div>'
   '<div class="box"><b>힉의 법칙</b> · 선택지가 많을수록 결정이 느려진다<br><span class="say">→ 필터·메뉴 개수를 줄인다</span></div>'
   '<div class="box"><b>제이콥의 법칙</b> · 사람은 다른 앱에서 익힌 방식을 기대한다<br><span class="say">→ 익숙한 위치·모양을 쓴다</span></div>'
   '<div class="box"><b>미적 사용성 효과</b> · 보기 좋으면 쓰기 쉽다고 느낀다<br><span class="say">→ 테스트 때 “예쁘다”에 속지 않는다</span></div>'),
  ("더 볼 곳", tbl(["자료","언제 보나"],[
    ["Apple HIG","iOS 앱·미니앱 기준"],
    ["Material 3","안드로이드·웹 부품 이름과 수치"],
    ["WCAG 2.2","대비·크기 접근성 기준"],
    ["NN/g 10가지 휴리스틱","화면 점검 체크리스트"],
    ["Laws of UX","UX 법칙 모음"],
    ["Refactoring UI (책)","개발자·비디자이너용 화면 개선"],
    ["Mobbin","실제 앱 화면 모음"]])),
  ("1주차 복습", '<p>답을 보기 전에 먼저 떠올려 보세요. 떠올리는 과정이 기억을 굳혀요.</p>'
   '<div class="box">Q1. 아래서 올라오는 옵션 판의 이름은?</div>'
   '<div class="box">Q2. 시선 순서를 정하는 4도구는?</div>'
   '<div class="box">Q3. 해부 5질문 중 가장 많이 배우는 질문은?</div>'
   '<div class="box">Q4. 수정 지시 3원칙은?</div>'
   '<p class="ans">정답 · Q1 바텀시트 · Q2 크기·대비·위치·여백 · Q3 뺀 것 · Q4 틀린 곳만, 부품 이름으로, 유지할 것 명시</p>'),
 ],
 mission="기준값 표를 휴대폰에 캡처해 두고, 4일차 지시서의 숫자를 표와 맞춰보기",
 quiz=("WCAG 기준 본문 글자의 최소 대비는?", "4.5:1 (큰 글자는 3:1)"),
 next="2주차: 화면이 아니라 흐름을 본다. 서윤의 첫 사용자가 결제 직전에 나갔다."),
]

# ── 5일차 개정판: '학습 가속 모드' 레퍼런스 반영 (핵심 지식 순서·단계별 과제·반복 방법·실력 점검 기준) ──
DAYS[4] = dict(n=5, tag="참고", title="1주차 점검의 날",
 screens=[
  ("장면", '<p class="scene">1주차 마지막 날. 서윤이 노트를 넘기며 한숨을 쉬었다.</p>'
   + talk("y","5일 공부했는데 늘긴 한 건지 모르겠어요. 숫자도 매번 다시 찾고요.")
   + talk("h","그래서 오늘은 새로 배우지 않아. <b>펼쳐 볼 기준표</b>, <b>실력 재는 점검표</b>, <b>다시 볼 날짜</b>. 이 세 장이면 혼자서도 늘어.")),
  ("기준값 표", tbl(["항목","기준","출처"],[
    ["글자 대비","본문 4.5:1 이상<br>큰 글자 3:1 이상","WCAG 2.x"],
    ["누르는 영역","44×44pt","Apple HIG"],
    ["","48×48dp","Material"],
    ["","최소 24×24px","WCAG 2.2"],
    ["본문 크기","17pt (iOS 기본)","Apple HIG"],
    ["","16sp (Body Large)","Material 3"],
    ["여백 단위","4·8 배수 격자","Material"]], "ref")
   + '<p class="note">외우지 말고 캡처해 두세요. 대신 <b>출처</b>는 기억하세요. AI가 엉뚱한 숫자를 쓰면 잡아낼 수 있어요.<br>“주요 버튼 1개”는 공식 수치가 아니라 관행이에요.</p>'),
  ("실력 점검 기준", '<p class="cap">내 지시문은 몇 단계일까?</p>'
   + tbl(["단계","지시문 모습","예"],[
    ["Lv1","가리키기·형용사","“위에 그거 예쁘게”"],
    ["Lv2","부품 이름","“앱바 제목 바꿔줘”"],
    ["Lv3","+ 숫자·위계","“단가 28px, 주요 버튼은 CTA 하나”"],
    ["Lv4","+ 목적·상태·유지 조건","“최저가 3초 안에 찾기가 목적. 결과 없으면 안내문. 탭바는 그대로”"]])
   + '<div class="box good"><b>1주차 목표: Lv3</b> · 다음 쪽 점검표 5개 중 4개 이상</div>'),
  ("점검표", '<p class="cap">내가 쓴 지시문 하나를 놓고 체크하세요</p>'
   '<div class="box">☐ ① 화면 <b>목적</b>이 한 문장으로 있다</div>'
   '<div class="box">☐ ② <b>부품 이름</b>이 3개 이상 있다</div>'
   '<div class="box">☐ ③ <b>숫자</b>(크기·여백·높이)가 3개 이상 있다</div>'
   '<div class="box">☐ ④ <b>주요 버튼</b>을 1개로 정했다</div>'
   '<div class="box">☐ ⑤ <b>바꾸지 말 것</b>을 적었다 (“나머지는 그대로”)</div>'
   '<p class="note"><b>4~5개</b> Lv3 통과 · <b>2~3개</b> D4 다시 보기 · <b>0~1개</b> D1부터 복습<br>매주 같은 표로 점수를 기록해 늘었는지 비교해요.</p>'),
  ("단계별 실전 과제", '<p class="cap">같은 실력도 3단계로 올려야 내 것이 돼요</p>'
   '<div class="box"><b>① 따라 쓰기</b> · 오늘 3분<br>D4 지시서를 그대로 AI에 넣고 결과 캡처</div>'
   '<div class="box"><b>② 바꿔 쓰기</b> · 주말 선택 5분<br>같은 구조로 <b>다른 화면</b>(단가콕 상세 화면) 지시서 쓰기</div>'
   '<div class="box"><b>③ 처음부터</b> · 주말 선택 10분<br>내 앱 화면 하나를 빈 종이에서 쓰고 점검표로 채점</div>'
   '<p class="note">①만 해도 오늘 할 일은 끝이에요. ②③은 하루 10분을 넘기지 않게 주말에 하나씩만.</p>'),
  ("반복 학습", '<p>읽기만 하면 금방 잊어요. <b>떠올리기</b>와 <b>간격 두고 다시 보기</b>를 같이 써요.</p>'
   + tbl(["언제","무엇을"],[
    ["오늘 D5","아래 4문제를 답 보기 전에 떠올리기"],
    ["D7","틀린 문제만 다시"],
    ["D12","점검표로 새 지시문 채점"],
    ["D20","D4 지시서를 다시 써서 오늘 것과 비교"]])
   + '<div class="box" style="font-size:15.5px">Q1 아래서 올라오는 옵션 판은?<br>Q2 시선 순서 4도구는?<br>Q3 해부 질문 중 가장 많이 배우는 것은?<br>Q4 수정 지시 3원칙은?</div>'
   '<p class="note">머릿속으로 답한 뒤 <b>다음 화면</b>에서 정답을 확인하세요.</p>'),
 ],
 pre='<div class="yday"><b>복습 정답</b> · Q1 바텀시트 · Q2 크기·대비·위치·여백 · Q3 뺀 것 · Q4 틀린 곳만, 부품 이름으로, 유지할 것 명시</div>',
 mission="오늘 쓴 지시문(또는 D4 지시서)을 점검표로 채점하고 점수 적기 (예: 1주차 3/5)",
 quiz=("점검표 5개 중 AI가 다른 곳을 건드리지 않게 막는 항목은?", "⑤ 바꾸지 말 것 적기 (“나머지는 그대로”)"),
 next="2주차: 화면이 아니라 흐름을 본다. 서윤의 첫 사용자가 결제 직전에 나갔다.")

MAP = [
 ("1주","보는 눈 · 화면 해부",["화면 부품 이름","시선의 원리","화면 해부법","숫자로 지시하기","기준값 표"]),
 ("2주","흐름의 눈 · UX",["흐름·이탈 용어","인지 부하·멘탈 모델","경쟁 앱 흐름 분석","상태·피드백 지시서","UX 문구 사전"]),
 ("3주","기준의 눈 · 플랫폼",["반응형·미니앱 용어","접근성은 왜 필요한가","디자인 시스템 읽기","내 서비스 토큰 지시","플랫폼별 체크리스트"]),
 ("4주","지시의 기술 · AI 실전",["화면 명세 용어","AI가 틀리는 패턴","결과 검수법","단가콕 3회 반복 실습","내 요청서 템플릿"]),
]

CSS = f"""
@page {{ size:{W}px {H}px; margin:0; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; font-family:'NanumGothic',sans-serif; font-size:17px; line-height:1.6; color:#1a1a1a; word-break:keep-all; overflow-wrap:break-word; }}
.s {{ width:{W}px; height:{H}px; padding:24px 22px; page-break-after:always; overflow:hidden; position:relative; }}
.s:last-child {{ page-break-after:auto; }}
.top {{ display:flex; align-items:center; gap:6px; font-size:14px; color:#555; margin-bottom:6px; }}
.tag {{ color:#fff; font-weight:bold; padding:3px 10px; border-radius:12px; font-size:14px; }}
.day {{ background:#1a1a1a; color:#fff; padding:3px 10px; border-radius:12px; font-size:14px; font-weight:bold; }}
.top .r {{ margin-left:auto; }}
h1 {{ font-family:'NanumSquareRound','NanumGothic'; font-size:25px; line-height:1.3; margin:8px 0 12px; }}
h2 {{ font-size:20px; margin:4px 0 12px; }}
.scene {{ color:#555; margin:0 0 14px; }}
.t {{ display:flex; gap:10px; margin:10px 0; align-items:flex-start; }}
.who {{ flex:0 0 44px; height:44px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:14px; font-weight:bold; }}
.h .who {{ background:#f5b52e; color:#1a1a1a; }} .t.y .who {{ background:#1f7a4d; color:#fff; }}
.b {{ background:#f2f3f6; border-radius:14px; padding:9px 13px; flex:1; }}
.t.h .b {{ background:#fff4d6; }}
.key {{ border:3px solid #1a1a1a; border-radius:16px; padding:16px 10px; font-size:22px; font-weight:bold; text-align:center; line-height:1.45; margin:6px 0 16px; }}
.box {{ border:2px solid #c8c8c8; border-radius:12px; padding:10px 13px; margin:9px 0; }}
.box.good {{ border-color:#1f7a4d; background:#f1f8f4; }} .box.bad {{ border-color:#b5401f; background:#fdf3f0; }}
.say {{ color:#1f5a3a; font-weight:bold; font-size:15.5px; }}
.note {{ font-size:15px; color:#4a4a4a; background:#f2f3f6; border-radius:10px; padding:10px 12px; margin-top:12px; }}
.cap {{ color:#555; font-size:15px; margin:0 0 8px; }}
table {{ width:100%; border-collapse:collapse; font-size:15px; line-height:1.45; }}
th {{ background:#1a1a1a; color:#fff; text-align:left; padding:7px 8px; font-size:14px; }}
td {{ border-bottom:1px solid #ddd; padding:8px; vertical-align:top; }}
td:first-child {{ font-weight:bold; white-space:nowrap; }}
table.ref td:last-child {{ color:#4a4a4a; font-size:14px; white-space:nowrap; }}
.steps {{ padding-left:22px; margin:0; }} .steps li {{ margin:9px 0; }}
.tpl {{ background:#f5f6f8; border-left:5px solid #2b59c3; border-radius:8px; padding:12px; font-size:14.5px; line-height:1.65; }}
.mission {{ background:#fff4d6; border-left:6px solid #c98a00; border-radius:8px; padding:14px; }}
.mission .tt, .quiz .tt {{ display:block; font-weight:bold; margin-bottom:4px; color:#7a4a00; font-size:15px; }}
.quiz {{ border:2px dashed #2b59c3; border-radius:12px; padding:14px; margin-top:14px; }}
.quiz .tt {{ color:#2b59c3; }}
.ans {{ font-size:15px; color:#4a4a4a; margin-top:10px; }}
.prog {{ margin-top:18px; font-size:14px; color:#555; }}
.bar {{ height:10px; background:#e6e6e6; border-radius:5px; overflow:hidden; margin-top:5px; }}
.bar i {{ display:block; height:100%; background:#1f7a4d; }}
.next {{ margin-top:16px; padding:14px; border-radius:12px; background:#2b59c3; color:#fff; font-weight:bold; }}
.next small {{ display:block; font-weight:normal; font-size:14px; }}
.yday {{ font-size:15px; background:#eef2fb; border-radius:10px; padding:10px 12px; margin-bottom:12px; }}
.home {{ position:absolute; bottom:10px; left:22px; right:22px; display:flex; justify-content:space-between; font-size:15px; }}
.home a {{ color:#2b59c3; text-decoration:none; padding:14px 8px; min-width:64px; display:inline-block; text-align:center; }}
.cover {{ display:flex; flex-direction:column; justify-content:center; }}
.cover h1 {{ font-size:31px; }}
.pro {{ background:#f2f3f6; border-radius:14px; padding:14px; margin:14px 0; }}
.cta {{ display:block; text-align:center; background:#2b59c3; color:#fff; text-decoration:none; font-weight:bold; padding:15px; border-radius:12px; margin-top:10px; }}
.legend span {{ display:inline-block; color:#fff; font-size:13px; font-weight:bold; padding:2px 8px; border-radius:10px; margin:2px 1px; }}
.map {{ font-size:13px; line-height:1.35; }}
.map .wk {{ font-weight:bold; margin:9px 0 4px; font-size:15px; }}
.map .cells {{ display:flex; gap:3px; }}
.map .cells a, .map .cells div {{ flex:1; border-radius:6px; padding:5px 3px; color:#fff; text-decoration:none; text-align:center; min-height:58px; display:flex; align-items:center; justify-content:center; }}
.map .cells .off {{ background:#f2f3f6 !important; color:#1a1a1a; border:2px solid; }}
.toc a {{ display:flex; align-items:center; gap:10px; color:#1a1a1a; text-decoration:none; border-bottom:1px solid #ddd; min-height:58px; padding:6px 0; }}
.toc em {{ flex:1; font-style:normal; }} .toc i {{ color:#2b59c3; font-style:normal; }}
.how li {{ margin:8px 0; }}
"""

def nav(prev_id, next_id):
    l = f'<a href="#{prev_id}">‹ 이전</a>' if prev_id else '<span style="min-width:64px"></span>'
    r = f'<a href="#{next_id}">다음 ›</a>' if next_id else '<span style="min-width:64px"></span>'
    return f'<div class="home">{l}<a href="#toc">목차</a>{r}</div>'

def tagspan(t): return f'<span class="tag" style="background:{TAG[t]}">{t}지식</span>'

S = []  # (id, html)
S.append(("cover", f'''<div class="s cover" id="cover"><div class="legend">{"".join(f'<span style="background:{c}">{t}</span>' for t,c in TAG.items())}</div>
<h1>말로 만드는 사람</h1>
<p class="scene">UI/UX 스토리 시즌 2 · 4주 20일 · 하루 10분<br>AI에게 화면을 말로 정확히 지시하는 법</p>
<div class="pro"><b>지난 시즌 주인공 하나는 이제 선배 디자이너가 됐다.</b><br><br>새 주인공 <b>서윤</b>은 혼자 사업하는 1인 운영자. 코딩도 디자인도 모르지만, AI로 장당 단가 비교 미니앱 <b>‘단가콕’</b>을 만들고 있다.<br><br>문제는 하나. AI가 만든 화면이 늘 <b>어딘가 어색하다.</b></div>
<a class="cta" href="#how">시작하기</a></div>'''))
S.append(("how", f'''<div class="s" id="how"><h1>이렇게 공부해요</h1>
<div class="box"><b>하루 10분, 화면 5~6장</b><ol class="how" style="padding-left:20px;margin:6px 0 0">
<li>장면 · 서윤이 겪는 문제 (2분)</li><li>핵심 · 오늘의 개념 한 줄 (3분)</li><li>실전 · 나쁜 지시 → 좋은 지시 (3분)</li><li>미션·퀴즈 · 직접 해보기 (2분)</li></ol></div>
<div class="box"><b>요일마다 지식 종류가 정해져 있어요</b><br>{"<br>".join(f'{tagspan(t)} {d}' for t,d in [("기본","용어와 개념"),("배경","왜 그런가, 원리"),("학습","잘 만든 것에서 배우는 법"),("실전","AI에게 지시하기"),("참고","기준값과 자료 모음")])}</div>
<p class="note">퀴즈 정답은 <b>다음 날</b> 첫 화면에 있어요. 하루 지나서 떠올리면 더 오래 기억나요.</p>{nav("cover","map")}</div>'''))
cells = ""
for wi,(wk,theme,items) in enumerate(MAP):
    row = ""
    for di,(it,t) in enumerate(zip(items, TAG)):
        dn = wi*5+di+1
        inner = f'D{dn}<br>{it}'
        row += (f'<a href="#d{dn}" style="background:{TAG[t]}">{inner}</a>' if wi == 0
                else f'<div class="off" style="border-color:{TAG[t]}">{inner}</div>')
    cells += f'<div class="wk">{wk} · {theme}</div><div class="cells">{row}</div>'
S.append(("map", f'''<div class="s" id="map"><h1>20일 지도</h1><div class="legend">{"".join(f'<span style="background:{c}">{t}</span>' for t,c in TAG.items())}</div>
<div class="map">{cells}</div><p class="note">이 샘플에는 <b>1주차 5일</b>이 들어 있어요. 진한 칸을 누르면 해당 날로 이동해요.</p>{nav("how","toc")}</div>'''))
toc = "".join(f'<a href="#d{d["n"]}">{tagspan(d["tag"])}<em>D{d["n"]} · {d["title"]}</em><i>›</i></a>' for d in DAYS)
S.append(("toc", f'<div class="s" id="toc"><h1>1주차 목차</h1><p class="scene">보는 눈 · 화면을 해부하고 말로 옮기기</p><div class="toc">{toc}<a href="#why"><span class="tag" style="background:#1a1a1a">부록</span><em>이 자료의 설계 근거</em><i>›</i></a></div>{nav("map","d1")}</div>'))

for i, d in enumerate(DAYS):
    n = d["n"]; scr = d["screens"]; total = len(scr) + 1
    for j, (label, body) in enumerate(scr):
        sid = f"d{n}" if j == 0 else f"d{n}_{j}"
        top = f'<div class="top"><span class="day">D{n}</span>{tagspan(d["tag"])}<span class="r">{j+1}/{total} {label}</span></div>'
        head = f'<h1>{d["title"]}</h1>' if j == 0 else f'<h2>{label}</h2>'
        yd = ""
        if j == 0 and i > 0:
            q, a = DAYS[i-1]["quiz"]; yd = f'<div class="yday"><b>어제 퀴즈 정답</b> · {a}</div>'
        prev = (f"d{n}_{j-1}" if j > 1 else f"d{n}") if j > 0 else (f"d{n-1}_m" if i > 0 else "toc")
        nxt = f"d{n}_{j+1}" if j + 1 < len(scr) else f"d{n}_m"
        S.append((sid, f'<div class="s" id="{sid}">{top}{head}{yd}{body}{nav(prev, nxt)}</div>'))
    q, a = d["quiz"]; pct = round(n / 20 * 100)
    lastp = f"d{n}_{len(scr)-1}"
    nxt = f"d{n+1}" if i + 1 < len(DAYS) else "why"
    S.append((f"d{n}_m", f'''<div class="s" id="d{n}_m"><div class="top"><span class="day">D{n}</span>{tagspan(d["tag"])}<span class="r">{total}/{total} 미션</span></div><h2>오늘의 미션</h2>{d.get("pre","")}
<div class="mission"><span class="tt">3분 미션</span>{d["mission"]}</div>
<div class="quiz"><span class="tt">확인 퀴즈 · 정답은 내일</span>{q}</div>
<div class="prog">진행도 Day {n}/20<div class="bar"><i style="width:{pct}%"></i></div></div>
<div class="next"><small>다음 화</small>{d["next"]}</div>{nav(lastp, nxt)}</div>'''))

S.append(("why", '''<div class="s" id="why"><div class="top"><span class="day">부록</span></div><h2>이 자료의 설계 근거</h2>
<table><tr><th>설계</th><th>근거</th></tr>
<tr><td>폰 화면 크기</td><td>Claude 앱·휴대폰에서 확대 없이 읽기. 본문 17px = iOS 기본 본문 17pt</td></tr>
<tr><td>대비·버튼</td><td>모든 글자색 WCAG 4.5:1 이상, 버튼 높이 52px 이상 (자동 측정)</td></tr>
<tr><td>한 화면 한 개념</td><td>오늘 배운 4도구·묶음 원리를 자료에 직접 적용</td></tr>
<tr><td>매일 같은 순서</td><td>제이콥의 법칙: 익숙한 구조라 내용에만 집중</td></tr>
<tr><td>퀴즈 정답 다음 날</td><td>떠올리는 연습(인출 연습)이 다시 읽기보다 기억에 유리하다는 연구 (Roediger &amp; Karpicke, 2006)</td></tr>
<tr><td>스토리</td><td>같은 주인공·같은 앱으로 개념을 이어 붙여 맥락 기억</td></tr></table>
<p class="note">한계: 실제 학습자 테스트는 아직 안 했어요. 읽다가 멈춘 곳을 알려 주시면 그게 다음 수정 1순위예요.</p>''' + nav("d5_m", "laws") + '</div>'))

LAWS = '''<div class="s" id="laws"><div class="top"><span class="day">부록</span></div><h2>UX 법칙 4가지</h2>
<div class="box"><b>피츠의 법칙</b> · 크고 가까울수록 누르기 쉽다<br><span class="say">→ 주요 버튼은 크게, 엄지 닿는 아래쪽</span></div>
<div class="box"><b>힉의 법칙</b> · 선택지가 많을수록 결정이 느려진다<br><span class="say">→ 필터·메뉴 개수를 줄인다</span></div>
<div class="box"><b>제이콥의 법칙</b> · 사람은 다른 앱에서 익힌 방식을 기대한다<br><span class="say">→ 익숙한 위치·모양을 쓴다</span></div>
<div class="box"><b>미적 사용성 효과</b> · 보기 좋으면 쓰기 쉽다고 느낀다<br><span class="say">→ 테스트 때 “예쁘다”에 속지 않는다</span></div>''' + nav("why", "refnote") + '</div>'
REFNOTE = '''<div class="s" id="refnote"><div class="top"><span class="day">부록</span></div><h2>레퍼런스 반영 노트</h2>
<p class="cap">‘학습 가속 모드’ 카드뉴스(@nexusbooks)를 걸러서 반영했어요</p>
<div class="box good"><b>가져간 것</b><br>· 실력 점검 기준 → Lv1~4 단계 + 점검표 5개<br>· 단계별 실전 과제 → 따라 쓰기·바꿔 쓰기·처음부터<br>· 반복 학습 방법 → D7·D12·D20 다시 보기 일정<br>· 핵심 지식부터 → 이미 20일 지도에 반영돼 있음</div>
<div class="box bad"><b>버린 것</b><br>· “남들보다 빠르게” → 남이 아니라 <b>지난주의 나</b>와 비교<br>· 학습 계획을 AI에게 통째로 맡기기 → 이 과정이 이미 계획이라 중복</div>
<div class="box"><b>검증할 가설</b><br>점검표 점수가 오르면 AI에게 보내는 수정 요청 횟수가 줄어든다 → 매주 점수와 수정 횟수를 같이 기록</div>''' + nav("laws", "more") + '</div>'
MORE = '''<div class="s" id="more"><div class="top"><span class="day">부록</span></div><h2>더 볼 곳</h2>''' + tbl(["자료","언제 보나"],[
    ["Apple HIG","iOS 앱·미니앱 기준"],
    ["Material 3","안드로이드·웹 부품 이름과 수치"],
    ["WCAG 2.2","대비·크기 접근성 기준"],
    ["NN/g 10가지 휴리스틱","화면 점검 체크리스트"],
    ["Laws of UX","UX 법칙 모음"],
    ["Refactoring UI (책)","비디자이너용 화면 개선"],
    ["Mobbin","실제 앱 화면 모음"]]) + nav("refnote", None) + '</div>'
S += [("laws", LAWS), ("refnote", REFNOTE), ("more", MORE)]

import sys
ONLY5 = sys.argv[1:] == ["5"]
OUT = "말로만드는사람_5일차_샘플.pdf" if ONLY5 else "말로만드는사람_1주차_샘플.pdf"
if ONLY5:
    keep = [(i, h) for i, h in S if i.startswith("d5") or i in ("why", "laws", "refnote", "more")]
    items = [("d5", "D5 장면"), ("d5_1", "기준값 표"), ("d5_2", "실력 점검 기준"), ("d5_3", "점검표"),
             ("d5_4", "단계별 실전 과제"), ("d5_5", "반복 학습"), ("d5_m", "미션·퀴즈"),
             ("why", "부록 · 설계 근거"), ("laws", "부록 · UX 법칙 4가지"), ("refnote", "부록 · 레퍼런스 반영 노트"), ("more", "부록 · 더 볼 곳")]
    toc5 = "".join(f'<a href="#{i}"><em>{t}</em><i>›</i></a>' for i, t in items)
    cover5 = f'''<div class="s cover" id="cover"><div class="legend">{"".join(f'<span style="background:{c}">{t}</span>' for t,c in TAG.items())}</div>
<h1>말로 만드는 사람<br><span style="font-size:24px">5일차 · 1주차 점검의 날</span></h1>
<p class="scene">UI/UX 스토리 시즌 2 · 하루 10분<br>‘학습 가속 모드’ 레퍼런스를 걸러 반영한 개정판</p>
<div class="pro"><b>지난 4일 줄거리</b><br>1인 사업자 서윤은 AI로 미니앱 ‘단가콕’을 만든다. 선배 하나에게 부품 이름(D1), 시선 4도구(D2), 화면 해부(D3), 숫자로 지시하기(D4)를 배웠다.<br><br>오늘은 새로 배우지 않는다. <b>내 실력이 어디쯤인지 재는 날</b>이다.</div>
<a class="cta" href="#d5">5일차 시작하기</a></div>'''
    S = [("cover", cover5), ("toc", f'<div class="s" id="toc"><h1>5일차 목차</h1><div class="toc">{toc5}</div>{nav("cover","d5")}</div>')] + keep
    S = [(i, h.replace('href="#d4_m"', 'href="#toc"')) for i, h in S]

doc = f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(h for _,h in S)}</body></html>'
open("season2.html", "w", encoding="utf-8").write(doc)
ids = [i for i,_ in S]
js = f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:{W},height:{H}}}}});
await p.goto('file://{os.path.abspath("season2.html")}');await p.evaluate(()=>document.fonts.ready);
const r=await p.evaluate(()=>{{const bad=[];document.querySelectorAll('div.s').forEach(s=>{{if(!s.id)return;const nav=s.querySelector(':scope > .home');const limit=nav?nav.offsetTop:s.clientHeight;
[...s.children].forEach(ch=>{{if(ch!==nav&&ch.offsetTop+ch.offsetHeight>limit-6)bad.push(s.id);}});}});
const ids=new Set([...document.querySelectorAll('[id]')].map(e=>e.id));const broken=[...document.querySelectorAll('a[href^="#"]')].map(a=>a.getAttribute('href').slice(1)).filter(h=>!ids.has(h));
const taps=[...document.querySelectorAll('.home a,.toc a,.cta,.map a')].map(a=>a.getBoundingClientRect().height);
return {{bad:[...new Set(bad)],broken:[...new Set(broken)],minTap:Math.min(...taps),taps:taps.length}};}});
console.log(JSON.stringify(r));if(r.bad.length||r.broken.length)process.exit(1);
await p.pdf({{path:'{OUT}',width:'{W}px',height:'{H}px',printBackground:true}});await b.close();}})();"""
subprocess.run(["node", "-e", js], check=True)
print("screens", len(S))
