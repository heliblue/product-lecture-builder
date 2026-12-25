# 원고(JSON) → 1080x1350 카드 N장 + sheet.png. P-0011 최종 포맷(검정·노랑, 상단 띠, 순번, 화살표, 출처 한 줄)
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

F = Path(__file__).resolve().parents[2] / "tools" / "fonts"
HEAVY, BOLD, REG = str(F / "BlackHanSans-Regular.ttf"), str(F / "Pretendard-Bold.otf"), str(F / "Pretendard-Regular.otf")
W, H, M = 1080, 1350, 80
BG, FG, AC = (18, 18, 18), (245, 245, 245), (255, 210, 0)
DIM = (150, 150, 150)
HANDLE, SERIES = "@계정아이디", "반려동물 와 진짜?"
_fc = {}
LAYOUT_WARN = []
def font(p, s):
    k = (p, int(s))
    if k not in _fc: _fc[k] = ImageFont.truetype(p, int(s))
    return _fc[k]
def tw(d, s, f): return d.textlength(s, font=f)

def wrap(d, s, f, maxw):
    words, lines, cur = s.split(" "), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if tw(d, t, f) <= maxw: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    # 고아 단어 방지: 마지막 줄이 한 단어면 앞 줄과 균형
    if len(lines) >= 2 and " " not in lines[-1] and len(lines[-1]) <= 3:
        prev = lines[-2].split(" ")
        if len(prev) > 1: lines[-2], lines[-1] = " ".join(prev[:-1]), prev[-1] + " " + lines[-1]
    return lines

def balanced(d, s, f, maxw, nlines):
    """단어를 nlines줄로 나눌 때 가장 긴 줄이 가장 짧아지게(들쭉날쭉 최소)"""
    ws = s.split(" "); n = len(ws)
    if nlines <= 1 or n <= 1: return [s] if tw(d, s, f) <= maxw else None
    best = None
    import itertools
    for cuts in itertools.combinations(range(1, n), nlines - 1):
        parts, prev = [], 0
        for c in list(cuts) + [n]: parts.append(" ".join(ws[prev:c])); prev = c
        widths = [tw(d, p, f) for p in parts]
        if max(widths) > maxw: continue
        bad_cut = sum(1 for p in parts[:-1] if "," in s and not p.endswith(","))
        bad_cut += sum(1 for p in parts[1:] if p.split(" ")[0] in ("데", "것", "수", "때", "거", "게", "중", "적", "뿐", "만큼"))
        # 꾸미는 말(이 카드, 온 집, 안 돼, 두 번)이 줄 끝에 홀로 남으면 감점
        bad_cut += sum(1 for p in parts[:-1] if p.split(" ")[-1] in ("이", "그", "저", "온", "안", "못", "더", "꼭", "한", "두", "세", "네", "몇", "새", "각", "매", "이런", "그런", "저런", "=", "+", "×"))
        bad_cut += sum(1 for p in parts[1:] if p[:1] in "=+×")  # 기호로 시작하는 줄 감점
        # 줄 끝이 한 글자 단어로 끝나면 약하게 감점('이어폰 끼고도 개 / 짖는 걸' → '이어폰 끼고도 / 개 짖는 걸')
        bad_cut += sum(0.5 for p in parts[:-1] if len(p.split(" ")[-1]) == 1 and not p.endswith((",", "?")))
        # '개,'처럼 두 글자 이하 한 줄은 크게 감점(쉼표 규칙보다 우선)
        bad_cut += sum(2 for p in parts if len(p.replace(",", "").strip()) <= 2 and " " not in p)
        score = (bad_cut, max(widths), max(widths) - min(widths))
        if best is None or score < best[0]: best = (score, parts)
    return best[1] if best else None

def fit(d, s, path, size, maxw, max_lines, min_size):
    while size >= min_size:
        f = font(path, size)
        for nl in range(1, max_lines + 1):
            if len(s.split(" ")) > 12: break
            ls = balanced(d, s, f, maxw, nl)
            if ls: return f, ls
        size -= 4
    f = font(path, min_size); return f, wrap(d, s, f, maxw)

def center(d, y, ls, f, fill, gap=1.22):
    lh = f.size * gap
    for l in ls:
        if tw(d, l, f) > W - 2 * M + 4: LAYOUT_WARN.append(f"가로 넘침: '{l}'")
        d.text(((W - tw(d, l, f)) / 2, y), l, font=f, fill=fill); y += lh
    return y

