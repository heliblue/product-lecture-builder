"""원고 수정 패치 적용: patches/p*.json = {ID: {"카드번호": {필드: 값}, "caption": ..., "counter": ..., "title": ...}}"""
import json, glob
from pathlib import Path
B = Path(__file__).resolve().parents[1]
patch = {}
for p in sorted(glob.glob(str(B / "patches" / "p*.json"))):
    for k, v in json.load(open(p, encoding="utf-8")).items():
        patch.setdefault(k, {}).update(v)
n = 0
for f in sorted((B / "scripts").glob("*.json")):
    d = json.load(open(f, encoding="utf-8"))
    for s in d:
        for key, val in patch.get(s["id"], {}).items():
            if key.isdigit():
                s["cards"][int(key) - 1].update(val)
            else:
                s[key] = val
            n += 1
    import re
    for s in d:  # 공개 글에 남은 작업 메모 정리
        for k in ("caption", "counter"):
            s[k] = re.sub(r"\(재확인, ([^)]*)\)", r"(\1)", s[k])
            s[k] = re.sub(r"\s?\(재확인\)", "", s[k])
    json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("적용", n, "건,", len(patch), "편")
