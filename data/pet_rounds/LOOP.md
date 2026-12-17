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

## 운영자 추가 지시 (2026-12-18 03:2x KST)
- 소재 찾을 때 키워드 축 추가: **모르는 정보**(대부분 모르는 사실), **혜택**(무료·할인·지원·돈 아끼는 것), **사전 알람**(미리 알면 좋은 것: 시기·기한·리콜·접종·신고기간·계절 위험 등 '때 놓치기 전에').
- 회차마다 후보 5개 중 최소 1개는 '혜택' 또는 '사전 알람' 축에서 찾고, ideas 메모에 축을 적는다(예: [축:사전알람]).
- 카드뉴스 형식 피드백: 썸네일(표지) 필수, '그거 알아?' 배지·질문형 상황 줄, 표지 질문의 답은 2장에 먼저.
