# 상태(state) → 카드 PNG. 템플릿 요소(상단 띠·순번·화살표·하단 아이디), 색 조합, 구도(글 위치·정렬·그림 크기)를 상태값대로 그림
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from engine import cards, PALETTES
F = Path(__file__).resolve().parents[3] / "tools" / "fonts"
HEAVY, BOLD, REG = str(F / "BlackHanSans-Regular.ttf"), str(F / "Pretendard-Bold.otf"), str(F / "Pretendard-Regular.otf")
W, H = 1080, 1350; HANDLE = "@계정아이디"; SERIES = "반려동물 와 진짜?"
def font(p, s): return ImageFont.truetype(p, int(s))
def mix(a, b, t): return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))
class C: pass
def setup(s):
    bg, fg, ac = PALETTES[s["palette"]]; C.BG, C.FG, C.AC = bg, fg, ac
    C.LINE = fg; C.FILL = mix(bg, fg, 0.06)
    C.WATER = mix(bg, ac, 0.45) if s["illus_mono"] else (95, 150, 215)
    C.TONGUE = ac if s["illus_mono"] else (229, 57, 53)
    C.DIM = mix(bg, fg, 0.6)
# ---- 그림(1080x900 투명 레이어에 그림) ----
def dog(d, cx, cy, s=1.0):
    d.ellipse([cx-170*s, cy-150*s, cx+110*s, cy+120*s], fill=C.FILL, outline=C.LINE, width=7)
    d.rounded_rectangle([cx+40*s, cy-20*s, cx+250*s, cy+90*s], radius=int(50*s), fill=C.FILL, outline=C.LINE, width=7)
    d.ellipse([cx+215*s, cy-15*s, cx+265*s, cy+30*s], fill=C.LINE)
    d.ellipse([cx+20*s, cy-60*s, cx+50*s, cy-30*s], fill=C.LINE)
    d.polygon([(cx-120*s,cy-120*s),(cx-40*s,cy-140*s),(cx-60*s,cy+40*s),(cx-140*s,cy+10*s)], fill=mix(C.FILL, C.LINE, 0.25), outline=C.LINE, width=6)
    d.line([(cx+90*s, cy+70*s), (cx+240*s, cy+70*s)], fill=C.LINE, width=5)
def bowl(d, cx, cy, s=1.0):
    d.polygon([(cx-220*s,cy),(cx+220*s,cy),(cx+170*s,cy+130*s),(cx-170*s,cy+130*s)], fill=C.FILL, outline=C.LINE, width=6)
    d.ellipse([cx-220*s, cy-40*s, cx+220*s, cy+40*s], fill=C.WATER, outline=C.LINE, width=6)
def tongue(d, x, y, s=1.0):
    d.line([(x, y), (x+10*s, y+80*s), (x+5*s, y+160*s)], fill=C.TONGUE, width=int(26*s), joint="curve")
    d.arc([x-80*s, y+110*s, x+10*s, y+210*s], 0, 180, fill=C.TONGUE, width=int(26*s))
def drops(d, pts, r=22):
    for x, y in pts: d.ellipse([x-r, y-r*1.4, x+r, y+r], fill=C.WATER, outline=C.LINE, width=5)