def icon(d, ic, cx, cy):
    """아이콘: 큰 글자 카드(숫자·단어) 또는 기호. ic = {'t': 'big', 'v': '2m'} 등"""
    t, v = ic.get("t", "big"), str(ic.get("v", "?"))
    if t == "big":
        f = font(HEAVY, 190 if len(v) <= 3 else 150 if len(v) <= 5 else 110)
        w = max(tw(d, v, f) + 120, 360)
        d.rounded_rectangle([cx - w / 2, cy - 150, cx + w / 2, cy + 150], radius=40, outline=FG, width=8)
        d.text((cx - tw(d, v, f) / 2, cy - f.size * 0.62), v, font=f, fill=AC)
    elif t == "check":
        items = ic.get("items", [])[:4]
        bw, bh = 520, 90 * len(items) + 60
        d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], radius=30, outline=FG, width=8)
        f = font(HEAVY, 56); y = cy - bh / 2 + 40
        for it in items:
            d.rounded_rectangle([cx - bw / 2 + 40, y, cx - bw / 2 + 92, y + 52], radius=8, outline=AC, width=7)
            d.line([(cx - bw / 2 + 50, y + 26), (cx - bw / 2 + 64, y + 42), (cx - bw / 2 + 86, y + 10)], fill=AC, width=8)
            d.text((cx - bw / 2 + 120, y - 4), it, font=f, fill=FG); y += 90
    elif t == "q":
        d.ellipse([cx - 150, cy - 150, cx + 150, cy + 150], outline=FG, width=8)
        f = font(HEAVY, 220); d.text((cx - tw(d, "?", f) / 2, cy - 140), "?", font=f, fill=AC)
    elif t == "warn":
        d.polygon([(cx, cy - 160), (cx + 180, cy + 140), (cx - 180, cy + 140)], outline=FG, width=8)
        f = font(HEAVY, 200); d.text((cx - tw(d, "!", f) / 2, cy - 110), "!", font=f, fill=AC)
    elif t == "vs":
        a, b = ic.get("a", "전"), ic.get("b", "후")
        f = font(HEAVY, 72)
        for k, (s, col) in enumerate(((a, DIM), (b, AC))):
            x0 = cx - 400 + k * 440
            d.rounded_rectangle([x0, cy - 120, x0 + 360, cy + 120], radius=30, outline=col, width=8)
            ff, ls = fit(d, s, HEAVY, 72, 300, 2, 40)
            yy = cy - len(ls) * ff.size * 0.6
            for l in ls: d.text((x0 + 180 - tw(d, l, ff) / 2, yy), l, font=ff, fill=col); yy += ff.size * 1.15
        d.polygon([(cx - 20, cy - 30), (cx + 20, cy), (cx - 20, cy + 30)], fill=FG)
    elif t in ("dog", "cat"):
        s = 1.0
        if t == "cat":
            for sg in (-1, 1): d.polygon([(cx+sg*120, cy-50), (cx+sg*95, cy-175), (cx+sg*30, cy-95)], fill=BG, outline=FG, width=8)
            d.ellipse([cx-140, cy-120, cx+140, cy+130], fill=BG, outline=FG, width=8)
            for ex in (-55, 55): d.arc([cx+ex-22, cy-5, cx+ex+22, cy+30], 200, 340, fill=AC, width=8)
            d.polygon([(cx-14, cy+45), (cx+14, cy+45), (cx, cy+62)], fill=AC)
            for sg in (-1, 1):
                for k in (-1, 1): d.line([(cx+sg*60, cy+60+k*12), (cx+sg*170, cy+50+k*30)], fill=FG, width=4)
        else:
            for sg in (-1, 1): d.ellipse([cx+sg*140-45, cy-110, cx+sg*140+45, cy+70], fill=BG, outline=FG, width=8)
            d.ellipse([cx-130, cy-120, cx+130, cy+130], fill=BG, outline=FG, width=8)
            for ex in (-50, 50): d.ellipse([cx+ex-16, cy-20, cx+ex+16, cy+12], fill=AC)
            d.ellipse([cx-28, cy+35, cx+28, cy+75], fill=AC)
            d.arc([cx-40, cy+60, cx+40, cy+110], 20, 160, fill=FG, width=6)
    elif t == "phone":
        d.rounded_rectangle([cx - 110, cy - 190, cx + 110, cy + 190], radius=30, outline=FG, width=8)
        s = v; sz = 80  # 잘라 쓰지 않음(예전 v[:4]가 "4, 9월"을 "4, 9"로 잘랐음)
        while sz > 36 and tw(d, s, font(HEAVY, sz)) > 180: sz -= 4  # 휴대폰 테두리(폭 220) 안에 들어가게
        f = font(HEAVY, sz); d.text((cx - tw(d, s, f) / 2, cy - 10 - sz / 2), s, font=f, fill=AC)
        if tw(d, s, f) > 180: LAYOUT_WARN.append(f"휴대폰 그림 글자 넘침: {s}")
        d.ellipse([cx - 14, cy + 150, cx + 14, cy + 178], outline=FG, width=5)

def animal_of(meta):
    if meta.get("animal") in ("dog", "cat"):
        return meta["animal"]
    import json as _j
    txt = meta.get("title", "") + meta.get("caption", "") + _j.dumps(meta.get("cards", []), ensure_ascii=False)
    cat = txt.count("고양이") + txt.count("집사") + txt.count("냥")
    dog = txt.count("강아지") + txt.count("산책") + txt.count("개가") + txt.count("개는") + txt.count("개를") + txt.count("개도") + txt.count("견")
    return "cat" if cat > dog else "dog"

