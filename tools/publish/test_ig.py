"""게시 흐름 시험: 가짜 그래프 API 서버로 실제 호출 순서·재시도·한도·중복 방지를 확인한다(인스타에 아무것도 안 올림)."""
import json, os, shutil, sys, tempfile, threading, unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, str(Path(__file__).parent))
import ig  # noqa: E402

SAMPLE = ig.ROOT / "content/_samples/템플릿v4_답부터/실사판/posts/T-1853"


class Fake(BaseHTTPRequestHandler):
    S = {}
    def log_message(self, *a): pass
    def send(self, code, obj):
        self.send_response(code); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(json.dumps(obj).encode())
    def do_GET(self):
        S, p = self.S, urlparse(self.path)
        S["calls"].append(("GET", p.path))
        if p.path.endswith("content_publishing_limit"):
            return self.send(200, {"data": [{"quota_usage": S["used"], "config": {"quota_total": 50}}]})
        cid = p.path.rsplit("/", 1)[1]
        S["polls"][cid] = S["polls"].get(cid, 0) + 1
        self.send(200, {"status_code": "FINISHED" if S["polls"][cid] > 1 else "IN_PROGRESS"})
    def do_POST(self):
        S, p = self.S, urlparse(self.path)
        q = parse_qs(self.rfile.read(int(self.headers["Content-Length"])).decode())
        S["calls"].append(("POST", p.path, {k: v[0] for k, v in q.items()}))
        if S["fail5xx"] > 0:
            S["fail5xx"] -= 1; return self.send(500, {"error": "temporary"})
        if p.path.endswith("media_publish"): return self.send(200, {"id": "MEDIA_1"})
        S["n"] += 1; self.send(200, {"id": f"C{S['n']}"})


class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = HTTPServer(("127.0.0.1", 0), Fake); threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.api = f"http://127.0.0.1:{cls.srv.server_port}/v21.0"
    def setUp(self):
        Fake.S = {"calls": [], "polls": {}, "n": 0, "used": 0, "fail5xx": 0}
        self.tmp = Path(tempfile.mkdtemp()); ig.QUEUE = self.tmp / "q.csv"
        self.g = ig.Graph(api=self.api, user="IGU", sleep=lambda s: None)
        self.urls = [f"https://example.com/{i}.jpg" for i in range(1, 7)]
    def tearDown(self): shutil.rmtree(self.tmp)

    def test_carousel_order(self):
        self.assertEqual(self.g.publish_carousel(self.urls, "캡션"), "MEDIA_1")
        posts = [c for c in Fake.S["calls"] if c[0] == "POST"]
        self.assertEqual(len(posts), 6 + 1 + 1)  # 아이템 6 + 묶음 1 + 게시 1
        self.assertTrue(all(c[2].get("is_carousel_item") == "true" for c in posts[:6]))
        self.assertEqual(posts[6][2]["children"], "C1,C2,C3,C4,C5,C6")
        self.assertEqual(posts[7][2]["creation_id"], "C7")

    def test_retry_5xx(self):
        Fake.S["fail5xx"] = 2
        self.assertEqual(self.g.publish_carousel(self.urls[:2], "c"), "MEDIA_1")

    def test_quota_stop(self):
        Fake.S["used"] = 50
        with self.assertRaisesRegex(RuntimeError, "한도"): self.g.publish_carousel(self.urls, "c")
        self.assertFalse([c for c in Fake.S["calls"] if c[0] == "POST"])

    def test_sample_passes_check(self):
        self.assertEqual(ig.check(SAMPLE), [])

    def test_live_needs_approval_and_no_duplicate(self):
        d = self.tmp / "T-X"; shutil.copytree(SAMPLE, d, ignore=shutil.ignore_patterns("upload"))
        ig.export(d)
        ig.public_urls = lambda d: self.urls; ig.url_ok = lambda u: True
        with self.assertRaises(SystemExit): ig.publish(d, live=True, graph=self.g)  # 승인 없음
        ig.log(d.name, "승인", 승인자="테스트", 지문=ig.fingerprint(d))
        (d / "caption.txt").write_text((d / "caption.txt").read_text() + " ", encoding="utf-8")
        with self.assertRaises(SystemExit): ig.publish(d, live=True, graph=self.g)  # 승인 뒤 수정
        ig.log(d.name, "승인", 승인자="테스트", 지문=ig.fingerprint(d))
        self.assertEqual(ig.publish(d, live=True, graph=self.g), "MEDIA_1")
        self.assertEqual(ig.publish(d, live=True, graph=self.g), "skip")  # 중복 방지


if __name__ == "__main__":
    unittest.main(verbosity=2)
