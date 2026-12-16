# AI 코딩 사업 아이디어 루프 실행 메모
- 지시 원문: spec.md (합격선 9/12, 0점 관문 탈락)
- 라운드 1회: `python3 data/biz_rounds/ledger.py next` → 출력 JSON을 args로 Workflow(scriptPath=저장소/data/biz_rounds/biz-loop-round.js) 실행 → 결과를 파일로 저장 → `bash data/biz_rounds/step.sh <결과파일>`(라운드 JSON 저장·장부 반영·커밋·푸시)
- 장부: ideas.csv(후보, ID B-xxxx), events.csv(채점 이벤트), state.json, 레퍼런스: references.csv
- 재시작 시 state.json, ideas.csv, events.csv를 읽고 이어서 한다(append-only)

## 결정메모
- [2026-12-16 22:00] 운영자가 주제를 "AI 코딩으로 만들 수 있는 사업 아이디어"로 바꾸고 합격선을 9점으로 정함. 주제 루프(data/topic_rounds)의 장부·코드는 건드리지 않고 이 폴더를 새로 만듦. ledger.py·step.sh는 주제 루프 것을 복사해 경로·합격선(PASS=9)·열 이름·ID 접두어(B-)만 바꿈.
- [2026-12-16 22:00] 레퍼런스(mugi_maker 인스타 12장)는 매출 숫자를 모두 "보도1곳(미확인)"으로 두고, 사례마다 가져갈 것/버릴 것/가설로 나눔(레퍼런스는 비판적으로 학습).
