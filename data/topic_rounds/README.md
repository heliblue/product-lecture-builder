# 주제 순환 루프 실행 메모
- 지시 원문: spec.md (END_TIME 21:00 KST)
- 라운드 1회: `python3 data/topic_rounds/ledger.py next` → 출력 JSON을 args로 Workflow(scriptPath=/root/.claude/projects/-home-user-product-lecture-builder/6c7cda56-a262-5b5d-bf5d-18b07cdde059/workflows/scripts/topic-loop-round-wf_1b7848b9-03c.js) 실행 → 결과 JSON을 rounds/RNN.json 으로 저장 → `ledger.py ingest data/topic_rounds/rounds/RNN.json` → 커밋
- 재시작 시 state.json, ideas.csv, events.csv 를 읽고 이어서 한다(append-only)
