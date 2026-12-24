"""문서 검증: V1 링크 응답 확인 + V4 금지 표현 검사.

실행: python3 tools/check_docs.py <md 또는 html 파일> ...
- 링크: HEAD(실패 시 GET)로 상태 코드 확인. 200~399 = 통과.
- 금지 표현: 효능 단정, 근거 없는 최상급 표현.
"""
import re
import sys
import urllib.request

BANNED = ["좋아진다", "효과가 있", "효과 있", "개선됩니다", "보장", "100%", "무조건", "최고의", "완벽"]
URL_RE = re.compile(r"https?://[^\s)\]<>\"'`,]+")


def status(url):
    for method in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(url, method=method, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=15) as r:
                return r.status
        except urllib.error.HTTPError as e:
            if method == "GET":
                return e.code
        except Exception as e:  # 네트워크 차단 등
            if method == "GET":
                return f"ERR {type(e).__name__}"
    return "ERR"


def main(paths):
    bad = 0
    seen = {}
    for p in paths:
        text = open(p, encoding="utf-8").read()
        print(f"## {p}")
        body = re.sub(r"<style.*?</style>", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
        for w in BANNED:
            for m in re.finditer(re.escape(w), body):
                line = body[: m.start()].count("\n") + 1
                print(f"  [표현] {line}행: '{w}'")
        for url in sorted(set(URL_RE.findall(text))):
            url = url.rstrip(".")
            if url not in seen:
                seen[url] = status(url)
            s = seen[url]
            ok = isinstance(s, int) and 200 <= s < 400
            print(f"  [{'OK ' if ok else 'BAD'}] {s} {url}")
    bad = sum(1 for s in seen.values() if not (isinstance(s, int) and 200 <= s < 400))
    print(f"\n고유 링크 {len(seen)}개 중 실패 {bad}개 (ERR URLError = 이 환경 네트워크 차단)")


if __name__ == "__main__":
    main(sys.argv[1:])
