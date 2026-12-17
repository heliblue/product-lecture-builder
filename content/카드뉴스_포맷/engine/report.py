# 루프 1회(1000회차) 결과물: 100회당 1컷 스냅샷(10컷) + 합산 한 페이지(바뀐 곳 동그라미·주석) + 결과.md + 체크리스트.xlsx
import json, sys, copy
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageChops
import engine, render
from checklist_items import ITEMS
from manual import MANUAL
from prep import PREP, PREP_X
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
H = Path(__file__).resolve().parent; F = render.F
def f(p, s): return ImageFont.truetype(str(F / p), s)
def make(loop_no, log, snaps, start_round, title, outdir):
    out = Path(outdir); out.mkdir(parents=True, exist_ok=True)
    keys = sorted(snaps)  # 시작 + 100회마다
    for k in keys: render.render(snaps[k], out / "snaps" / f"r{k:04d}")
    # --- 합산 한 페이지 ---
    S = 0.2; TW, TH = int(1080 * S), int(1350 * S); G = 12; M = 36; LW = 170
    ncard = max(len(engine.cards(snaps[k])) for k in keys); PW = M * 2 + LW + ncard * TW + (ncard - 1) * G
    rows = []; RED = (229, 57, 53)
    for idx, k in enumerate(keys):
        cur = sorted((out / "snaps" / f"r{k:04d}").glob("0*.png")); prev = {p.name: p for p in sorted((out / "snaps" / f"r{keys[idx-1]:04d}").glob("0*.png"))} if idx else {}
        blk = [l for l in log if keys[idx-1] < l["n"] <= k] if idx else []
        acc = [l for l in blk if l["accepted"]]
        notes = [f"{l['n']}회 [{l['phase']}] {l['var']}: '{l['before'][:22]}' → '{l['after'][:22]}'" + (f"  (새로 O: {', '.join(map(str, l['gained']))})" if l['gained'] else "") for l in acc]
        hdr = f"{k}회차" + (" (루프 시작 상태)" if idx == 0 else f"  {keys[idx-1]+1}~{k}회: 채택 {len(acc)} / 기각 {len(blk)-len(acc)}  · 점수 {blk[-1]['score_after'] if blk else ''}")
        nh = 70 + TH + 20 + 34 * max(1, len(notes)) + 20
        img = Image.new("RGB", (PW, nh), "white"); d = ImageDraw.Draw(img)
        d.text((M, 14), hdr, font=f("Pretendard-Bold.otf", 34), fill=(25, 25, 25) if idx == 0 else RED)
        y0 = 70; mk = 0
        d.rounded_rectangle([M, y0, M + LW - 16, y0 + TH], radius=18, fill=RED if idx else (60, 60, 60))
        lab = f"{k}"; lf = f("BlackHanSans-Regular.ttf", 64 if k < 1000 else 54)
        d.text((M + (LW - 16 - d.textlength(lab, font=lf)) / 2, y0 + TH / 2 - 60), lab, font=lf, fill="white")
        d.text((M + (LW - 16 - d.textlength("회차", font=f("BlackHanSans-Regular.ttf", 40))) / 2, y0 + TH / 2 + 14), "회차", font=f("BlackHanSans-Regular.ttf", 40), fill="white")
        for i, p in enumerate(cur):
            im = Image.open(p).convert("RGB"); x = M + LW + i * (TW + G); img.paste(im.resize((TW, TH)), (x, y0))
            if idx and acc:
                q = prev.get(p.name)
                box = (0, 0, 1080, 1350) if q is None else ImageChops.difference(im, Image.open(q).convert("RGB")).convert("L").point(lambda v: 255 if v > 40 else 0).getbbox()
                if box:
                    mk += 1; x0, y1, x1, y2 = [v * S for v in box]
                    d.ellipse([x + x0 - 10, y0 + y1 - 10, x + x1 + 10, y0 + y2 + 10], outline=RED, width=4)
        ty = y0 + TH + 16
        for nline in (notes or ["바뀐 것 없음(이 구간 제안은 모두 기각: 점수 그대로이거나 떨어짐)"] if idx else ["기준"]):
            d.text((M, ty), "· " + nline, font=f("Pretendard-Regular.otf", 24), fill=(60, 60, 60)); ty += 34
        rows.append(img)
    head = Image.new("RGB", (PW, 120), "white"); hd = ImageDraw.Draw(head)
    hd.text((M, 24), title, font=f("Pretendard-Bold.otf", 44), fill=(25, 25, 25))
    hd.text((M, 80), "100회마다 1컷 · 빨간 동그라미 = 앞 컷과 달라진 곳 · 주석 = 그 구간에서 채택된 변경", font=f("Pretendard-Regular.otf", 26), fill=(100, 100, 100))
    page = Image.new("RGB", (PW, 120 + sum(r.height + 16 for r in rows)), (240, 240, 240)); page.paste(head, (0, 0)); y = 120
    for r in rows: page.paste(r, (0, y)); y += r.height + 16
    page.save(out / f"합산_루프{loop_no:02d}.png")
    # --- 체크리스트 판정 ---
    fin = snaps[keys[-1]]; auto = engine.score(fin); auto0 = engine.score(snaps[keys[0]])
    first_ok = {}
    for l in log:
        for g in l["gained"]: first_ok.setdefault(g, l["n"])
    rowsx = []
    for n, area, text, star in ITEMS:
        if n in auto:
            ox = "O" if auto[n] else "X"; how = "자동 측정"; why = ("시작부터 O" if auto0[n] else f"{first_ok.get(n, '')}회차에 O") if auto[n] else "기준 미달"
        else:
            ox, why = MANUAL[n]; how = "수동 판정"
        pr = "O" if ox == "O" or n in PREP else "X"; prw = PREP.get(n, PREP_X.get(n, "") if pr == "X" else "")
        rowsx.append((n, area, ("★ " if star else "") + text, ox, how, why, pr, prw))
    o_cnt = sum(r[3] == "O" for r in rowsx); p_cnt = sum(r[6] == "O" for r in rowsx)
    # --- 엑셀 ---
    wb = Workbook(); ws = wb.active; ws.title = "카드뉴스 포맷"
    ws.append(["번호", "영역", "점검 항목", "판정(O/X, 실행 기준)", "판정 방법", "근거·반영 회차", "준비 포함(O/X)", "준비물·막힌 이유"])
    for r in rowsx: ws.append(list(r))
    ws.append([]); ws.append(["", "", "합계", f"O {o_cnt} / X {100-o_cnt}", "", "", f"O {p_cnt} / X {100-p_cnt}"])
    for c in ws[1]: c.font = Font(bold=True); c.fill = PatternFill("solid", fgColor="FFD200")
    for row in ws.iter_rows(min_row=2, max_row=101):
        for j in (3, 6):
            row[j].fill = PatternFill("solid", fgColor="C8F0C8" if row[j].value == "O" else "F8C8C8"); row[j].alignment = Alignment(horizontal="center")
    for col, w in zip("ABCDEFGH", (6, 14, 46, 12, 11, 60, 12, 50)): ws.column_dimensions[col].width = w
    w2 = wb.create_sheet("최종 카드"); w2.append(["장", "역할", "배지", "제목(상황 줄)", "강조 문구", "보조 줄", "출처", "대체 텍스트"])
    for i, c in enumerate(engine.cards(fin), 1): w2.append([i, c["slot"], c["badge"], c["title"], c["body"].replace("|", " "), c["sub"], c["source"], f"{i}장: {c['title']} {c['body'].replace('|', ' ')}"])
    w2.append([]); w2.append(["캡션", engine.caption(fin)])
    w3 = wb.create_sheet("100회별 변화"); w3.append(["구간", "채택", "기각", "점수(구간 끝)", "채택된 변경"])
    for idx in range(1, len(keys)):
        blk = [l for l in log if keys[idx-1] < l["n"] <= keys[idx]]; acc = [l for l in blk if l["accepted"]]
        w3.append([f"{keys[idx-1]+1}~{keys[idx]}", len(acc), len(blk) - len(acc), blk[-1]["score_after"], " / ".join(f"{l['n']}회 {l['var']}→{l['after'][:20]}" for l in acc)])
    w4 = wb.create_sheet("회차 로그"); w4.append(["회차", "단계", "바꾼 변수", "전", "후", "자문(질문)", "자답(판정)", "채택", "점수 전", "점수 후"])
    for l in log: w4.append([l["n"], l["phase"], l["var"], l["before"], l["after"], l["q"], l["a"], "채택" if l["accepted"] else "기각", l["score_before"], l["score_after"]])
    wb.save(out / f"체크리스트_루프{loop_no:02d}.xlsx")
    # --- md ---
    acc_all = [l for l in log if l["accepted"]]
    md = [f"# {title}", "", f"- 회차: {log[0]['n']}~{log[-1]['n']} (1000회), 채택 {len(acc_all)} / 기각 {len(log)-len(acc_all)}",
          f"- 자동 측정 45개 항목 점수: 시작 {log[0]['score_before']} → 끝 {log[-1]['score_after']} (★ 2점, 최대 {engine.total({k: True for k in auto})})",
          f"- 점검표 100개(실행 기준): O {o_cnt} / X {100-o_cnt} · 게시 준비물 포함: O {p_cnt} / X {100-p_cnt} (엑셀 '카드뉴스 포맷' 탭)",
          f"- 합산 이미지: 합산_루프{loop_no:02d}.png (100회마다 1컷, 바뀐 곳 동그라미·주석)", "", "## 채택된 변경", ""]
    md += [f"- {l['n']}회 [{l['phase']}] {l['var']}: {l['before']} → {l['after']} ({l['a']})" for l in acc_all]
    md += ["", "## X 항목(다음 루프 자문 대상)", ""] + [f"- {r[0]}. {r[2]} — {r[4]}: {r[5]}" for r in rowsx if r[3] == "X"]
    md += ["", "## 최종 카드", ""] + [f"{i}. [{c['slot']}] {c['title']} / {c['body'].replace('|', ' ')}" + (f" / {c['sub']}" if c['sub'] else "") for i, c in enumerate(engine.cards(fin), 1)]
    md += ["", "## 캡션", "", engine.caption(fin)]
    (out / f"결과_루프{loop_no:02d}.md").write_text("\n".join(md))
    json.dump(dict(log=log, final=fin), open(out / "log.json", "w"), ensure_ascii=False)
    return o_cnt, p_cnt
if __name__ == "__main__":
    log, snaps = engine.run(1000, seed=7)
    print(make(1, log, snaps, 0, "P-0011 강아지 혀 카드뉴스 · 루프 1 (1~1000회차)", H.parent / "loop01"))
