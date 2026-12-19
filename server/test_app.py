import unittest, tempfile, threading, json, urllib.request, urllib.error
from pathlib import Path
import app

class ServerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        app.DB = Path(self.tmp.name) / "test.sqlite3"
        self.server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.tmp.cleanup()
    def request(self, path, data=None, admin=False):
        headers = {"Authorization": "Bearer " + app.TOKEN} if admin else {}
        req = urllib.request.Request("http://127.0.0.1:%d%s" % (self.server.server_port,path), data=None if data is None else json.dumps(data).encode(), headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=5) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            return e.code, e.read()
    def test_config(self):
        self.assertEqual(self.request("/api/v1/admin/config")[0],401)
        self.assertEqual(self.request("/api/v1/admin/config",app.DEFAULT)[0],401)
        config = dict(app.DEFAULT, instructions="private instruction", budget_usd=10)
        self.assertEqual(self.request("/api/v1/admin/config",config,True)[0],200)
        status, body = self.request("/api/v1/admin/config",admin=True)
        self.assertEqual(json.loads(body)["config"],config)
        self.assertEqual(json.loads(body)["version"],2)
        public = json.loads(self.request("/api/v1/client/config")[1])
        self.assertNotIn("instructions",public)
        self.assertNotIn("budget_usd",public)
        self.assertEqual(self.request("/api/v1/admin/config",dict(config,budget_usd=-1),True)[0],400)
    def test_test_provider(self):
        config = dict(app.DEFAULT, provider="test", model="test-v1")
        self.assertEqual(self.request("/api/v1/admin/config",config,True)[0],200)
        status, body = self.request("/api/v1/chat",{"text":"hello"})
        self.assertEqual(status,200)
        result = json.loads(body)
        self.assertTrue(result["simulated"])
        self.assertEqual(result["cost_usd"],"0")
        self.assertEqual(result["provider"],"test")
        self.assertEqual(self.request("/api/v1/chat",{"text":""})[0],400)
        self.assertEqual(self.request("/api/v1/admin/config",app.DEFAULT,True)[0],200)
        self.assertEqual(self.request("/api/v1/chat",{"text":"hello"})[0],503)
    def test_routes(self):
        for path in ("/","/studio","/api/v1/health"):
            self.assertEqual(self.request(path)[0],200)
        self.assertEqual(self.request("/api/v1/chat",{"text":"test"})[0],503)
        self.assertEqual(self.request("/unknown")[0],404)

if __name__ == "__main__":
    unittest.main()
