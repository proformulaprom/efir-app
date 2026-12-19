"""EFIR 0.35 server foundation. Local-only, standard library."""
import os, json, hmac, secrets, sqlite3
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from contextlib import closing
from intelligence import Router, Request, Message, TestProvider, ProviderUnavailable
router = Router()
router.register(TestProvider())

DB = Path(os.environ.get("EFIR_DB", "efir-local.sqlite3"))
TOKEN = os.environ.get("EFIR_ADMIN_TOKEN") or secrets.token_urlsafe(32)
DEFAULT = {"provider": "disabled", "model": "", "instructions": "", "budget_usd": 20, "voice": {"engine": "browser", "gender": "male", "fallback": True}}
def connect():
    db = sqlite3.connect(DB)
    db.execute("CREATE TABLE IF NOT EXISTS config (version INTEGER PRIMARY KEY, data TEXT NOT NULL)")
    db.execute("INSERT OR IGNORE INTO config VALUES (1, ?)", (json.dumps(DEFAULT),))
    return db

def normalize(data):
    return {**DEFAULT, **data}

def validate(data):
    if not isinstance(data, dict) or set(data) != set(DEFAULT):
        raise ValueError("invalid config")
    if data["provider"] not in ("disabled", "test", "openai"):
        raise ValueError("invalid provider")
    if data["provider"] == "test" and (not isinstance(data["model"],str) or not data["model"].strip()):
        raise ValueError("missing model")
    if not isinstance(data["model"], str) or len(data["model"]) > 120 or not isinstance(data["instructions"], str) or len(data["instructions"]) > 20000:
        raise ValueError("invalid model or instructions")
    b = data["budget_usd"]
    if type(b) not in (int, float) or not 0 <= b <= 10000:
        raise ValueError("invalid budget")
    v = data["voice"]
    if not isinstance(v, dict) or set(v) != {"engine", "gender", "fallback"} or v["engine"] not in ("browser", "openai", "piper", "google") or v["gender"] not in ("male", "female") or type(v["fallback"]) is not bool:
        raise ValueError("invalid voice")

class Handler(BaseHTTPRequestHandler):
    def reply(self, status, data):
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def authorized(self):
        return hmac.compare_digest(self.headers.get("Authorization", "").encode(), ("Bearer " + TOKEN).encode())
    def do_GET(self):
        if self.path == "/api/v1/health":
            return self.reply(200, {"version":"0.35.0", "mode":"local", "ai_connected":False})
        if self.path in ("/", "/studio"):
            root = Path(__file__).resolve().parent
            body = (root / "studio.html" if self.path == "/studio" else root.parent / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type","text/html; charset=utf-8")
            self.send_header("Cache-Control","no-store")
            self.send_header("Content-Length",str(len(body)))
            self.end_headers()
            return self.wfile.write(body)
        if self.path == "/api/v1/client/config":
            with closing(connect()) as db, db:
                version, data = db.execute("SELECT version,data FROM config ORDER BY version DESC LIMIT 1").fetchone()
            return self.reply(200, {"version":version,"voice":json.loads(data)["voice"],"ai_connected":False})
        if self.path == "/api/v1/admin/config":
            if not self.authorized(): return self.reply(401, {"error":"unauthorized"})
            with closing(connect()) as db, db:
                version, data = db.execute("SELECT version,data FROM config ORDER BY version DESC LIMIT 1").fetchone()
            return self.reply(200, {"version":version,"config":normalize(json.loads(data))})
        self.reply(404, {"error":"not_found"})
    def do_POST(self):
        if self.path == "/api/v1/chat":
            try:
                size = int(self.headers.get("Content-Length","0"))
                if not 0 < size <= 65536: raise ValueError("invalid size")
                payload = json.loads(self.rfile.read(size))
                message = payload["text"]
                if not isinstance(message,str) or not message.strip() or len(message)>16000: raise ValueError("invalid text")
                with closing(connect()) as db, db:
                    config = normalize(json.loads(db.execute("SELECT data FROM config ORDER BY version DESC LIMIT 1").fetchone()[0]))
                if config["provider"] != "test": return self.reply(503, {"error":"ai_not_connected"})
                result = router.generate(Request((Message("user",message),),config["model"],config["instructions"]),config["provider"])
                return self.reply(200, {"text":result.text,"simulated":result.simulated,"provider":result.provider,"cost_usd":result.cost_usd})
            except (ValueError, TypeError, KeyError, AttributeError):
                return self.reply(400, {"error":"invalid_request"})
            except ProviderUnavailable:
                return self.reply(503, {"error":"provider_unavailable"})
        if self.path != "/api/v1/admin/config": return self.reply(404, {"error":"not_found"})
        if not self.authorized(): return self.reply(401, {"error":"unauthorized"})
        try:
            size = int(self.headers.get("Content-Length","0"))
            if not 0 < size <= 65536: raise ValueError("invalid size")
            data = json.loads(self.rfile.read(size))
            validate(data)
            with closing(connect()) as db, db:
                db.execute("INSERT INTO config(data) VALUES (?)",(json.dumps(data),))
            self.reply(200, {"saved":True})
        except (ValueError, TypeError, KeyError, UnicodeError):
            self.reply(400, {"error":"invalid_config"})

if __name__ == "__main__":
    print("EFIR Studio: http://127.0.0.1:8765/studio", flush=True)
    print("Admin token:", TOKEN, flush=True)
    ThreadingHTTPServer(("127.0.0.1",8765),Handler).serve_forever()
