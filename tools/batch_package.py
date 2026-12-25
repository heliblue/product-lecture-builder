"""소재 → 게시 대기 묶음 일괄 생성기 (루프 A 개선 목표 작업, 2026-12-25)

입력
  content/x100k/pool.json      장부에서 관문 통과·생존 소재만 뽑은 목록(장부 원본은 고치지 않음)
  content/x100k/scripts/*.json 소재별 원고(카드 5장 문구 + 캡션 + 반대로 볼 점)
출력 (소재마다 content/x100k/packages/<ID>/)
  01~05.png    1080x1350 카드(확정 형식: 흰 바탕, 검정 상황 줄 + 빨강 펀치 줄, 장당 숫자 1개 이하)
  caption.txt  인스타 캡션(본문 → 반대로 볼 점 → 출처 → 태그)
  threads.txt  쓰레드 글
  check.md     자동 점검 결과
그리고 content/x100k/점검요약.csv

자동 점검
  1. 효능 단정 표현(common.lint_text)
  2. 숫자 대조: 카드·캡션에 나온 숫자가 장부 행(사실·혜택숫자·주제 등)에 있는가 → 없으면 '지어낸 숫자 의심'
  3. 장당 숫자 1개 이하(확정 형식)
  4. 반대로 볼 점·출처 줄이 있는가
  5. 글자 길이(한 줄에 들어가는가)

사용
  python3 tools/batch_package.py            # 전부
  python3 tools/batch_package.py T-1853     # 하나
  python3 tools/batch_package.py --no-png   # 점검만(빠름)
게시는 하지 않는다. 운영자가 확인한 뒤 직접 올린다.
"""
import csv
import json
import re
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from common import DISCLOSURE, lint_text  # noqa: E402

BASE = ROOT / "content" / "x100k"
FONTS = ROOT / "tools" / "fonts"
HEAVY = str(FONTS / "BlackHanSans-Regular.ttf")
BODY = str(FONTS / "Pretendard-Bold.otf")
W, H = 1080, 1350
RED = (229, 57, 53)
INK = (25, 25, 25)
GRAY = (150, 150, 150)
PAPER = (250, 247, 240)
SUBST = {"·": ", ", "…": "...", "—": "-", "‘": "'", "’": "'", "“": '"', "”": '"', "℃": "도", "×": "x", "~": "~"}
ZONE = {"1": "안 찾아간 돈", "2": "기본값 바꾸기", "3": "새는 돈", "4": "무료 공공 서비스", "5": "숨은 기능",
        "6": "순서 하나 바꾸기", "7": "몸이 바로 아는 것", "8": "와 진짜? 과학", "9": "음식, 주방", "10": "경제 상식",
        "11": "사람 사이"}
NUM = re.compile(r"\d[\d,\.]*")
# 범위·분수·날짜·큰 수(10~15, 1/12, 1월 3일, 1억 4,710만)는 숫자 하나로 센다
EXPR = re.compile(r"\d[\d,\.]*(?:\s*(?:~|/|년\s*|월\s*|억\s*|천\s*|만\s*)\d[\d,\.]*)*")


def clean(s):
    for a, b in SUBST.items():
        s = s.replace(a, b)
    return s.replace(" ,", ",")


def font(p, s):
    return ImageFont.truetype(p, s)


def fit(d, s, p, size, maxw, mins=44):
    while size > mins and d.textlength(s, font=font(p, size)) > maxw:
        size -= 4
    return font(p, size)


def ctext(d, y, s, f, fill):
    d.text((W / 2 - d.textlength(s, font=f) / 2, y), s, font=f, fill=fill)


def wrap(d, s, f, maxw):
    out, line = [], ""
    for w in s.split(" "):
        t = (line + " " + w).strip()
        if d.textlength(t, font=f) > maxw and line:
            out.append(line)
            line = w
        else:
            line = t
    return out + [line]