def pic(p, d):
    if p == "cover":
        dog(d, 360, 230, 1.0); tongue(d, 560, 310, 1.2); bowl(d, 560, 600, 1.0)
        drops(d, [(330,500),(260,580),(800,500),(870,580),(300,700),(830,700)])
    elif p == "hit":
        bowl(d, 540, 560, 1.2); tongue(d, 560, 330, 1.1)
        for r in (60, 110, 160): d.arc([540-r*1.6, 520-r*0.3, 540+r*1.6, 520+r*0.3], 180, 360, fill=C.LINE, width=7)
        drops(d, [(380,420),(720,420)]); d.text((660, 220), "탁!", font=font(HEAVY, 150), fill=C.LINE)
    elif p == "column":
        bowl(d, 540, 640); d.rounded_rectangle([500, 250, 580, 620], radius=40, fill=C.WATER, outline=C.LINE, width=5)
        tongue(d, 560, 110, 0.9); d.line([(700, 440), (700, 180)], fill=C.LINE, width=14); d.polygon([(668, 195), (732, 195), (700, 135)], fill=C.LINE)
        d.text((780, 300), "쑥", font=font(HEAVY, 100), fill=C.LINE)
    elif p == "speed":
        for k, yy in enumerate((440, 320, 200)):
            col = mix(C.BG, C.TONGUE, 0.4 + 0.3 * k)
            d.line([(540, yy), (550, yy + 80), (545, yy + 160)], fill=col, width=30); d.arc([460, yy + 110, 550, yy + 210], 0, 180, fill=col, width=30)
        for xx in (380, 700):
            for j in range(2): d.line([(xx + j*30, 250 + j*40), (xx + j*30, 520 + j*40)], fill=C.LINE, width=6)
        bowl(d, 540, 680, 0.9)
    elif p == "bite":
        dog(d, 400, 200, 0.95); d.rounded_rectangle([600, 300, 680, 620], radius=40, fill=C.WATER, outline=C.LINE, width=5); bowl(d, 640, 640)
        d.text((790, 250), "딱!", font=font(HEAVY, 100), fill=C.LINE)
    elif p == "cat":
        cx, cy = 420, 280
        for sg in (-1, 1): d.polygon([(cx+sg*150,cy-60),(cx+sg*110,cy-210),(cx+sg*40,cy-110)], fill=C.FILL, outline=C.LINE, width=7)
        d.ellipse([cx-170, cy-140, cx+170, cy+170], fill=C.FILL, outline=C.LINE, width=7)
        for ex in (-70, 70): d.arc([cx+ex-25, cy-10, cx+ex+25, cy+30], 200, 340, fill=C.LINE, width=7)
        d.polygon([(cx-15,cy+50),(cx+15,cy+50),(cx,cy+70)], fill=C.LINE)
        for sg in (-1, 1):
            for dy in (-10, 20): d.line([(cx+sg*60, cy+70), (cx+sg*200, cy+70+dy)], fill=C.LINE, width=4)
        d.rounded_rectangle([cx-18, cy+110, cx+18, cy+300], radius=18, fill=C.TONGUE)
        d.rounded_rectangle([cx-10, cy+300, cx+10, 592], radius=8, fill=C.WATER, outline=C.LINE, width=3); bowl(d, cx, 630, 1.0)
        for xx, yy in ((700, 330), (780, 470)): d.text((xx, yy), "톡", font=font(HEAVY, 100), fill=C.LINE)
    elif p == "note":
        d.rounded_rectangle([300, 80, 780, 760], radius=30, fill=C.FILL, outline=C.LINE, width=8); d.rounded_rectangle([440, 50, 640, 120], radius=20, fill=C.LINE)
        for yy in (230, 330): d.line([(370, yy), (710, yy)], fill=C.DIM, width=10)
        d.text((430, 420), "19", font=font(HEAVY, 240), fill=C.TONGUE)
    elif p == "sum":
        d.rounded_rectangle([230, 80, 850, 800], radius=30, fill=C.FILL, outline=C.LINE, width=8)
        for i, (yy, w) in enumerate(((220, "탁"), (420, "쑥"), (620, "덥석"))):
            d.rounded_rectangle([290, yy - 50, 390, yy + 50], radius=16, outline=C.LINE, width=7)
            d.line([(310, yy), (335, yy + 28), (375, yy - 30)], fill=C.TONGUE, width=12)
            d.text((430, yy - 60), w, font=font(HEAVY, 110), fill=C.LINE)
    elif p == "phone":
        d.rounded_rectangle([340, 40, 740, 800], radius=50, fill=C.BG, outline=C.LINE, width=9)
        d.rounded_rectangle([370, 110, 710, 700], radius=16, fill=C.FILL, outline=C.LINE, width=4)
        tongue(d, 560, 220, 1.6); bowl(d, 540, 580, 0.6)
        d.rounded_rectangle([390, 125, 560, 175], radius=20, fill=C.TONGUE); d.text((405, 130), "슬로모션", font=font(BOLD, 30), fill=C.BG)
        d.ellipse([650, 135, 680, 165], fill=C.TONGUE); d.ellipse([515, 730, 565, 780], outline=C.LINE, width=6)
def body_size_for(d, c, s, maxw):
    # body_fit: 강조 문구가 줄바꿈 때 한두 글자만 남는(고아 단어) 경우 한 줄에 들어갈 때까지 글자를 줄임(최소 80px)
    size = s["body_size"]
    if s.get("body_fit"):
        while size > 80 and any(len(ln.replace(" ", "")) <= 3 for ln in wrap(d, c["body"], font(HEAVY, size), maxw)[1:]): size -= 4
    return size
def src_for(c, s):
    return c.get("source_short") if s.get("src_short") and c.get("source_short") else c["source"]
def wrap(d, text, f, maxw):
    lines = []
    for part in text.split("|"):
        cur = ""
        for w in part.split(" "):
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) > maxw and cur: lines.append(cur); cur = w
            else: cur = t
        lines.append(cur)
    return lines
