# 도구 사용법

모든 도구는 저장소 최상위에서 `python3 tools/<도구>.py` 로 실행한다. 필요한 것은 Python 3과 Pillow뿐이다.

| 도구 | 하는 일 | 예시 |
|---|---|---|
| `cardnews.py` | 원고 .md → 1080x1350 카드뉴스 PNG. 효능 단정, 대가성 문구, 출처를 검수한다 | `python3 tools/cardnews.py content/p3_nudge/01_환경바꾸기_초안.md` |
| `samples_v2.py` | 트렌드 반영 스타일 시안 A/B/C (운영자 OK 전까지 시안) | `python3 tools/samples_v2.py` |
| `compare.py` | 제품 CSV → 장당 단가 순위표 이미지와 마크다운. 가격 출처가 없으면 '게시 금지' 표시 | `python3 tools/compare.py content/p2_patch/비교_예시.csv --affiliate` |
| `metrics.py` | 클릭·저장·구매 기록, 주간(화~월)·누적 요약 | `python3 tools/metrics.py add P2 --clicks 30 --saves 12` / `week` / `total` |
| `weekly_review.py` | CLAUDE.md 5번 기준 판정 초안 (◎/△/✕ → 계속/축소/중단) | `python3 tools/weekly_review.py --hours P2=3 --done P2=3/4` |

검사: `python3 -m unittest discover -s tests`

## 지키는 규칙 (CLAUDE.md 8번)
- 효능 단정 표현은 `common.BANNED_PATTERNS`로 걸러낸다
- `affiliate: true`면 마지막 장에 대가성 문구를 자동으로 넣는다
- 비율·배수 수치가 있는데 출처가 없으면 생성을 멈춘다
- 가격 출처(판매처·확인일)가 없는 비교표에는 '예시·미확인 데이터 — 게시 금지' 표시를 붙인다
- 게시는 자동으로 하지 않는다. 운영자가 확인한 뒤 직접 올린다