def big_mark(d, text, n, total):
    """그림 자리: 그림 대신 큰 낱말을 라인아트 상자 안에 둔다(그림은 운영자 승인 후 생성)."""
    d.rounded_rectangle([140, 200, 940, 840], radius=90, fill=PAPER, outline=INK, width=7)
    t = clean(text)
    lines = t.split("|")
    size = 220 if len(lines) == 1 else 160
    f = font(HEAVY, size)
    while size > 80 and max(d.textlength(x, font=f) for x in lines) > 700:
        size -= 10
        f = font(HEAVY, size)
    lh = size * 1.15
    y = 520 - lh * len(lines) / 2
    for x in lines:
        ctext(d, y, x, f, RED if n in (1, total) else INK)
        y += lh
    # 손그림 느낌 밑줄 두 줄
    d.line([300, 790, 780, 780], fill=RED, width=10)
    d.line([340, 812, 740, 806], fill=RED, width=6)


STYLE = ("Minimal black line art illustration, single-weight clean ink outlines, white background, "
         "one small red accent only, friendly simple people with round faces, no shading, no gradients, "
         "no text, no letters, no numbers, no logos, square-ish 5:4 composition, lots of white space.")


def prompt_for(c, title):
    """카드 한 장의 그림 생성 프롬프트(운영자가 이미지 도구에 붙여 넣는 용도). 사실 주장은 넣지 않는다."""
    return (f"{STYLE} Scene (Korean context): '{clean(c['line'])}' → '{clean(c['punch'])}'. "
            f"Key prop that explains it at a glance: {clean(c.get('big') or title)}. Topic: {title}.")


