# 최종 리포트 md 생성: 숫자는 전부 파일에서 다시 셈
import json, csv, subprocess, datetime
from pathlib import Path
from check import check, LEDGER
B = Path(__file__).parent; ROOT = B.parents[1]
scripts = sorted((B / "scripts").glob("*.json"))
S = {p.stem: json.load(open(p, encoding="utf-8")) for p in scripts}
R = {p.stem: check(p) for p in scripts}
single = [k for k in S if not k.startswith("S-")]; series = [k for k in S if k.startswith("S-")]
cards = sum(r["cards"] for r in R.values())
st = {x: [k for k, r in R.items() if r["status"] == x] for x in ("통과", "승인 필요", "보류")}
state = json.load(open(ROOT / "data/pet_rounds/state.json"))
rounds = sorted(int(p.stem[1:]) for p in (ROOT / "data/pet_rounds/rounds").glob("R*.json"))
today_rounds = [r for r in rounds if r >= 67]
ledger_n = len(LEDGER)
memo = (B / "메모.md").read_text(encoding="utf-8")
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime("%Y-%m-%d %H:%M")
new_ids = [k for k in single if int(k.split("-")[1]) >= 162]
L = []
A = L.append
A(f"# 반려동물 카드뉴스 양산 최종 리포트 ({now} KST)\n")
A("## 1. 숫자 먼저\n")
A("| 항목 | 시작(12-25 07:16) | 지금 |\n|---|---|---|")
A(f"| 게시 가능 형태 카드뉴스 세트 | 1세트(P-0011, 9장) | **{len(S)}세트 {cards}장** (단일 {len(single)} + 시리즈 묶음 {len(series)}) |")
A(f"| 자동 검수 결과 | 없음(사람 눈) | 통과 {len(st['통과'])} · 승인 필요 {len(st['승인 필요'])} · 보류 {len(st['보류'])} |")
A(f"| 세트 1개 렌더 시간 | 약 8시간(반복 피드백) | 약 0.5초(전체 {len(S)}세트 약 31초), 검수 전체 약 1.5초 |")
A(f"| 소재 장부 | 159개(R66) | {ledger_n}개(R{rounds[-1]}), 오늘 {len(today_rounds)}회차 돌려 새 생존 {len(new_ids)}개 → 전부 카드뉴스화 |")
A(f"| 챔피언 | {', '.join(c['ID'] for c in state['champions'])} | (변동 없음) |\n")
# 완료 기준 점검(계획.md 1절) — 파일에서 다시 셈
_ev = list(csv.DictReader(open(ROOT / "data/pet_rounds/events.csv", encoding="utf-8-sig"))); _last = {}
for _e in _ev: _last[_e["ID"]] = _e
_surv = {i for i, e in _last.items() if e["이벤트"] in ("생존확정", "챔피언진입", "챔피언탈락")}
_miss = sorted(_surv - set(single))
_files = all((B / "out" / k / n).exists() for k in S for n in ("sheet.png", "caption.txt", "alt.txt", "check.txt"))
A("### 완료 기준 점검 (계획.md 1절)\n")
A("| # | 기준 | 상태 | 근거 |\n|---|---|---|---|")
A("| 1 | 원고 1개 → 1080×1350 카드 + 한눈에보기, 1초 안 | 충족 | 세트당 약 0.5초(전체 측정값) |")
A(f"| 2 | 생존 소재 중 원고 가능한 것 전부 | 충족 | 장부 생존 {len(_surv)}개 중 세트 없는 것 {len(_miss)}개{(' ' + ', '.join(_miss)) if _miss else ''} |")
A(f"| 3 | 자동 검수 통과, 못 하면 보류·이유 | 충족 | 통과 {len(st['통과'])} · 승인 필요 {len(st['승인 필요'])} · 보류 {len(st['보류'])} |")
A(f"| 4 | 세트별 폴더·한눈에보기·엑셀 목록 | {'충족' if _files and (B / '카드뉴스_양산_목록.xlsx').exists() else '미충족'} | out/<ID>/ 4종 파일, covers.png, 카드뉴스_양산_목록.xlsx |")
A(f"| 5 | 남는 시간 소재 루프·장부 갱신 | 부분 | 오늘 {len(today_rounds)}회차. R90부터 원문 사이트 차단으로 새 소재 통과 불가 → 중단 |")
A("| 6 | 15:30 리포트 md·커밋·푸시·보고 | 이 파일 | — |\n")
A("## 2. '10만배' 목표를 어떻게 다뤘나\n")
A("- 자동 점수(55점)는 이미 만점이라 그 지표의 10만배는 불가능 → **접음**.")
A("- 대신 '검증된 세트를 만드는 데 드는 시간'으로 지표를 바꿈: 렌더·검수는 8시간 → 약 0.5초로 약 5만배. 다만 원고(문장) 작성과 사실 확인은 여전히 사람(나)의 판단이라 세트당 1~2분이 들고, 이걸 포함하면 실제 개선은 약 수백 배 수준.")
A(f"- 세트 수로는 1 → {len(S)} ({len(S)}배). 10만 세트는 근거 있는 소재 수({ledger_n}개 중 생존 소재)가 상한이라 불가능 → **접음**. 근거 없는 소재로 수를 채우지 않았음.\n")
A("## 3. 운영자 승인이 필요한 지점 (내가 대신 정할 수 없는 것)\n")
A("| ID | 제목 | 승인 필요 이유 |\n|---|---|---|")
for k in st["승인 필요"]:
    A(f"| {k} | {S[k]['title']} | {' / '.join(R[k]['approval'])} |")
