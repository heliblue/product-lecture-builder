# 반려동물 카드뉴스 소재 루프 (2026-12-18 03:05 운영자 지시로 별도 채팅 분리)

- 운영자 지시: "반려동물 주제 자체를 신규채팅으로 빼줘, 저장 파일도 이동"
- 이 채팅은 반려동물 정보성 카드뉴스 소재만 찾는다. 사업 아이디어·일반 소재는 다루지 않는다.
- 기준: data/topic_rounds/spec.md 의 v3 그대로(관문 7개 합 14점, 12점 이상 통과, 0점 관문 탈락, 1차통과엔 반박 검수 attack 필수, 효능 단정 금지 D-A5). 수의 내용은 공식 기관·논문만, 진료 대체 표현 금지.
- 장부: data/pet_rounds (ideas.csv, events.csv, state.json, rounds/RNN.json). ID는 P-.
- 실행(저장소 루트): LEDGER_DIR=data/pet_rounds LEDGER_PREFIX=P python3 data/topic_rounds/ledger.py next
  ingest는 절대경로: LEDGER_DIR=data/pet_rounds LEDGER_PREFIX=P python3 data/topic_rounds/ledger.py ingest $PWD/data/pet_rounds/rounds/R03.json
- 진행 상태: data/pet_rounds/progress.md
- 브랜치: loop-pet 에만 커밋·푸시.
- 금지: 게시·가입·결제, 출처 없는 수치, 다른 루프(loop-a, loop-b) 브랜치·폴더 수정.
