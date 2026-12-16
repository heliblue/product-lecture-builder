"""도구 검사. 실행: python3 -m unittest discover -s tests"""
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import common  # noqa: E402
import metrics  # noqa: E402
import weekly_review  # noqa: E402
import compare  # noqa: E402


def sample_metrics(path):
    for d, p, c, s in [("2026-12-23", "P2", 10, 3), ("2026-12-24", "P2", 20, 2),
                       ("2026-12-30", "P2", 50, 10), ("2026-12-30", "P3", 5, 1)]:
        common.append_csv(path, common.METRICS_COLS,
                          {"날짜": d, "프로젝트": p, "노출": 1000, "클릭": c, "저장": s, "구매": 0})


class T(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.m = self.dir / "metrics.csv"
        sample_metrics(self.m)

    def test_week_range_tuesday(self):
        a, b = metrics.week_range(date(2026, 12, 25))  # 금
        self.assertEqual((a, b), (date(2026, 12, 22), date(2026, 12, 28)))
        self.assertEqual(a.weekday(), 1)

    def test_summarize(self):
        s = metrics.summarize(metrics.rows_between(date(2026, 12, 22), date(2026, 12, 28), self.m))
        self.assertEqual(s["P2"]["클릭"], 30)
        self.assertEqual(s["P2"]["게시물"], 2)

    def test_weekly_verdict(self):
        md, rows = weekly_review.build(date(2026, 12, 30), {"P2": "3", "P3": "1"}, {"P2": "3/4", "P3": "1/4"}, self.m)
        r = {x["프로젝트"]: x for x in rows}
        self.assertEqual(r["P2"]["판정"], "계속")        # ◎◎◎
        self.assertEqual(r["P3"]["실행률"], "✕")          # 25%
        self.assertEqual(r["P3"]["선행지표"], "△")        # 지난주 없음
        self.assertIn("반대 근거", md)

    def test_verdict_rule(self):
        self.assertEqual(weekly_review.verdict(["✕", "✕", "◎"]), "축소·보류")
        self.assertEqual(weekly_review.verdict(["✕", "✕", "✕"]), "중단")

    def test_lint(self):
        self.assertTrue(common.lint_text("이걸 붙이면 집중력이 좋아진다"))
        self.assertTrue(common.lint_text("제휴 링크", affiliate=True))
        self.assertTrue(common.lint_text("30% 저렴"))
        self.assertFalse(common.lint_text("성분과 가격만 비교합니다"))

    def test_compare_unit_price(self):
        p = self.dir / "c.csv"
        p.write_text("제품명,가격,수량,판매처,확인일\nA,20000,40,몰,2026-12-16\nB,9000,10,,\n", encoding="utf-8")
        rows = compare.load(p)
        self.assertEqual([r["제품명"] for r in rows], ["A", "B"])
        self.assertEqual(rows[0]["단가"], 500)
        self.assertFalse(rows[1]["확인됨"])



class IllustCardTest(unittest.TestCase):
    def test_render_full_and_minimal(self):
        import json
        import tempfile
        from pathlib import Path
        import illustcard
        script = {"title": "t", "affiliate": True,
                  "cover": {"line1": "표지 한 줄", "punch": "걸러라", "scene": "s", "image_prompt": "p"},
                  "items": [{"n": i, "setup": f"상황·{i}… 길게 써 본 문장", "punch": "걸러라", "scene": "s", "image_prompt": "p"} for i in range(1, 5)],
                  "split": [2],
                  "final": {"setup": "마지막", "punch": "걸러라", "aside": "(반전)", "cta": "저장해 두세요", "scene": "s", "image_prompt": "p"}}
        for mode, pages in (("full", 5), ("minimal", 6)):
            with tempfile.TemporaryDirectory() as d:
                s = dict(script, image_mode=mode)
                p = Path(d) / "script.json"
                p.write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
                self.assertEqual(illustcard.render(p), pages)
                self.assertTrue((Path(d) / "prompts.md").exists())
        self.assertEqual(illustcard.clean("a·b…"), "a, b...")


class CompareShippingTest(unittest.TestCase):
    def test_shipping_included_and_unknown(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "a.csv"
            p.write_text("제품명,주요성분,가격,배송비,수량,단위,판매처,확인일,비고\n"
                         "A,x,4500,3000,1,장,s,2026-12-16,\n"
                         "B,x,15300,,5,장,s,2026-12-16,\n"
                         "C,x,8900,0,1,장,s,2026-12-16,\n", encoding="utf-8-sig")
            rows = {r["제품명"]: r for r in compare.load(p)}
            self.assertEqual(rows["A"]["단가"], 7500)
            self.assertIsNone(rows["B"]["배송비"])
            self.assertEqual(rows["B"]["단가"], 3060)
            self.assertEqual(rows["C"]["배송비"], 0)
            md = compare.to_markdown(list(rows.values()), "t")
            self.assertIn("미확인(제외)", md)
            self.assertIn("무료", md)


class LintNegationAndPreflightTest(unittest.TestCase):
    def test_negated_disclaimer_passes(self):
        self.assertEqual(common.lint_text("효과나 안전이 보장되는 건 아니에요"), [])
        self.assertTrue(common.lint_text("효과를 보장합니다"))
        self.assertTrue(common.lint_text("부작용 없어요"))

    def test_preflight_flags_disclosure_position(self):
        import json
        import tempfile
        from pathlib import Path
        import preflight
        base = {"title": "t", "affiliate": True, "split": [],
                "cover": {"line1": "a", "punch": "b", "scene": "s", "image_prompt": "x, no text, no logos"},
                "items": [{"n": 1, "setup": "c", "punch": "d", "scene": "s", "image_prompt": "x, no text, no logos"}],
                "final": {"setup": "e", "punch": "f", "aside": "g", "cta": "h", "scene": "s", "image_prompt": "x, no text, no logos"}}
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "script.json"
            for cap, want in ((f"훅\n{common.DISCLOSURE}", True), (f"훅\n본문\n{common.DISCLOSURE}", False)):
                p.write_text(json.dumps(dict(base, caption=cap), ensure_ascii=False), encoding="utf-8")
                res = {name: ok for ok, name, _ in preflight.check(p)}
                self.assertEqual(res["대가성 문구 위치"], want)
                self.assertFalse(res["그림 파일"])

    def test_preflight_numbers_on_cards_need_source(self):
        import json
        import tempfile
        from pathlib import Path
        import preflight
        prompt = "x, no text, no logos"
        base = {"title": "동반자 8", "affiliate": False, "split": [],
                "cover": {"line1": "a", "punch": "b", "scene": "s", "image_prompt": prompt},
                "items": [{"n": 1, "setup": "공 찾는다고 5분 넘게", "punch": "d", "scene": "s", "image_prompt": prompt}],
                "final": {"setup": "e", "punch": "f", "aside": "g", "cta": "h", "scene": "s", "image_prompt": prompt}}
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "script.json"
            for cap, want in (("1. 훅\n2. 본문", False), ("1. 훅\n출처: 규칙 18.2a", True)):
                p.write_text(json.dumps(dict(base, caption=cap), ensure_ascii=False), encoding="utf-8")
                res = {name: ok for ok, name, _ in preflight.check(p)}
                self.assertEqual(res["캡션 숫자 출처"], want)


class ClipLinesTest(unittest.TestCase):
    def test_clip_marks_cut_text(self):
        import compare
        from PIL import Image, ImageDraw
        from common import font
        d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
        long = "아주 긴 제품 이름 " * 10
        out = compare.clip_lines(d, long, font(34, "Bold"), 300, 2)
        self.assertEqual(len(out), 2)
        self.assertTrue(out[-1].endswith("…"))
        self.assertEqual(compare.clip_lines(d, "짧음", font(34, "Bold"), 300, 2), ["짧음"])


class ManualBreakTest(unittest.TestCase):
    def test_pipe_forces_break_and_is_not_drawn(self):
        import illustcard
        from PIL import Image, ImageDraw
        d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
        ft = illustcard.f(illustcard.PUNCH, 80)
        self.assertEqual(illustcard.wrap_balanced(d, "다음 라운드에|안 부르는 동반자 8", ft, 2000),
                         ["다음 라운드에", "안 부르는 동반자 8"])
        self.assertNotIn("|", "".join(illustcard.wrap(d, "가나|다라", ft, 2000)))


if __name__ == "__main__":
    unittest.main()
