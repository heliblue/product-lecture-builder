# 원고 자동 검수: 금지어, 숫자 대조(장부 사실 문장), 글리프, 글자 수, 출처, 마지막 장 CTA
import csv, json, re, sys
from pathlib import Path
from PIL import ImageFont

ROOT = Path(__file__).resolve().parents[2]
LEDGER = {r["ID"]: r for r in csv.DictReader(open(ROOT / "data/pet_rounds/ideas.csv", encoding="utf-8-sig"))}
F = ROOT / "tools" / "fonts"
FONTS = [ImageFont.truetype(str(F / n), 60) for n in ("BlackHanSans-Regular.ttf", "Pretendard-Bold.otf", "Pretendard-Regular.otf")]
BANNED = ["좋아진다", "좋아져", "예방된", "예방해", "치료된", "치료해", "낫는", "나아진", "완치", "효과가 있", "효과 있", "개선된", "개선돼", "무조건", "100%", "확실히", "반드시 낫"]

def missing_glyphs(s, k):
    if k == "caption": return []
    fs = [FONTS[0]] if k in ("title", "punch", "badge", "icon") else [FONTS[1]] if k in ("setup", "sub") else [FONTS[2]]
    bad = set()
    for ch in set(s):
        if ch.isspace(): continue
        for f in fs:
            try:
                if f.getmask(ch).getbbox() is None and ch not in " ": bad.add(ch)
            except Exception: bad.add(ch)
    return sorted(bad)

def nums(s): return re.findall(r"\d+(?:[.,]\d+)?", s)

def check(path):
    s = json.load(open(path, encoding="utf-8")); r = LEDGER.get(s["id"], {})
    ref = " ".join(r.get(k, "") for k in ("주제", "통념", "사실", "행동", "훅", "혜택숫자")) + " " + " ".join(s.get("allow_nums", []))
    refn = set(nums(ref)) | {n.replace(",", "") for n in nums(ref)} | set(re.findall(r"\d+", ref))
    out = {"id": s["id"], "title": s.get("title"), "cards": len(s["cards"]), "errors": [], "warns": [], "approval": s.get("approval", [])}
    texts = []
    for i, c in enumerate(s["cards"], 1):
        for k in ("title", "sub", "setup", "punch", "badge", "src"):
            v = c.get(k)
            if v: texts.append((i, "title" if (k == "sub" and c.get("kind") == "cover") else k, v))
        ic = c.get("icon") or {}
        for k in ("v", "a", "b"):
            if ic.get(k): texts.append((i, "icon", str(ic[k])))
        for it in ic.get("items", []): texts.append((i, "icon", it))
    texts.append((0, "caption", s.get("caption", "")))
    for i, k, v in texts:
        for b in BANNED:
            if b in v: out["errors"].append(f"{i}장 {k}: 금지어 '{b}'")
        for n in nums(v):
            if k == "src": continue
            if not re.search(r"(?<!\d)" + re.escape(n) + r"(?!\d)", ref) and n.replace(",", "") not in refn and n not in s.get("allow_nums", []):
                out["errors"].append(f"{i}장 {k}: 숫자 '{n}'이 장부 사실 문장에 없음")
        if k not in ("src", "caption"):
            for w in re.findall(r"[A-Za-z][A-Za-z.]+", v):
                if w.lower() not in ref.lower() and w not in ("OK", "ON", "kcal", "kg", "g", "X"):
                    out["errors"].append(f"{i}장 {k}: 영문 단어 '{w}'가 장부에 없음(근거 밖 내용 의심)")
        mg = missing_glyphs(v, k)
        if mg: out["errors"].append(f"{i}장 {k}: 폰트에 없는 글자 {mg}")
        if k == "punch" and len(v) > 22: out["warns"].append(f"{i}장 punch {len(v)}자(22자 초과, 글자 작아짐)")
        if k == "title" and len(v) > 24: out["warns"].append(f"표지 제목 {len(v)}자(24자 초과)")
    if not any(c.get("src") for c in s["cards"]): out["errors"].append("출처 줄이 있는 장이 없음")
    if s["cards"][0].get("kind") != "cover": out["errors"].append("1장이 표지가 아님")
    if not s["cards"][0].get("badge"): out["warns"].append("표지 배지 없음")
    if "?" not in s["cards"][0].get("title", ""): out["warns"].append("표지 제목에 물음표 없음(훅)")
    last = s["cards"][-1]
    if last.get("src"): out["warns"].append("마지막 장에 출처(행동 유도 1개 원칙)")
    if r.get("검증상태", "").startswith("보도") and not s.get("approval"): out["errors"].append("보도 근거인데 승인 항목 없음")
    out["status"] = "보류" if out["errors"] else ("승인 필요" if out["approval"] else "통과")
    return out

if __name__ == "__main__":
    res = [check(p) for p in sys.argv[1:]]
    for o in res:
        print(o["id"], o["status"], len(o["errors"]), "err", len(o["warns"]), "warn")
        for e in o["errors"]: print("  E", e)
        for w in o["warns"]: print("  W", w)
    json.dump(res, open(Path(__file__).parent / "check_result.json", "w"), ensure_ascii=False, indent=1)
