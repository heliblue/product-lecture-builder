"""카드뉴스 원고(script.json) → 쓰레드(Threads) 글 변환

규칙(content/_samples/트렌드조사.md에서 정리한 것):
- 첫 줄은 독자 상황을 짚는 훅
- 짧은 문단, 대화체
- 마지막은 질문으로 끝내서 댓글을 부른다
- 광고 느낌 금지. 제휴 링크가 있으면 대가성 문구를 첫 부분에 넣는다(공정위 지침)
- 쓰레드 글 1개는 500자 제한 → 넘으면 이어지는 글로 나눈다

사용:
  python3 tools/threads.py content/p2_patch/illust_mvp/script.json
  → 같은 폴더에 threads.md 생성
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import DISCLOSURE, lint_text  # noqa: E402

LIMIT = 500


def build(s):
    cv, fin = s["cover"], s["final"]
    head = []
    if s.get("affiliate"):
        head.append(f"[광고] {DISCLOSURE}")
    if s.get("character_note"):
        head.append(f"※ {s['character_note']}")
    head.append(f"{cv['line1']}")
    head.append(f"{cv['punch'].replace('|', ' ')}.")
    body = [f"{it['n']}. {it['setup'].replace('|', ' ')}" for it in s["items"]]
    tail = [f"{fin['setup']} {fin['punch'].replace('|', ' ')}", fin["aside"]]
    question = s.get("threads_question") or "여기서 몇 개 해당됐어요? 숫자만 남겨 주세요."
    tail.append(question)

    posts, cur = [], "\n".join(head)
    for line in [""] + body + [""] + tail:
        nxt = (cur + "\n" + line) if cur else line
        if len(nxt) > LIMIT:
            posts.append(cur.strip())
            cur = line
        else:
            cur = nxt
    if cur.strip():
        posts.append(cur.strip())
    return posts


def main(path):
    path = Path(path)
    s = json.loads(path.read_text(encoding="utf-8"))
    posts = build(s)
    md = [f"# {s['title']} — 쓰레드 글", "", f"글 {len(posts)}개 (각 {LIMIT}자 이내)", ""]
    for i, p in enumerate(posts, 1):
        md += [f"## {i}/{len(posts)} ({len(p)}자)", "", p, ""]
    problems = lint_text("\n".join(posts), affiliate=bool(s.get("affiliate")), has_source=True)
    md += ["## 검수", ""] + ([f"- {p}" for p in problems] or ["- 통과"])
    (path.parent / "threads.md").write_text("\n".join(md), encoding="utf-8")
    return posts, problems


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    posts, problems = main(sys.argv[1])
    print(f"글 {len(posts)}개, 검수 {'통과' if not problems else problems}")