def paste_illust(im, path):
    """illust/0N.png가 있으면 그림 자리(800x640)에 맞춰 넣는다."""
    il = Image.open(path).convert("RGB")
    il.thumbnail((800, 640))
    im.paste(il, (540 - il.width // 2, 520 - il.height // 2))


def card(c, n, total, zone, illust=None):
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    if illust and illust.exists():
        paste_illust(im, illust)
    else:
        big_mark(d, c.get("big") or str(n), n, total)
    line, punch = clean(c["line"]), clean(c["punch"])
    lf = font(BODY, 64)
    lines = wrap(d, line, lf, W - 140)
    if len(lines) > 1:
        lf = fit(d, line, BODY, 64, W - 120, 40)
        lines = [line] if d.textlength(line, font=lf) <= W - 120 else wrap(d, line, font(BODY, 52), W - 140)[:2]
        if len(lines) > 1:
            lf = font(BODY, 52)
    y = 905 if len(lines) == 1 else 880
    for x in lines:
        ctext(d, y, x, lf, INK)
        y += lf.size + 12
    pl = punch.split("|")
    pf = font(HEAVY, 96)
    while pf.size > 56 and max(d.textlength(x, font=pf) for x in pl) > W - 100:
        pf = font(HEAVY, pf.size - 4)
    y = max(y + 20, 1010)
    for x in pl:
        ctext(d, y, x, pf, RED)
        y += pf.size + 10
    sf = font(BODY, 28)
    src = clean(c.get("src", ""))
    if src:
        ctext(d, 1250, wrap(d, src, sf, W - 100)[0], sf, GRAY)
    d.text((W - 140, 50), f"{n}/{total}", font=font(BODY, 30), fill=GRAY)
    return im, d


def ledger_text(row):
    return " ".join(row.get(k, "") for k in ("주제", "통념", "사실", "행동", "혜택숫자", "훅", "적용대상"))


def nums(s):
    out = []
    for m in NUM.findall(s):
        m = m.rstrip(".,")
        if m:
            out.append(m.replace(",", ""))
    return out


def check(sc, row, imgs_d=None):
    probs = []
    cards = sc["cards"]
    if len(cards) != 5:
        probs.append(f"카드 수 {len(cards)} (5장이어야 함)")
    led = ledger_text(row).replace(",", "")
    led_nums = set(nums(led))
    allow = set(str(x) for x in sc.get("allow_nums", [])) | {"112", "119"}  # 긴급전화 번호는 수치 주장이 아님
    for i, c in enumerate(cards, 1):
        txt = f"{c['line']} {c['punch']} {c.get('big', '')}"
        exprs = sorted(set(e.strip() for e in EXPR.findall(f"{c['line']} {c['punch']}")))
        if len(exprs) > 1:
            probs.append(f"{i}장: 숫자 {len(exprs)}개({', '.join(exprs)}) → 장당 1개 이하")
        for x in sorted(set(nums(txt))):
            if x not in led_nums and x not in allow and x not in led:
                probs.append(f"{i}장: 숫자 '{x}'가 장부 행에 없음 → 지어낸 숫자 의심")
    cap = sc["caption"] + "\n" + sc["counter"]
    for x in sorted(set(nums(cap))):
        if x not in led_nums and x not in allow and x not in led:
            probs.append(f"캡션: 숫자 '{x}'가 장부 행에 없음")
    body = "\n".join(f"{c['line']}\n{c['punch']}" for c in cards) + "\n" + cap
    probs += lint_text(body.replace("|", " "), affiliate=sc.get("affiliate", False), has_source=True)
    if not sc["counter"].strip():
        probs.append("반대로 볼 점 없음")
    if not row.get("출처URL", "").strip():
        probs.append("장부 출처 URL 없음")
    for k in ("caption", "counter"):
        if re.search(r"재확인 결과|\(재확인|카드에는|카드에서|장부|적지 않았|쓰지 않았|적었어요|확인 필요\)|원문확인|2차출처", sc.get(k, "")):
            probs.append(f"{k}: 작업 메모 노출(재확인·카드에는·장부)")
    for i, c in enumerate(cards, 1):
        if c.get("big", "").strip() == "반전":
            probs.append(f"{i}장: 큰 글자가 '반전'(공식 반복) → 내용 낱말로")
        if c.get("big", "").strip() and not re.match(r"^[\d.,%]+", c["big"]) and c.get("big", "").strip() == c["punch"].strip():
            probs.append(f"{i}장: 큰 글자와 펀치 줄이 같음")
        if re.search(r"(오늘|그날|이번|내일|다음)\s*(바로|밤|저녁|주|달|연말|모임|주유|비행|눈)|^\d+분$|^\d+분이면|바로$", c.get("src", "").strip()):
            probs.append(f"{i}장: 출처 자리에 출처 아닌 문구 '{c.get('src')}'")
        if len(c["punch"].replace("|", "")) > 22:
            probs.append(f"{i}장: 펀치 줄 {len(c['punch'])}자(22자 이하 권장)")
        if len(c["line"]) > 30:
            probs.append(f"{i}장: 상황 줄 {len(c['line'])}자(30자 이하 권장)")
    return probs


# 내부 검증상태 라벨은 독자에게 보이지 않게 바꾼다
SRC_LABEL = {"원문확인": "출처:", "2차출처": "출처(원문을 인용한 자료):", "보도2곳일치": "출처(보도):"}


def caption_text(sc, row):
    urls = row.get("출처URL", "").split()
    parts = []
    if sc.get("affiliate"):
        parts += [sc["caption"].split("\n")[0], DISCLOSURE, ""]
        parts += sc["caption"].split("\n")[1:]
    else:
        parts += [sc["caption"]]
    parts += ["", "반대로 볼 점: " + sc["counter"], "",
              sc.get("src_note") or SRC_LABEL.get(row.get("검증상태", ""), "출처:")]
    parts += [f"- {u}" for u in urls]
    parts += ["", " ".join("#" + t for t in sc.get("tags", []))]
    return "\n".join(parts).strip() + "\n"


def threads_text(sc):
    lines = [sc["cards"][0]["line"] + " " + sc["cards"][0]["punch"].replace("|", " "), ""]
    for c in sc["cards"][1:]:
        lines.append(f"{c['line']} {c['punch'].replace('|', ' ')}")
    lines += ["", "반대로 볼 점: " + sc["counter"], "", sc.get("question", "너는 알고 있었어?")]
    return "\n".join(lines) + "\n"


def edge_ink(im):
    """글자 영역(아래쪽) 좌우 40px 띠에 잉크가 있으면 넘침으로 본다."""
    g = im.convert("L")
    return any(g.crop((a, 860, b, 1300)).getextrema()[0] < 200 for a, b in ((0, 40), (W - 40, W)))


def build(sc, row, png=True):
    out = BASE / "packages" / sc["id"]
    out.mkdir(parents=True, exist_ok=True)
    zone = ZONE.get(str(row.get("구역", "")), "")
    if png:
        ims = []
        for n, c in enumerate(sc["cards"], 1):
            im, _ = card(c, n, len(sc["cards"]), zone, out / "illust" / f"{n:02d}.png")
            im.save(out / f"{n:02d}.png", optimize=True)
            if edge_ink(im):
                sc.setdefault("_render_probs", []).append(f"{n}장: 글자가 가장자리까지 넘침")
            ims.append(im)
        sheet = Image.new("RGB", (5 * 216 + 60, 290), "white")
        for i, im in enumerate(ims):
            sheet.paste(im.resize((216, 270)), (10 + i * 226, 10))
        sheet.save(out / "한눈에보기.png", optimize=True)
    (out / "caption.txt").write_text(caption_text(sc, row), encoding="utf-8")
    pm = [f"# {sc['id']} 그림 프롬프트", "", "만든 그림을 이 폴더의 illust/01.png~05.png로 넣고 다시 돌리면 상자 대신 그림이 들어갑니다.", ""]
    pm += [f"## {n:02d}\n{prompt_for(c, sc['title'])}\n" for n, c in enumerate(sc["cards"], 1)]
    (out / "prompts.md").write_text("\n".join(pm), encoding="utf-8")
    (out / "threads.txt").write_text(threads_text(sc), encoding="utf-8")
    probs = check(sc, row) + sc.pop("_render_probs", [])
    md = [f"# {sc['id']} {sc['title']} — 자동 점검", "",
          f"- 장부 점수 {row.get('점수')} / 검증상태 {row.get('검증상태')} / 구역 {row.get('구역')} {zone}",
          f"- 결과: {'통과' if not probs else '문제 ' + str(len(probs)) + '건'}", ""]
    md += [f"- [ ] {p}" for p in probs] or ["- 자동 점검 문제 없음"]
    md += ["", "## 사람이 볼 것(자동 판정 안 함)",
           "- [ ] 출처 URL을 열어 카드 문장과 같은 내용인지",
           "- [ ] 그림 자리(큰 낱말 상자)를 라인아트 그림으로 바꿀지",
           "- [ ] 게시 날짜(게시는 운영자가 직접)"]
    (out / "check.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return probs


def load_pool():
    return {r["ID"]: r for r in json.loads((BASE / "pool.json").read_text(encoding="utf-8"))}


def load_scripts():
    res = {}
    for p in sorted((BASE / "scripts").glob("*.json")):
        data = json.loads(p.read_text(encoding="utf-8"))
        for sc in (data if isinstance(data, list) else [data]):
            res[sc["id"]] = sc
    return res


def main(argv):
    png = "--no-png" not in argv
    ids = [a for a in argv if a.startswith("T-")]
    pool, scripts = load_pool(), load_scripts()
    todo = [i for i in (ids or scripts) if i in scripts]
    t0 = time.perf_counter()
    rows = []
    for i in todo:
        probs = build(scripts[i], pool[i], png)
        rows.append({"ID": i, "주제": pool[i]["주제"], "문제수": len(probs), "문제": " / ".join(probs)})
    dt = time.perf_counter() - t0
    if not ids:
        with (BASE / "점검요약.csv").open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["ID", "주제", "문제수", "문제"])
            w.writeheader()
            w.writerows(rows)
    bad = [r for r in rows if r["문제수"]]
    missing = [i for i in pool if i not in scripts]
    print(f"묶음 {len(rows)}개 생성, {dt:.2f}초(편당 {dt / max(len(rows), 1):.3f}초), 문제 있는 묶음 {len(bad)}개, 원고 없는 소재 {len(missing)}개")
    for r in bad:
        print(" ", r["ID"], r["문제"])
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
