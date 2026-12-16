# 도구 사용법

모든 도구는 저장소 최상위에서 `python3 tools/<도구>.py` 로 실행한다. 필요한 것은 Python 3과 Pillow뿐이다.

| 도구 | 하는 일 | 예시 |
|---|---|---|
| `cardnews.py` | 원고 .md → 1080x1350 카드뉴스 PNG. 효능 단정, 대가성 문구, 출처를 검수한다 | `python3 tools/cardnews.py content/p3_nudge/01_환경바꾸기_초안.md` |
| `samples_v2.py` | 트렌드 반영 스타일 시안 A/B/C (운영자 OK 전까지 시안) | `python3 tools/samples_v2.py` |
| `compare.py` | 제품 CSV → 장당 단가 순위표 이미지와 마크다운. 가격 출처가 없으면 '게시 금지' 표시. `배송비` 열이 있으면 배송비 포함 단가, `--ship-known`이면 배송비 확인된 행만, `--note "문구"`로 주의 문구를 md 끝에 고정 | `python3 tools/compare.py content/golf_candidate/장갑_단가비교.csv --ship-known --affiliate` |
| `illustcard.py` | 그림체 리스트형 카드(위 그림 + 검정 상황 줄 + 빨강 펀치 줄). `script.json` → PNG와 그림 프롬프트(`prompts.md`, 캐릭터 시트 포함). 그림은 `illust/<번호>.png`에 넣으면 사용, 없으면 자리 표시. `image_mode: "minimal"`이면 그림은 표지·마지막 2장만 | `python3 tools/illustcard.py content/golf_candidate/G1_glove/script.json` |
| `threads.py` | 같은 `script.json` → 쓰레드 글(대가성 문구 맨 앞, 500자 단위로 나눔, 마지막 질문) | `python3 tools/threads.py content/golf_candidate/G1_glove/script.json` |
| `preflight.py` | 게시 전 점검표(`preflight.md`): 대가성 문구 위치, 효능 표현, 숫자 출처, 그림 파일, 프롬프트 금지 문구 + 사람이 볼 항목 | `python3 tools/preflight.py content/golf_candidate/G1_glove/script.json` |
| `metrics.py` | 클릭·저장·구매 기록, 주간(화~월)·누적 요약 | `python3 tools/metrics.py add P2 --clicks 30 --saves 12` / `week` / `total` |
| `weekly_review.py` | CLAUDE.md 5번 기준 판정 초안 (◎/△/✕ → 계속/축소/중단) | `python3 tools/weekly_review.py --hours P2=3 --done P2=3/4` |

검사: `python3 -m unittest discover -s tests`

## 지키는 규칙 (CLAUDE.md 8번)
- 효능 단정 표현은 `common.BANNED_PATTERNS`로 걸러낸다(따옴표 안 인용과 바로 뒤에서 부정하는 면책 문장은 제외. 자동 검수는 보조이며 게시 전 사람이 본다)
- `affiliate: true`면 마지막 장에 대가성 문구를 자동으로 넣는다
- 비율·배수 수치가 있는데 출처가 없으면 생성을 멈춘다
- 가격 출처(판매처·확인일)가 없는 비교표에는 '예시·미확인 데이터 — 게시 금지' 표시를 붙인다
- 게시는 자동으로 하지 않는다. 운영자가 확인한 뒤 직접 올린다

### 원고(script.json) 작성 요령
- 펀치 줄·CTA에 `|`를 넣으면 그 자리에서 줄을 바꾼다(예: `"다음 라운드에|안 부르는 동반자 8"`). 쓰레드 글에서는 공백으로 바뀐다
- `image_mode: "minimal"`이면 그림은 표지(00)·마지막(99) 2장만 쓰고, 나머지는 큰 번호가 들어간 글자 장
- 효능 표현 검수는 손님의 말을 인용한 문장도 잡는다(예: '무조건'). 검수를 느슨하게 하지 말고 표현을 바꾼다
- 전체 재생성: `bash content/golf_candidate/다시만들기.sh`