def card(c, i, n, meta):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    # 상단 띠
    d.rectangle([0, 0, W, 72], fill=AC)
    d.text((M - 30, 20), SERIES, font=font(BOLD, 30), fill=BG)
    d.text((W - M + 30 - tw(d, HANDLE, font(BOLD, 26)), 23), HANDLE, font=font(BOLD, 26), fill=BG)
    # 순번
    pn = f"{i}/{n}"; pf = font(BOLD, 28)
    d.rounded_rectangle([W - M - 70, 100, W - M, 144], radius=22, outline=FG, width=3)
    d.text((W - M - 35 - tw(d, pn, pf) / 2, 106), pn, font=pf, fill=FG)
    # 배지(표지만, 테두리형)
    if c.get("badge"):
        bf = font(HEAVY, 44); bw = tw(d, c["badge"], bf) + 56
        d.rounded_rectangle([M - 20, 100, M - 20 + bw, 166], radius=33, outline=FG, width=4)
        d.text((M + 8, 108), c["badge"], font=bf, fill=FG)
    maxw = W - 2 * M
    if c.get("kind") == "cover":
        if c.get("icon"): icon(d, c["icon"], W / 2, 340)
        f, ls = fit(d, c["title"], HEAVY, 140, maxw, 3, 84)
        y = 560 if c.get("icon") else 380
        y = center(d, y, ls, f, FG, 1.18)
        if y > 1150: LAYOUT_WARN.append(f"{i}장 표지 글이 아래로 넘침(y={int(y)})")
        if c.get("sub"):
            f2, l2 = fit(d, c["sub"], HEAVY, 76, maxw, 2, 50); center(d, y + 18, l2, f2, AC, 1.15)
    else:
        if not c.get("icon") and i < n and not meta.get("_animal_used"):
            c = dict(c, icon={"t": animal_of(meta)}); meta["_animal_used"] = True
        if c.get("icon"): icon(d, c["icon"], W / 2, 420)
        if c.get("icon"): y = 720
        else:  # 아이콘 없는 장은 글 덩어리를 세로 가운데로
            hh = 0
            if c.get("setup"): f1, l1 = fit(d, c["setup"], BOLD, 64, maxw, 2, 44); hh += len(l1) * f1.size * 1.22 + 10
            f2, l2 = fit(d, c["punch"], HEAVY, 96, maxw, 2, 60); hh += len(l2) * f2.size * 1.15 + 14
            if c.get("sub"): f3, l3 = fit(d, c["sub"], BOLD, 44, maxw, 2, 32); hh += len(l3) * f3.size * 1.22
            y = max(260, (1150 - 120 - hh) / 2 + 90)
        if c.get("setup"):
            f1, l1 = fit(d, c["setup"], BOLD, 64, maxw, 2, 44); y = center(d, y, l1, f1, FG) + 10
        f2, l2 = fit(d, c["punch"], HEAVY, 96, maxw, 2, 60); y = center(d, y, l2, f2, AC, 1.15) + 14
        if c.get("sub"):
            f3, l3 = fit(d, c["sub"], BOLD, 44, maxw, 2, 32); y = center(d, y, l3, f3, FG) + 6
        if y > 1150: LAYOUT_WARN.append(f"{i}장 본문이 출처 줄을 침범(y={int(y)})")
        if c.get("src"):
            f4, l4 = fit(d, "출처: " + c["src"], REG, 32, maxw, 1, 24); center(d, max(y, 1150), l4, f4, DIM)
    # 화살표(마지막 장 제외), 하단
    if i < n:
        d.ellipse([W - M - 60, 1190, W - M, 1250], fill=AC)
        d.line([(W - M - 44, 1220), (W - M - 16, 1220)], fill=BG, width=6)
        d.polygon([(W - M - 26, 1206), (W - M - 12, 1220), (W - M - 26, 1234)], fill=BG)
    d.line([(M - 30, 1270), (W - M + 30, 1270)], fill=(70, 70, 70), width=2)
    d.text((M - 30, 1285), SERIES, font=font(REG, 26), fill=DIM)
    if meta.get("affiliate"): d.text((W / 2 - 150, 1285), "이 게시물은 제휴 활동으로 수수료를 받을 수 있음", font=font(REG, 22), fill=DIM)
    return im

def build(script, out):
    s = json.load(open(script, encoding="utf-8")); out = Path(out); out.mkdir(parents=True, exist_ok=True)
    cs = s["cards"]; ims = []
    for i, c in enumerate(cs, 1):
        im = card(c, i, len(cs), s); im.save(out / f"{i:02d}.png"); ims.append(im)
    tw_, th = 360, 450; sheet = Image.new("RGB", (tw_ * len(ims) + 20 * (len(ims) + 1), th + 40), (235, 235, 235))
    for k, im in enumerate(ims): sheet.paste(im.resize((tw_, th)), (20 + k * (tw_ + 20), 20))
    sheet.save(out / "sheet.png")
    json.dump(LAYOUT_WARN, open(out / "layout.json", "w"), ensure_ascii=False)
    return len(ims), list(LAYOUT_WARN)

if __name__ == "__main__":
    print(build(sys.argv[1], sys.argv[2]))