def render(s, outdir):
    setup(s); cs = cards(s); n = len(cs); out = Path(outdir); out.mkdir(parents=True, exist_ok=True)
    for p in out.glob("*.png"): p.unlink()
    M = s["margin"]; files = []
    for i, c in enumerate(cs, 1):
        img = Image.new("RGB", (W, H), C.BG); d = ImageDraw.Draw(img)
        top, bot = M, H - M
        if s["header"]:
            d.rectangle([0, 0, W, 110], fill=C.AC); d.text((M, 34), SERIES, font=font(BOLD, 38), fill=C.BG)
            d.text((W - M - d.textlength(HANDLE, font=font(BOLD, 30)), 40), HANDLE, font=font(BOLD, 30), fill=C.BG); top = 110 + 30
        if s["footer"]:
            d.line([(M, H - 80), (W - M, H - 80)], fill=C.DIM, width=2)
            d.text((M, H - 62), SERIES if s.get("footer_mode") == "series" else f"{SERIES}  |  {HANDLE}", font=font(REG, 28), fill=C.DIM); bot = H - 90
        if s["pagenum"]:
            pf = font(BOLD, 30); txt = f"{i}/{n}"; tw = d.textlength(txt, font=pf)
            d.rounded_rectangle([W - M - tw - 40, top, W - M, top + 56], radius=28, fill=C.FILL, outline=C.DIM, width=2); d.text((W - M - tw - 20, top + 10), txt, font=pf, fill=C.FG)
        badge = c["badge"]
        if badge:
            bf = font(HEAVY, 58); bw = d.textlength(badge, font=bf)
            if s.get("badge_style") == "outline":
                d.rounded_rectangle([M, top, M + bw + 60, top + 90], radius=45, outline=C.FG, width=4); d.text((M + 30, top + 14), badge, font=bf, fill=C.FG)
            else:
                d.rounded_rectangle([M, top, M + bw + 60, top + 90], radius=45, fill=C.AC); d.text((M + 30, top + 14), badge, font=bf, fill=C.BG)
        # 글 블록
        maxw = W - 2 * M
        if c["slot"] == "cover":
            tf = font(HEAVY, s["cover_title_size"]); bf2 = font(HEAVY, s["cover_title_size"] * 0.62)
            blocks = [(wrap(d, c["title"], tf, maxw), tf, C.FG, 1.18), (wrap(d, c["body"], bf2, maxw), bf2, C.AC, 1.25)]
        else:
            tf = font(BOLD, s["title_size"]); bf2 = font(HEAVY, body_size_for(d, c, s, maxw))
            blocks = [(wrap(d, c["title"], tf, maxw), tf, C.FG, 1.3), (wrap(d, c["body"], bf2, maxw), bf2, C.AC, 1.2)]
            if c["sub"]: blocks.append((wrap(d, c["sub"], font(BOLD, 40), maxw), font(BOLD, 40), C.FG, 1.4))
            if c["source"]: blocks.append((wrap(d, "출처: " + src_for(c, s), font(REG, s["src_size"]), maxw), font(REG, s["src_size"]), C.DIM, 1.3))
        th = sum(len(ls) * f.size * lh for ls, f, _, lh in blocks) + 20 * (len(blocks) - 1)
        if s["arrow"] and i < n: bot_text = bot - 90
        else: bot_text = bot
        ty = (bot_text - th) if s["text_pos"] == "bottom" else top + (110 if badge or s["pagenum"] else 0)
        y = ty
        for ls, f, col, lh in blocks:
            for ln in ls:
                x = M if s["align"] == "left" else (W - d.textlength(ln, font=f)) / 2
                d.text((x, y), ln, font=f, fill=col); y += f.size * lh
            y += 20
        # 그림 영역
        if s["text_pos"] == "bottom": zy0, zy1 = top + (110 if badge or s["pagenum"] else 0), ty - 30
        else: zy0, zy1 = y + 10, bot_text - 10
        layer = Image.new("RGBA", (W, 900), (0, 0, 0, 0)); pic(c["pic"], ImageDraw.Draw(layer))
        bbox = layer.getbbox()
        if bbox and zy1 - zy0 > 80:
            crop = layer.crop(bbox); zw, zh = W - 2 * M, zy1 - zy0
            k = min(zw / crop.width, zh / crop.height) * s["illus_scale"]
            crop = crop.resize((max(1, int(crop.width * k)), max(1, int(crop.height * k))))
            img.paste(crop, (int((W - crop.width) / 2), int(zy0 + (zh - crop.height) / 2)), crop)
        if s["arrow"] and i < n:
            d.ellipse([W - M - 80, bot - 80, W - M, bot], fill=C.AC); d.text((W - M - 62, bot - 74), "→", font=font(BOLD, 52), fill=C.BG)
        f = out / f"{i:02d}.png"; img.save(f); files.append(f)
    sheet = Image.new("RGB", (360 * n + 20 * (n + 1), 490), (235, 235, 235))
    for i, f in enumerate(files): sheet.paste(Image.open(f).resize((360, 450)), (20 + i * 380, 20))
    sheet.save(out / "sheet.png"); return files
if __name__ == "__main__":
    import engine; log, snaps = engine.run(); render(snaps[1000], "/tmp/claude-0/s/991407829236/scratchpad/t1000"); render(snaps[0], "/tmp/claude-0/s/991407829236/scratchpad/t0")
