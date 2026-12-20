import os
import json
import urllib.request
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            try:
                with open("index.html", "r", encoding="utf-8") as f:
                    html = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(html.encode("utf-8"))
            except FileNotFoundError:
                self.send_response(404)
                self.end_headers()
                self.wfile.write(b"index.html not found")
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path == "/api/send":
            length = int(self.headers.get("Content-Length", 0))
            raw = self.rfile.read(length).decode("utf-8")

            try:
                data = json.loads(raw)
                message = (data.get("message") or "").strip()
            except Exception:
                message = ""

            if not message:
                self._json(400, {"error": "Empty message"})
                return
            if len(message) > 1000:
                self._json(400, {"error": "Too long"})
                return
            if not TOKEN or not CHAT_ID:
                self._json(500, {"error": "Env vars not set"})
                return

            now = datetime.now().strftime("%d.%m.%Y %H:%M")
            text = f"💌 <b>Новое сообщение с сайта</b>\n\n{message}\n\n🕐 {now}"

            url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
            payload = json.dumps({
                "chat_id": CHAT_ID,
                "text": text,
                "parse_mode": "HTML",
                "disable_web_page_preview": True,
            }).encode("utf-8")

            req = urllib.request.Request(
                url,
                data=payload,
                headers={"Content-Type": "application/json"}
            )

            try:
                with urllib.request.urlopen(req, timeout=10) as resp:
                    if resp.status == 200:
                        self._json(200, {"ok": True})
                    else:
                        self._json(500, {"error": "Telegram error"})
            except Exception as e:
                print("TG error:", e)
                self._json(500, {"error": "Telegram send failed"})
        else:
            self.send_response(404)
            self.end_headers()

    def _json(self, code, obj):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    print(f"🚀 Сайт запущен на порту {port}")
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()