A("| 전체 | 게시 여부·계정 개설·게시 순서 | CLAUDE.md 8번: 게시는 운영자 확인 후에만 |")
A("| 전체 | 겸업 규정 | 운영자 회사 규정은 내가 확인할 수 없음 |")
A("| 드라이브 | '사이드프로젝트' 폴더 정리 담당 세션 | 다른 세션 3곳과 겹쳐 중단한 상태(12-18) |")
A("| 네트워크 | 수의 기관 사이트 허용(aaha.org, hospital.vetmed.wsu.edu, www.vet.cornell.edu, vetmedbiosci.colostate.edu, www.vetmed.auburn.edu, petmd.com, www.akc.org, cats.org.uk) | 막혀서 접은 소재 4개(고양이 모래 무향, 고양이 약 수건 감싸기, 개 발바닥 땀, 골골송 의미) 재시도 가능. 수집함 1·2순위 아이디어 원문 확인용 호스트 목록은 `data/pet_rounds/수집함_원문확인_호스트.md`(호스트별 아이디어 수). 환경 설정 변경이라 운영자 결정 |\n")
_inb = list(csv.DictReader(open(ROOT / "data/pet_rounds/수집함.csv", encoding="utf-8")))
_ap = [r for r in _inb if r.get("우선순위") in ("1", "2") and "승인" in (r["다음 행동"] + r["원문확인"])]
A(f"**수집함 중 운영자 승인이 필요한 아이디어 {len(_ap)}개** (카드로 만들기 전에 결정 필요)\n")
A("| 번호 | 순위 | 주제 | 이유 |\n|---|---|---|---|")
for _r in _ap: A(f"| {_r['번호']} | {_r['우선순위']} | {_r['주제']} | {_r['다음 행동']} |")
A("")
A("## 4. 내가 스스로 검증한 근거 (승인과 분리)\n")
A("| 검증 | 방법 | 결과 |\n|---|---|---|")
A(f"| 금지어(효능 단정) | check.py 사전 {len(__import__('check').BANNED)}개, 부정문 속도 잡음 | 전 세트 0건 |")
A("| 숫자 대조 | 원고의 모든 숫자를 장부 '사실·행동·훅·혜택' 문장에서 온전한 숫자로 찾음(공식 계산값·묶음 개수는 허용 사유 기록) | 엑셀 '숫자대조' 탭, 못 찾음 0 |")
A("| 근거 밖 영문 고유명사 | 장부에 없는 영문 단어면 오류 | 0건(갤럭시 문구 1건 발견해 삭제) |")
A("| 근거 밖 한글 내용어 | 장부·출처에 없는 단어 후보를 뽑아 내가 직접 판정 | 사실 주장으로 넘친 3곳 수정(P-0004 '래브라도 기준', P-0141 '혈관', P-0159 '다른 문제') |")
A("| 폰트 누락 글자 | 칸별 실제 폰트로 글리프 검사 | '·', '℃', '≈', '→' 발견 → 전부 교체 |")
A("| 레이아웃 | 렌더 시 가로 넘침·출처 줄 침범 경고 + 표지 모아보기 육안 확인 | 경고 0, 육안에서 한 줄 넘침 버그 1회 발견·수정 |")
A("| 출처 | 세트마다 출처 줄 1곳 이상, 보도 근거는 승인 목록 | 충족 |")
A("| 묶음 세트 출처·승인 | 요약 장 출처가 원 세트 출처를 전부 담는지, 원 세트 승인 항목을 물려받는지 검수기로 확인 | 첫 출처만 가져오던 버그 발견(25장 중 20장 누락) → 수정, 일부러 빼면 '보류'로 잡히는 것 확인. S-06 승인 필요로 바뀜 |")
A("| 출처 이름 ↔ 장부 대조 | 카드 출처 이름이 그 세트 장부 행(사실·링크)에 있는지 | 장부에 없는 이름 2곳(P-0017 'Illis', P-0130 'AAHA') → 출처 표기 제거 |")
A("| 그림 속 글자 | 휴대폰·체크 목록 그림 글자 잘림·넘침 | 휴대폰 그림이 앞 4자만 쓰던 버그(P-0036 '4, 9월'→'4, 9') 발견·수정 |")
A("| 대체텍스트 | 그림 속 글자·출처 포함 여부 | 빠져 있던 것 전 세트 보강 |\n")
A("**남은 약점(내 검증으로 못 닫은 것):** '사람 치약은 쓰지 마'(P-0130)·'사람 치약 자일리톨도 조심'(P-0172)은 널리 알려진 안내지만 장부에 원문 링크가 없음 → 게시 전 원문 1회 확인 권장. 원문 사이트 다수가 이 세션에서 막혀 지금은 확인 불가. / P-0154(빈 통 먹이 퍼즐)는 아이디어 수집 중 반대 근거를 찾음: UC데이비스 연구에서 고양이 17마리 중 8마리는 퍼즐보다 그냥 주는 밥을 고름(수집함 I-025). 카드 7장에 '연구는 아직 초기'는 있지만 이 반대 근거는 없음 → 게시 전 한 줄 추가 권장(이미지 중지 지시로 지금은 수정 안 함).\n")
A("## 5. 접은 것과 이유\n")
A("- 자동 점수 10만배: 이미 만점(55/55).")
A("- 1초 휴식: 예약 알림 최소 단위가 1분. 대신 한 턴 안에서 쉬지 않고 이어서 작업.")
A("- P-0158: P-0003과 같은 소재라 세트 만들지 않음.")
A("- 고양이 모래 무향(R67): 수의 기관 원문 사이트(aaha.org) 접속이 막혀 상업 출처뿐 → 통과시키지 않음.")
A("- 고양이 약 수건 감싸기(R90): 코넬·콜로라도주립·오번 수의대, PetMD 원문 접속이 막혀 검색 요약뿐 → 통과시키지 않음.")
A("- 개 발바닥 땀·골골송이 늘 행복은 아님(R91): AKC·AAHA·Cats Protection 원문 접속 차단 → 통과시키지 않음. 지금 네트워크로는 새 소재 원문 확인이 거의 막혀 있어 15:30까지 소재 루프를 멈추고 품질 점검에 집중.")
A("- 고양이 꼬리 '흔들면 짜증'(R75): 공식 근거 없어 그 문장만 빼고 '세운 꼬리' 부분만 카드화.")
A("- 질환·약 관련(기관 허탈 가슴줄, 심장사상충 연중 복용): 진료 판단 영역이라 카드화하지 않음.")
A("- 드라이브 폴더 정리: 다른 세션과 충돌해 손대지 않음.")
_ex = [r for r in _inb if r.get("우선순위") == "제외" and "중복" in r.get("중복확인", "")]
A(f"- 수집함 중복으로 제외 {len(_ex)}개(" + ", ".join(r["번호"] for r in _ex) + "): 새로 찾은 출처는 기존 장부·수집함 행 보강용으로만 남김. 오후에 검색 전 어간·2글자 대조(pre.py)를 붙인 뒤에도 I-115가 1글자 핵심어('손') 때문에 빠져 2글자 비교로 바꿈.")
A("- 수집 포화: 15시 전후 후보 중 과학 사실형(이름 알아듣기·눈 맞춤 옥시토신·표정 읽기·목소리 구별)과 소리 공포(불꽃·천둥)는 전부 장부에 이미 있어 검색하지 않음 → 같은 방식으로 더 모으면 중복만 늘어남. 다음 수집은 국내 제도·계절 일정처럼 장부가 얇은 구역으로.\n")
# 운영자 지시(10:13 KST 무렵): "이미지는 중지, 아이디어만 수집" → 수집함
_inbox = list(csv.DictReader(open(ROOT / "data/pet_rounds/수집함.csv", encoding="utf-8")))
A(f"## 5-1. 아이디어 수집함 ({len(_inbox)}개, 원문 차단으로 접었던 I-001~004 포함)\n")
A("- 운영자 지시로 10:13 KST 이후 카드 렌더를 멈추고 아이디어만 모음. 원문 사이트 다수가 막혀 v3 생존 판정은 못 하므로 장부(ideas.csv)와 분리해 `data/pet_rounds/수집함.csv`에 둠. 원문확인 X/△는 게시 근거로 쓰지 않음.\n")
A("- 우선순위 기준: **1** = 공식 기관·논문 근거가 있고 오늘 할 행동이 있으며 다가오는 시기(설·봄·여름)에 맞음 / **2** = 소재는 좋지만 근거가 보도·업체·2차 인용 / **3** = 행동 약함·공식 지침 없음 / **제외** = 장부와 중복.\n")
from collections import Counter as _C
_c = _C(_r.get('우선순위', '') for _r in _inbox)
A("- 개수: " + ", ".join(f"{k or '미정'} {v}개" for k, v in sorted(_c.items())) + "\n")
A("| 우선순위 | 번호 | 주제 | 원문확인 | 다음 행동 |\n|---|---|---|---|---|")
_order = {"1": 0, "2": 1, "3": 2}
for _r in sorted(_inbox, key=lambda r: (_order.get(r.get('우선순위', ''), 3), r['번호'])):
    A(f"| {_r.get('우선순위', '')} | {_r['번호']} | {_r['주제']} | {_r['원문확인']} | {_r['다음 행동']} |")
