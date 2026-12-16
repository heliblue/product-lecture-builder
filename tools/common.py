"""도구들이 함께 쓰는 경로, 폰트, 검수 규칙."""
from __future__ import annotations

import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"
CONTENT = ROOT / "content"
FONT_DIR = TOOLS / "fonts"

IDEAS_CSV = ROOT / "ideas.csv"
WEEKLY_CSV = ROOT / "weekly_review.csv"
METRICS_CSV = ROOT / "metrics.csv"

IDEAS_COLS = ["번호", "날짜", "키워드", "유형", "판정", "시장성", "핵심 근거",
              "반대 근거", "검증 기준", "다음 행동", "연결"]
WEEKLY_COLS = ["판정일", "프로젝트", "판정", "쓴 시간", "실행률", "선행지표",
               "시간 여유", "메모"]
METRICS_COLS = ["날짜", "프로젝트", "채널", "게시물", "노출", "클릭", "저장",
                "공유", "구매", "메모"]

PROJECTS = {
    "P0": "공통 채널",
    "P1": "발수코팅",
    "P2": "집중력 패치",
    "P3": "넛지",
}

# 제휴 링크 게시물에 넣는 대가성 표시 문구 (CLAUDE.md 8번)
DISCLOSURE = "이 게시물은 제휴 마케팅 활동의 일환으로, 구매 시 일정액의 수수료를 제공받습니다."

# 효능 단정으로 읽힐 수 있는 표현 (CLAUDE.md 8번). 정규식.
BANNED_PATTERNS = [
    r"좋아(진다|져요|집니다|짐)",
    r"개선(된다|돼요|됩니다|효과)",
    r"향상(된다|돼요|됩니다|효과)",
    r"효과(가|를)?\s*(있|봤|본|보장|확실)",
    r"효능",
    r"치료",
    r"완치",
    r"예방(된다|합니다|해요|효과)",
    r"보장",
    r"100\s*%",
    r"무조건",
    r"확실(히|하게)",
    r"즉시\s*(효과|변화)",
    r"부작용\s*(없|0)",
    r"집중력(이|을)?\s*(높|올|키|올려)",
]


def font(size: int, weight: str = "Regular"):
    from PIL import ImageFont
    return ImageFont.truetype(str(FONT_DIR / f"Pretendard-{weight}.otf"), size)


def read_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def append_csv(path: Path, cols: list[str], row: dict) -> None:
    new = not path.exists() or path.stat().st_size == 0
    with path.open("a", encoding="utf-8-sig" if new else "utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        if new:
            w.writeheader()
        w.writerow({c: row.get(c, "") for c in cols})


def to_num(v) -> float:
    try:
        return float(str(v).replace(",", "").strip() or 0)
    except ValueError:
        return 0.0


def lint_text(text: str, *, affiliate: bool = False, has_source: bool = False) -> list[str]:
    """원고 검수. 문제 목록을 돌려준다(빈 목록이면 통과)."""
    problems = []
    for lineno, line in enumerate(text.splitlines(), 1):
        # 따옴표 안은 '이런 말을 쓰는 광고는 걸러라' 같은 인용이므로 검사에서 뺀다
        bare = re.sub(r"[‘'\"“][^’'\"”]{1,20}[’'\"”]", "", line)
        for pat in BANNED_PATTERNS:
            m = re.search(pat, bare)
            # '보장되는 건 아니에요'처럼 바로 뒤에서 부정하는 면책 문장은 제외('부작용 없' 같은 패턴은 예외 없음)
            if m and "없" not in pat and re.search(r"(않|아니|아닙)", bare[m.end():m.end() + 10]):
                m = None
            if m:
                problems.append(f"{lineno}행: 효능 단정 표현 의심 '{m.group(0)}' → 성분·가격·근거 수준으로 바꾸세요")
    if affiliate and DISCLOSURE not in text and "수수료" not in text:
        problems.append("제휴 게시물인데 대가성 표시 문구가 없습니다")
    if re.search(r"\d+(\.\d+)?\s*(%|퍼센트|배)", text) and not has_source:
        problems.append("비율·배수 수치가 있는데 출처(source)가 없습니다")
    return problems
