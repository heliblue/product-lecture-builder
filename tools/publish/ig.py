"""인스타 게시 파이프라인: 점검 → JPG 변환 → 운영자 승인 → (시험/실제) 게시 → 장부 기록.

명령
  python3 tools/publish/ig.py check   <게시물폴더>     # 규격·문구 점검만
  python3 tools/publish/ig.py export  <게시물폴더>     # PNG → upload/*.jpg (API는 JPEG만 받음)
  python3 tools/publish/ig.py approve <게시물폴더> --by 운영자이름   # 지금 파일 그대로 승인(지문 저장)
  python3 tools/publish/ig.py publish <게시물폴더>     # 기본은 시험 실행(아무것도 안 올림)
  python3 tools/publish/ig.py publish <게시물폴더> --live   # 실제 게시. 승인 지문이 맞아야만 진행
  python3 tools/publish/ig.py status                  # 게시 장부 보기

게시물폴더 = 01.png~NN.png + caption.txt (예: content/_samples/템플릿v4_답부터/실사판/posts/T-1853)

실제 게시에 필요한 것(운영자 준비): 인스타 프로페셔널(비즈니스·크리에이터) 계정, 연결된 Meta 앱,
  환경변수 IG_USER_ID, 그리고 graph.facebook.com 접근 + 토큰(세션 네트워크 비밀로 저장. 코드에 토큰 안 씀)
되돌릴 수 없는 일이므로 승인(approve) 없이는 --live가 거부된다 (CLAUDE.md 8번).
"""
import argparse, csv, hashlib, json, os, re, subprocess, sys, time, urllib.parse, urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from common import lint_text  # noqa: E402

QUEUE = ROOT / "content" / "publish_queue.csv"
COLS = ["게시물", "단계", "시각", "승인자", "지문", "미디어ID", "메모"]
REPO = os.environ.get("IG_REPO", "heliblue/product-lecture-builder")
API = os.environ.get("IG_API", "https://graph.facebook.com/v21.0")
# Meta 문서 기준 규격(바뀔 수 있음: 실패 시 오류 메시지를 그대로 장부에 남긴다)
LIM = dict(min_items=2, max_items=10, caption=2200, tags=30, mentions=20, mb=8)


def imgs(d: Path, ext="png"):
    return sorted(p for p in d.glob(f"[0-9][0-9].{ext}"))


def check(d: Path) -> list[str]:
    from PIL import Image
    errs, P = [], imgs(d)
    if not (LIM["min_items"] <= len(P) <= LIM["max_items"]):
        errs.append(f"장수 {len(P)}장: 2~10장이어야 함")
    for p in P:
        with Image.open(p) as im: w, h = im.size
        if (w, h) != (1080, 1350):
            errs.append(f"{p.name}: {w}x{h} (1080x1350 아님)")
    cap_p = d / "caption.txt"
    if not cap_p.exists():
        return errs + ["caption.txt 없음"]
    cap = cap_p.read_text(encoding="utf-8")
    if len(cap) > LIM["caption"]: errs.append(f"캡션 {len(cap)}자: 2200자 초과")
    if len(re.findall(r"#\w+", cap)) > LIM["tags"]: errs.append("해시태그 30개 초과")
    if len(re.findall(r"@\w+", cap)) > LIM["mentions"]: errs.append("멘션 20개 초과")
    for must, why in [("출처", "출처 줄"), ("반대로 볼 점", "반대 근거"), ("사진:", "사진 출처(CC BY 표기 의무)")]:
        if must not in cap: errs.append(f"캡션에 {why} 없음")
    aff = bool(re.search(r"(coupang|link\.|제휴|파트너스)", cap))
    errs += [f"캡션 {e}" for e in lint_text(cap, affiliate=aff, has_source="출처" in cap)]
    return errs


def export(d: Path):
    from PIL import Image
    out = d / "upload"; out.mkdir(exist_ok=True)
    for p in imgs(d):
        Image.open(p).convert("RGB").save(out / f"{p.stem}.jpg", quality=92, optimize=True)
    for j in imgs(out, "jpg"):
        if j.stat().st_size > LIM["mb"] * 1024 * 1024: raise SystemExit(f"{j.name} 8MB 초과")
    return imgs(out, "jpg")


def fingerprint(d: Path) -> str:
    h = hashlib.sha256()
    for j in imgs(d / "upload", "jpg"): h.update(j.read_bytes())
    h.update((d / "caption.txt").read_bytes())
    return h.hexdigest()[:16]


def log(post, step, **kw):
    new = not QUEUE.exists()
    with QUEUE.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, COLS)
        if new: w.writeheader()
        w.writerow({"게시물": post, "단계": step, "시각": datetime.now().strftime("%Y-%m-%d %H:%M"), **kw})


def rows(post=None):
    if not QUEUE.exists(): return []
    r = list(csv.DictReader(QUEUE.open(encoding="utf-8")))
    return [x for x in r if post in (None, x["게시물"])]


def public_urls(d: Path) -> list[str]:
    """이미지 공개 주소: 공개 저장소의 커밋 고정 주소(나중에 파일이 바뀌어도 같은 그림이 올라감)."""
    rel = [j.relative_to(ROOT).as_posix() for j in imgs(d / "upload", "jpg")]
    dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--", *rel], capture_output=True, text=True).stdout
    if dirty.strip(): raise SystemExit("upload/ 이미지가 커밋 안 됨 → 커밋·푸시 후 다시")
    sha = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    base = os.environ.get("IG_IMG_BASE", f"https://raw.githubusercontent.com/{REPO}/{sha}/")
    return [base + urllib.parse.quote(r) for r in rel]