A("")
# 묶음별 우선순위 집계(수집함_묶음.md 표에서 I-번호 추출)
import re as _re
_pri = {r["번호"]: r.get("우선순위", "") for r in _inbox}
A("**묶음별 아이디어 수(우선순위)** — 1순위가 많은 묶음부터 카드로 만들기 좋음\n")
A("| 묶음 | 1순위 | 2순위 | 3순위·제외 | 올릴 시기 |\n|---|---|---|---|---|")
_brow = []
for _l in (ROOT / "data/pet_rounds/수집함_묶음.md").read_text(encoding="utf-8").splitlines():
    if not _l.startswith("| ") or _l.startswith("| 묶음") or _l.startswith("|---"): continue
    _c = [x.strip() for x in _l.strip("|").split("|")]
    _ids = sorted(set(_re.findall(r"I-\d{3}", _c[1])))
    _p = [_pri.get(i, "") for i in _ids]
    _brow.append((_p.count("1"), _p.count("2"), len(_p) - _p.count("1") - _p.count("2"), _c[0], _c[2]))
for a, b, c, n, t in sorted(_brow, key=lambda x: (-x[0], -x[1])): A(f"| {n} | {a} | {b} | {c} | {t} |")
A("")
A("**묶음 제안:** 같이 쓸 묶음 29개(설 전 알람, 고양이 놀이 3장, 노령 반려 통증 신호, 봄·여름 사전 알람 등)은 `data/pet_rounds/수집함_묶음.md`에 시기·기존 세트 연결과 함께 정리.\n")
A("## 6. 산출물 위치 (loop-pet 브랜치)\n")
A("- `content/반려동물_카드뉴스_양산/out/<ID>/` 카드 PNG·sheet.png·caption.txt·alt.txt·check.txt")
A("- `covers.png` 표지 모아보기, `카드뉴스_양산_목록.xlsx`(목록·숫자대조·캡션·대체텍스트·검수 상세)")
A("- 도구: `gen.py`(원고→카드), `check.py`(검수), `series.py`(시리즈 묶음), `pack.py`(묶음 산출), `report.py`(이 리포트)")
A("- 기준 문서: `계획.md`(완료 기준·금지·검증), 진행 기록: `메모.md`, 전후 비교 한 페이지: `결과보고_한페이지.png` / `.md`\n")
A("## 7. 세트 목록\n")
A("| ID | 제목 | 장 | 검수 |\n|---|---|---|---|")
for k in sorted(S):
    A(f"| {k} | {S[k]['title']} | {R[k]['cards']} | {R[k]['status']} |")
A("\n## 8. 반대 근거(한계)\n")
A("- 게시 전이라 저장·공유 반응은 0건 측정. '좋은 카드'인지는 아직 모름.")
A("- 자동 검수는 한글 문장 속 미묘한 과장(뉘앙스)을 완전히 잡지 못함 → 내가 읽고 고친 것이 근거의 전부.")
A("- 일부 근거는 검색 요약·2차 출처 수준(장부 '검증상태'에 표기). 게시 전 원문 재확인 권장.")
A("- 그림은 큰 글자 아이콘 위주라 P-0011 수준의 일러스트는 아님.\n")
(B / "최종리포트.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("written", len(S), cards)
