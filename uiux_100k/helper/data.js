// UI 이름 사전. 출처: 츄즈잇 UI 이름 자료(choosit.kr) + 강의 D1. 뜻은 짧게 다시 씀.
const DICT = [
 ['버튼', `토글 스위치|toggle switch|켜고 끄는 스위치. 설정 켜기·끄기
체크박스|checkbox|여러 개를 고를 때
라디오 버튼|radio button|하나만 고를 때
별점|star rating|별을 채워 점수 매기기
좋아요 버튼|like button|누르면 하트가 터지는 반응
전송 버튼|send button|누르면 체크 표시로 바뀌는 보내기
프로그레스 버튼|progress button|누르면 테두리 고리가 차오름
햄버거 메뉴|hamburger menu|세 줄 메뉴 버튼, 누르면 X로 바뀜
다크 모드 토글|dark mode toggle|해·달 그림으로 밝기 전환, 고른 모드 기억
기본 버튼|primary button|가장 중요한 동작 하나만 진하게
보조 버튼|secondary button|나머지 동작은 연하게
FAB|floating action button|화면 위에 떠 있는 둥근 대표 버튼`],
 ['로딩', `스켈레톤 로딩|skeleton loading|내용 자리에 회색 틀부터 보여 줌
스피너|spinner|빙글빙글 도는 로딩
프로그레스 바|progress bar|막대가 차오르며 진행률 표시
원형 프로그레스|progress ring|원이 차오르며 퍼센트 표시. 업로드에 좋음
점 로딩|dot loader|점 세 개가 통통 튀는 로딩
로딩 버튼|loading button|누르면 버튼 안에서 돌아감. 중복 클릭 방지
당겨서 새로고침|pull to refresh|아래로 당기면 새로고침
무한 스크롤|infinite scroll|내리면 계속 불러옴`],
 ['입력', `플로팅 라벨|floating label|입력하면 이름표가 위로 올라감
드롭다운|dropdown|눌러서 목록을 펼침
스테퍼|stepper|−/+로 숫자 조절. 수량 선택
레인지 슬라이더|range slider|손잡이로 값 조절
비밀번호 보기|password toggle|눈 아이콘으로 비밀번호 보이게
인증번호 입력|OTP input|칸마다 한 자리씩
태그 입력|tag input|쓰면 태그로 묶임
펼쳐지는 검색창|expanding search|돋보기를 누르면 검색창이 펼쳐짐
입력 오류 흔들기|input shake|틀리면 입력칸이 흔들림
실시간 검사|inline validation|치는 동안 형식 검사, 틀리면 빨간 테두리+안내
단계 나누기|multi-step form|긴 폼을 단계로, 진행 막대+‘1 / 3’
입력 마스크|input mask|숫자만 쳐도 010-1234-5678처럼 자동 구분
이메일 자동완성|email autocomplete|@를 치면 도메인 목록
글자 수 세기|character counter|‘4/12’ 표시, 넘으면 빨강
전체 동의|select all checkbox|약관 한 번에 체크, 필수·선택 구분
버튼 잠금|disabled submit button|필수 칸 다 채우기 전엔 회색 잠금
비밀번호 강도 막대|password strength meter|약함→보통→강함 막대+글자`],
 ['알림', `토스트|toast|잠깐 떴다 사라지는 알림. 저장 완료
스낵바|snackbar|토스트에 ‘되돌리기’ 같은 버튼이 붙은 것
모달|modal|화면 위에 뜨는 창. 꼭 확인·입력할 때
바텀 시트|bottom sheet|아래서 올라와 머무는 창. 모바일 선택지
툴팁|tooltip|올리면 설명 말풍선
알림 배지|notification badge|아이콘 위 빨간 숫자
성공 체크|success check|완료를 체크 그림으로
복사 버튼|copy to clipboard|누르면 ‘복사됨’ 표시
밀어서 삭제|swipe to delete|옆으로 밀면 지워짐
입력 중 표시|typing indicator|상대가 쓰는 중 점 세 개`],
 ['전환·배치', `탭 전환|tab switch|밑줄이 옆 탭으로 미끄러짐
세그먼트 컨트롤|segmented control|붙은 버튼 중 하나 고르기. 일/주/월
아코디언|accordion|눌러서 접고 펼침. FAQ
캐러셀|carousel|옆으로 넘기는 화면
그리드↔리스트|grid / list view|바둑판과 목록 전환
드래그 정렬|drag to reorder|끌어서 순서 바꾸기
카드 뒤집기|card flip|카드가 뒤집혀 뒷면을 보여 줌
숫자 카운트업|count up|숫자가 올라가며 나타남
벤토 그리드|bento grid|크기 다른 상자를 짜 맞춘 배치
알약 모양 탭|pill tabs|둥근 알약 모양 전환 단추`],
 ['앱 화면', `스플래시|splash screen|켤 때 1~2초 로고
온보딩|onboarding|소개 3장+건너뛰기
권한 요청|permission request|왜 필요한지 설명 후 허용/허용 안 함
로그인|login|아이디·비밀번호 또는 간편 로그인
회원가입|sign-up|단계별 입력+진행 막대
홈 피드|home feed|배너+분류 칩+카드+탭바
검색|search|최근·인기 검색어
목록|list view|필터 칩+줄 목록
상세|detail page|큰 사진+맨 아래 고정 버튼
알림함|notifications|안 읽은 건 파란 점
장바구니|cart|수량 −/+·합계
결제|checkout|배송·결제 수단 고르기
주문 완료|order confirmation|큰 체크+주문 번호
주문 내역|order history|날짜별 카드+상태
마이페이지|my page|프로필+쿠폰·포인트+메뉴
설정|settings|스위치 목록+로그아웃·탈퇴
로딩 화면|skeleton screen|회색 뼈대 화면
빈 화면|empty state|그림+문구+다음 할 일 버튼
오류 화면|error state|무슨 일인지 한 줄+다시 시도
오프라인|offline screen|연결 끊김 안내+다시 연결 버튼`],
 ['홈페이지 섹션', `공지 띠|announcement bar|맨 위 얇은 안내 줄
상단 메뉴|sticky navbar|스크롤해도 위에 붙어 있는 메뉴
히어로|hero section|첫 화면 큰 제목+버튼
로고 띠|logo cloud|고객사 로고 줄
숫자 띠|stats bar|성과 숫자 3~4개
기능 격자|feature grid|기능 카드 3칸×2줄
지그재그|zigzag layout|그림·글이 좌우 번갈아
이용 단계|how it works|1·2·3 단계 설명
제품 화면|product screenshot|브라우저 창 틀 속 실제 화면
후기 카드|testimonials|사용자 후기 카드
고객 사례|case study|성과 숫자를 크게 보여 주는 사례
비교 표|comparison table|우리 vs 다른 곳 ✓✕
가격표|pricing table|요금제 카드, 가운데 ‘인기’ 배지
자주 묻는 질문|FAQ accordion|질문을 접었다 펼침
CTA 띠|CTA banner|마지막 행동 유도 줄
뉴스레터|newsletter signup|이메일 구독 칸
푸터|footer|맨 아래 정보·링크`],
 ['첫 화면 배치', `센터 히어로|centered hero|가운데 제목+버튼. AI 기본값이라 흔함
스플릿 히어로|split hero|왼쪽 글, 오른쪽 그림
풀블리드 히어로|full-bleed hero|사진이 화면 끝까지, 제목은 사진 위
비디오 배경|video background hero|소리 없는 영상 반복+어두운 막
제품 화면 히어로|product screenshot hero|제목 아래 실제 앱 화면을 크게
큰 글씨 히어로|oversized typography hero|사진 없이 화면 폭을 채우는 큰 글씨
검색창 히어로|search hero|큰 검색창 하나가 주인공`],
 ['사이드 메뉴', `오버레이 드로어|overlay drawer|메뉴가 화면 위로 덮이고 뒤는 어두워짐
푸시 드로어|push drawer|메뉴가 나오며 본문을 옆으로 밀어냄
리빌 메뉴|reveal menu|본문이 비켜서면 뒤 메뉴가 드러남
아이콘 레일|icon rail|아이콘만 있는 좁은 세로 막대
확장 레일|expanding rail|평소 아이콘만, 누르면 글자까지 펼침
아코디언 사이드바|accordion sidebar|묶음 제목을 누르면 하위 메뉴가 열림
2단 사이드바|two-level sidebar|큰 갈래 아이콘+세부 목록. 메뉴 많은 관리자 화면
플로팅 사이드바|floating sidebar|가장자리에서 떨어져 카드처럼 떠 있음`],
 ['스크롤 효과', `스크롤 스냅|scroll snap|한 번 밀면 한 화면씩 딱 멈춤
읽기 진행 막대|scroll progress bar|맨 위 막대가 읽은 만큼 차오름
카드 쌓기|stacking cards|카드가 고정되고 다음 카드가 위로 겹침
줌 아웃|zoom-out hero|큰 사진이 작아지며 카드가 됨
글자 채우기|text fill on scroll|큰 문장이 스크롤만큼 밝아짐
배경색 바뀜|background color shift|섹션마다 바탕색이 바뀜
영상 스크럽|scroll-scrubbed video|스크롤에 맞춰 영상이 앞뒤로 재생
이미지 확대|image scale on scroll|작은 사진이 화면 가득 커짐`],
 ['끌어다 놓기', `드롭존|dropzone|파일을 끌어오면 점선 칸 강조, 클릭 선택도
칸반 드래그|kanban drag & drop|카드를 다른 칸으로 끌어 옮김
드래그 선택|marquee selection|빈 곳을 끌어 네모 안 항목 모두 선택
스냅 투 그리드|snap to grid|대충 놓아도 가까운 칸에 착 붙음
리사이즈 핸들|resize handle|모서리를 끌어 크기 변경
폴더로 드롭|drop into folder|문서를 폴더 위에 놓으면 들어감
드래그해서 묶기|drag to group|겹쳐 놓으면 한 묶음이 됨
장바구니로 드래그|drag to cart|상품을 장바구니 아이콘에 놓아 담기`],
 ['대시보드', `사이드바|sidebar|왼쪽 메뉴, 현재 메뉴 강조·고정
KPI 카드|KPI card|지표 이름 작게·숫자 크게·증감 작게
데이터 테이블|data table|이름 왼쪽·숫자 오른쪽, 제목 눌러 정렬
상태 배지|status badge|완료·대기·문제 알약. 글자도 같이
스파크라인|sparkline|축 없는 작은 흐름선
바 차트|bar chart|막대 비교
누적 막대|stacked bar chart|합계와 구성을 같이
도넛 차트|donut chart|항목 적은 비중, 가운데 합계
워터폴|waterfall chart|왜 늘고 줄었는지 계단
게이지|gauge|목표 대비 %
히트맵|heatmap|두 축을 색 농도로
퍼널|funnel chart|단계마다 전환율`],
 ['검색', `자동완성|autocomplete|두 글자부터 후보 펼침
최근 검색어|recent searches|빈 검색창 누르면 최근 5개
필터 칩|filter chips|분류 칩+결과 개수
범위 선택|search scope|전체·제목·본문 중 골라 찾기
명령 팔레트|command palette (⌘K)|어느 화면에서든 ⌘K로 검색·명령
결과 하이라이트|search highlight|찾은 말에 형광펜
결과 없음 안내|empty search state|“결과가 없어요”+비슷한 검색어
음성 검색|voice search|마이크 단추로 말해서 찾기`],
 ['메모·할 일', `자동 저장 표시|autosave indicator|‘저장 중…’ → ‘저장됨’
슬래시 명령|slash command|/를 치면 블록 메뉴
떠다니는 서식 막대|floating toolbar|글자를 고르면 굵게·링크 막대
멘션|@mention|@를 치면 사람 목록
블록 끌기 손잡이|drag handle|문단 왼쪽 점 손잡이로 순서 변경
마크다운 단축|markdown shortcuts|‘## ’는 제목처럼 즉시 변환
나란히 미리보기|side-by-side preview|왼쪽 글쓰기, 오른쪽 결과
칸반 보드|kanban board|할 일·진행 중·완료 세 칸
우선순위 깃발|priority flag|높음·보통·낮음 깃발
마감 임박 색|due date color|지남·오늘·임박 색+‘D-3’
하위 할 일|subtasks|카드 안 작은 단계
완료 줄긋기|strikethrough|끝낸 일에 줄 긋고 흐리게
반복 일정|recurring tasks|매일·매주, 완료하면 다음 날짜로
빠른 추가|quick add|한 줄로 날짜·우선순위 인식`],
 ['갤러리·업로드', `라이트박스|lightbox|어두운 화면에 크게, 좌우 넘김
메이슨리|masonry layout|사진 비율 그대로 벽돌 쌓기
필름스트립|filmstrip|큰 사진 아래 작은 사진 띠
전후 비교 슬라이더|before/after slider|손잡이를 끌어 전후 비교
확대 돋보기|magnifier loupe|그 자리만 렌즈 확대
연도별 타임라인|timeline by year|가운데 세로줄 좌우로 해마다
지도 위 사진|photo map|찍은 장소마다 핀
썸네일 프리뷰|thumbnail preview|올릴 파일 미리보기, 이름·크기
파일 타입 배지|file type badge|PDF·XLSX 종류별 색 딱지
다시 시도 상태|retry state|실패 파일만 빨갛게+다시 시도`],
 ['챗봇', `글자 흘러나오기|streaming response|답이 몇 글자씩 이어서+멈추기 단추
출처 각주|inline citations|문장 끝 번호에 출처
답 복사|copy button|답 통째 복사+‘복사됨’
다시 만들기|regenerate|같은 질문 새 답, ‹ 1 / 2 ›
추천 질문 칩|suggested prompts|이어서 물어볼 질문 칩
첨부 미리보기|attachment preview|보내기 전 작은 그림, ×로 제거
대화 목록 사이드바|chat history sidebar|오늘·어제·지난 7일 묶음`],
 ['표·지도·캘린더', `고정 머리글|sticky header|내려도 제목 줄이 위에 붙음
순위표|ranked table|큰 순서+순위 열
데이터 막대|data bars|칸 안에 값 크기만큼 막대
신호등 표|traffic light icons|달성률 색+글자
증감 열|variance column|증감·증감률 ▲▼
펼침 행|expandable rows|누르면 하위 행 펼침
교차표|crosstab|세로×가로 한 판+합계
마커 클러스터|marker clustering|가까운 핀을 개수 동그라미로 묶음
단계구분도|choropleth map|구역마다 값에 따라 색 진하기
등시선 지도|isochrone map|10·20·30분 닿는 범위 색 띠
주간 타임라인|time grid|7일 나란히+시간 눈금
현재 시각 선|now indicator|지금 시각 빨간 가로선
일정 점|event dot|일정 있는 날짜 아래 점
미니 달력|mini calendar|옆 작은 달력으로 날짜 점프`],
 ['요금제', `월·연 전환 토글|billing toggle|연간 고르면 할인 금액으로 즉시 변경
추천 배지|most popular badge|팔고 싶은 카드에 ‘가장 인기’
할인 취소선|strikethrough price|원래 가격 줄 긋고 할인가 크게
사용량 슬라이더|usage slider|쓰는 양을 끌면 금액이 바로 움직임
좌석 수 계산|per-seat pricing|인원 −/+로 월 합계 계산
기능 비교 표|feature comparison table|체크/대시, 추천 열 강조
고정 결제 버튼|sticky CTA|아래 결제 줄이 계속 고정`],
 ['정리 그림', `플로차트|flowchart|업무 순서, 판단은 마름모
마인드맵|mind map|가운데 주제에서 갈래
스윔레인|swimlane diagram|담당자마다 가로줄
간트 차트|Gantt chart|할 일별 기간 막대
2×2 매트릭스|2x2 matrix|급함×중요 네 칸
피시본|fishbone diagram|문제 원인을 생선 뼈처럼
트리맵|treemap|비중 클수록 큰 칸
생키 다이어그램|Sankey diagram|흐름을 띠 굵기로`],
].map(([cat, txt]) => ({cat, items: txt.split('\n').map(l => { const [ko, en, d] = l.split('|'); return {ko, en, d, cat}; })}));
const ALL = DICT.flatMap(c => c.items);
// 이름을 말해야 붙는 것(빠지기 쉬움)
const MISS = new Set(['빈 화면','오류 화면','오프라인','권한 요청','로딩 화면','스켈레톤 로딩','자동완성','명령 팔레트','칸반 보드','하위 할 일','반복 일정','빠른 추가','사용량 슬라이더','고정 결제 버튼','출처 각주','다시 만들기','첨부 미리보기','대화 목록 사이드바','결과 없음 안내','다시 시도 상태','실시간 검사','슬래시 명령','멘션']);
// 만들 것 → 먼저 떠올릴 이름(AI 없이 추천)
const KINDS = {
 '앱 화면': ['홈 피드','상세','기본 버튼','빈 화면','오류 화면','스켈레톤 로딩','토스트'],
 '홈페이지': ['상단 메뉴','히어로','기능 격자','후기 카드','자주 묻는 질문','CTA 띠','푸터'],
 '대시보드': ['사이드바','KPI 카드','데이터 테이블','상태 배지','스파크라인','빈 화면'],
 '입력 폼': ['단계 나누기','실시간 검사','입력 마스크','버튼 잠금','토스트'],
 '검색': ['자동완성','최근 검색어','필터 칩','결과 하이라이트','결과 없음 안내'],
 '업로드': ['드롭존','썸네일 프리뷰','원형 프로그레스','다시 시도 상태'],
 '챗봇': ['글자 흘러나오기','추천 질문 칩','답 복사','다시 만들기','첨부 미리보기'],
 '할 일·메모': ['칸반 보드','하위 할 일','마감 임박 색','빠른 추가','자동 저장 표시'],
 '쇼핑·결제': ['상세','장바구니','결제','주문 완료','고정 결제 버튼','토스트'],
 '요금제': ['월·연 전환 토글','추천 배지','기능 비교 표','자주 묻는 질문','고정 결제 버튼'],
};
