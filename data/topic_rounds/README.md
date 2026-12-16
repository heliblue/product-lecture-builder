# 주제 순환 루프 실행 메모
- 지시 원문: spec.md (END_TIME 21:00 KST)
- 라운드 1회: `python3 data/topic_rounds/ledger.py next` → 출력 JSON을 args로 Workflow(scriptPath=/root/.claude/projects/-home-user-product-lecture-builder/6c7cda56-a262-5b5d-bf5d-18b07cdde059/workflows/scripts/topic-loop-round-wf_1b7848b9-03c.js) 실행 → 결과 JSON을 rounds/RNN.json 으로 저장 → `ledger.py ingest data/topic_rounds/rounds/RNN.json` → 커밋
- 재시작 시 state.json, ideas.csv, events.csv 를 읽고 이어서 한다(append-only)

## 결정메모 (메인 세션)
- 16:45 R9까지 생존 0. G3 채점 해석을 calibration 합격 예(카드포인트: 조회는 1회성인데 합격)에 맞춰 "그 혜택이 붙은 생활 상황(폰 사용·카드 결제 등)을 대상 집단이 얼마나 자주 겪는가"로 명시. 행동 자체가 1회성이라는 이유로 G3=0을 주지 않는다. 관문 문구는 그대로.
- R9 임시 파일(_pending_R09.output)은 rounds/R09.json으로 반영 후 저장소에서 뺌(원본은 rounds/R09.json에 그대로 있음).
- 17:12 R18까지 364개 생존 0. R17 재심 결론: G3=2 상황(매일 결제·이동)은 1회 이득이 작아 G6=0, G6=2 상황(할부·견인)은 드물어 G3=0으로 서로 맞섬. G6 문구에 "월 5천 원 이상"이 있으므로, 출처 있는 단가(예: 오피넷 셀프/일반 리터당 차이) × 적용대상 열에 적은 빈도(주 1회 등)로 계산한 월 누적액도 G6 판단에 쓴다. 단 계산식과 가정을 혜택숫자 열에 그대로 적고 "계산값"으로 표시, 출처 없는 단가는 쓰지 않는다. 관문 문구는 그대로.
- 17:36 24조합 소진 후 하위 주제 쪼개기 순서가 같은 구역(구역1)을 4라운드 연속 뽑는 구조였다. 구역1은 R13·R20·R25에서 G3이 계속 낮아 4연속은 낭비라 판단, 쪼개기 순서를 '방법 우선'으로 바꿔 구역이 번갈아 나오게 수정(ledger.py next_combo). R26(구역1×M3)은 이미 실행 중이라 그대로 둔다.