class Graph:
    def __init__(self, api=API, user=None, sleep=time.sleep):
        self.api, self.user, self.sleep = api, user or os.environ.get("IG_USER_ID", ""), sleep
        # 실제 토큰은 세션 프록시가 넣는다. 로컬 실행이면 IG_TOKEN 환경변수
        self.tok = os.environ.get("IG_TOKEN", "proxy-injects")

    def call(self, method, path, **params):
        last = None
        for a in range(4):  # 일시 오류(5xx·네트워크)만 재시도, 4xx는 바로 멈춤
            data = urllib.parse.urlencode(params).encode() if method == "POST" else None
            url = f"{self.api}/{path}" + ("" if method == "POST" else "?" + urllib.parse.urlencode(params))
            req = urllib.request.Request(url, data=data, method=method, headers={"Authorization": f"Bearer {self.tok}"})
            try:
                with urllib.request.urlopen(req, timeout=60) as r: return json.loads(r.read())
            except urllib.error.HTTPError as e:
                body = e.read().decode(errors="replace")[:300]
                if e.code < 500: raise RuntimeError(f"{e.code} {body}")
                last = f"{e.code} {body}"
            except urllib.error.URLError as e:
                last = str(e)
            self.sleep(2 ** a)
        raise RuntimeError(f"재시도 4회 실패: {last}")

    def wait(self, cid, tries=30):
        for _ in range(tries):
            s = self.call("GET", cid, fields="status_code").get("status_code")
            if s == "FINISHED": return
            if s in ("ERROR", "EXPIRED"): raise RuntimeError(f"컨테이너 {cid} 상태 {s}")
            self.sleep(5)
        raise RuntimeError(f"컨테이너 {cid} 처리 시간 초과")

    def publish_carousel(self, urls, caption):
        lim = self.call("GET", f"{self.user}/content_publishing_limit", fields="quota_usage,config")
        cfg = (lim.get("data") or [{}])[0]
        if cfg.get("config", {}).get("quota_total") and cfg.get("quota_usage", 0) >= cfg["config"]["quota_total"]:
            raise RuntimeError("24시간 게시 한도 도달")
        kids = []
        for u in urls:
            c = self.call("POST", f"{self.user}/media", image_url=u, is_carousel_item="true")["id"]
            self.wait(c); kids.append(c)
        cid = self.call("POST", f"{self.user}/media", media_type="CAROUSEL", children=",".join(kids), caption=caption)["id"]
        self.wait(cid)
        return self.call("POST", f"{self.user}/media_publish", creation_id=cid)["id"]


def url_ok(u):
    try:
        with urllib.request.urlopen(urllib.request.Request(u, method="HEAD"), timeout=30) as r:
            return r.status == 200 and "jpeg" in r.headers.get("Content-Type", "")
    except Exception:
        return False


def publish(d: Path, live: bool, graph=None):
    post = d.name
    if any(r["단계"] == "게시됨" for r in rows(post)):
        print(f"{post}: 이미 게시됨 → 중복 게시 막음"); return "skip"
    errs = check(d)
    if errs: raise SystemExit("점검 실패:\n- " + "\n- ".join(errs))
    if not imgs(d / "upload", "jpg"): export(d)
    fp = fingerprint(d)
    ok = [r for r in rows(post) if r["단계"] == "승인" and r["지문"] == fp]
    urls = public_urls(d)
    bad = [u for u in urls if not url_ok(u)]
    cap = (d / "caption.txt").read_text(encoding="utf-8")
    plan = f"{post}: 이미지 {len(urls)}장, 캡션 {len(cap)}자, 지문 {fp}, 승인 {'있음' if ok else '없음'}, 주소 확인 {len(urls)-len(bad)}/{len(urls)}"
    if not live:
        print("[시험 실행] " + plan); [print("  ", u) for u in urls]; return "dry"
    if not ok: raise SystemExit("승인 없음 또는 승인 뒤 파일이 바뀜 → approve 다시 (게시 안 함)")
    if bad: raise SystemExit("공개 주소 열림 실패: " + bad[0])
    g = graph or Graph()
    if not g.user: raise SystemExit("IG_USER_ID 없음")
    log(post, "게시 시작", 지문=fp)
    try:
        mid = g.publish_carousel(urls, cap)
    except Exception as e:
        log(post, "실패", 지문=fp, 메모=str(e)[:200]); raise
    log(post, "게시됨", 지문=fp, 미디어ID=mid); print(f"{post}: 게시됨 {mid}"); return mid


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cmd"); ap.add_argument("dir", nargs="?")
    ap.add_argument("--by"); ap.add_argument("--live", action="store_true"); a = ap.parse_args()
    d = Path(a.dir).resolve() if a.dir else None
    if a.cmd == "check":
        e = check(d); print("통과" if not e else "문제:\n- " + "\n- ".join(e)); sys.exit(1 if e else 0)
    if a.cmd == "export": print(*[p.name for p in export(d)])
    if a.cmd == "approve":
        if not a.by: raise SystemExit("--by 운영자이름 필요")
        e = check(d)
        if e: raise SystemExit("점검 실패라 승인 불가:\n- " + "\n- ".join(e))
        export(d); fp = fingerprint(d); log(d.name, "승인", 승인자=a.by, 지문=fp); print(f"승인 기록 {fp}")
    if a.cmd == "publish": publish(d, a.live)
    if a.cmd == "status":
        for r in rows(): print(r)


if __name__ == "__main__":
    main()
