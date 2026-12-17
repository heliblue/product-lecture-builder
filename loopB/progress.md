# 루프 B 진행 기록

## 작업 목표
- AI 1인 사업 아이디어 루프(data/biz_rounds) 를 끝날 때까지 이어서 돌린다.
- 종료 조건: `python3 data/biz_rounds/ledger.py status` 의 done=true (active_min ≥ 1440 또는 2026-12-18 22:24 KST)
- 규칙 원본: data/biz_rounds/PROMPT.md (v2 + 운영자 추가 지시), CLAUDE.md
- 라운드마다 실제 웹검색(해외 50% 이상, 크몽 0), `ledger.py src N` 통과, 커밋·푸시(브랜치 loop-b)

## 전체 할 일 목록
1. 일반 라운드: `ledger.py next` 가 주는 구역×방법으로 1라운드(아이디어 15개, x1 채점)
2. 재검토 라운드: (round+1)%3==2 인 회차(R506, R509, …)에서 직전 새 C 공격
3. 조합 세션: 6라운드마다(다음 = 84회차, R504 뒤)
4. 드라이브 일자별 갱신: KST 23:00 이후 첫 회차, 그날 안 했으면(drive_ids.json 올린시각 날짜 기준) report_daily.py → md·xlsx 새로 올리고 이전 id 휴지통
5. 종료 시: final.py(스크래치)로 final_outputs 갱신, `ledger.py xlsx`, 푸시, 드라이브 갱신, 감시 예약(trig_01A8BvTaV17YYerLJxCaad1k) 끄기

## 완료 범위 (숫자)
- 완료 라운드: R1 ~ R504 (R504까지 장부 반영)
- 조합 세션: 83회차까지
- active_min: 810 / 1440
- 드라이브 마지막 갱신: 2026-12-17 14:28 KST
- 재검토 대기 C: B-7531(수선 작업 지시서 C7, R506 공격 예정), B-7501(C6 유지)

## 다음 시작점
- 조합 84회차: 쌍 20개 뽑기 완료(pairs.csv, seed 84504). 다음은 부모 한줄정의 출력 → comb.py로 자식 C-1661~C-1680 작성
- 그 다음 R505

## 실패 건과 이유
- 0건

## 회차 기록
- B-1 (2026-12-17 20:4x KST): 루프 B 시작, progress.md 작성, loop-b 브랜치 생성(R504 커밋 포함)
- B-1 계속: 조합 84 쌍 뽑기(pool.py·pick.py 84 504) 완료, pairs.csv 커밋
