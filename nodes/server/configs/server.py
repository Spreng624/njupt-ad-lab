#!/usr/bin/env python3
import html
import http.server
import os
import ssl
import threading
import urllib.parse
import uuid


SCENARIO = os.environ.get("LAB_SCENARIO_ID", "")
FLAG_DNS = (
    open("/run/lab/dns.flag", encoding="utf-8").read().strip()
    if os.path.exists("/run/lab/dns.flag")
    else ""
)
HASHES = open("/run/lab/hashes.txt", encoding="utf-8").read()
SESSIONS = set()
USERS = {"alice": "victim123", "admin": "admin123"}


class Handler(http.server.BaseHTTPRequestHandler):
    server_version = "LabPortal/1.0"
    sys_version = "Python"

    def log_message(self, fmt, *args):
        print("%s - %s" % (self.address_string(), fmt % args), flush=True)

    def send_text(self, status, body, headers=None):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Lab-Vulnerable", "session-injection-demo")
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(data)

    def send_redirect(self, location):
        self.send_response(302)
        self.send_header("Location", location)
        self.send_header("Content-Length", "0")
        self.send_header("X-Lab-Vulnerable", "session-injection-demo")
        self.end_headers()

    def send_html(self, status, body):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Lab-Vulnerable", "session-injection-demo")
        self.end_headers()
        self.wfile.write(data)

    def send_login_page(self, status=200, error=""):
        error_html = f'<p class="error">{html.escape(error)}</p>' if error else ""
        self.send_html(
            status,
            f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Intranet portal</title>
  <style>
    body {{ font: 16px/1.5 sans-serif; max-width: 32rem; margin: 4rem auto; padding: 0 1rem; }}
    label {{ display: block; margin: 0.8rem 0; }}
    input {{ display: block; width: 100%; box-sizing: border-box; padding: 0.45rem; }}
    button {{ padding: 0.45rem 1.2rem; }}
    .error {{ color: #a00000; }}
    .hint {{ margin-top: 1.5rem; padding: 0.75rem; background: #f2f2f2; }}
  </style>
</head>
<body>
  <h1>Intranet portal</h1>
  {error_html}
  <form method="get" action="/login">
    <label>用户名 <input name="user" autocomplete="username"></label>
    <label>密码 <input name="pass" type="password" autocomplete="current-password"></label>
    <button type="submit">登录</button>
  </form>
  <p class="hint">演示账户：<code>alice</code> / <code>victim123</code></p>
</body>
</html>
""",
        )

    def session(self):
        cookie = self.headers.get("Cookie", "")
        for part in cookie.split(";"):
            key, _, value = part.strip().partition("=")
            if key == "session" and value in SESSIONS:
                return value
        return None

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        query = urllib.parse.parse_qs(parsed.query)
        if getattr(self.server, "server_port", 0) == 80 and SCENARIO == "02":
            host = self.headers.get("Host", "app.intranet.lab")
            self.send_redirect(f"https://{host}{self.path}")
            return

        if parsed.path == "/health":
            self.send_text(200, "ok\n")
            return
        if parsed.path == "/login":
            user = query.get("user", [""])[0]
            password = query.get("pass", [""])[0]
            if not user and not password:
                self.send_login_page()
                return
            if USERS.get(user) != password:
                self.send_login_page(401, "用户名或密码错误")
                return
            token = uuid.uuid4().hex
            SESSIONS.add(token)
            self.send_text(
                200,
                "login ok\nrole=user\n",
                {"Set-Cookie": f"session={token}; Path=/; SameSite=Lax"},
            )
            return
        if parsed.path == "/api/transfer":
            if not self.session():
                self.send_text(401, "missing or invalid session\n")
                return
            amount = int(query.get("amount", ["1"])[0])
            account = html.escape(query.get("account", ["acct-1"])[0])
            if amount <= 10:
                self.send_text(200, f"transfer accepted: {account} amount={amount}\n")
            else:
                flag_line = f"FLAG_DNS={FLAG_DNS}\n" if FLAG_DNS else ""
                self.send_text(
                    200,
                    f"injected transfer accepted: {account} amount={amount}\n"
                    f"{flag_line}",
                )
            return
        if parsed.path == "/loot/hashes.txt":
            self.send_text(200, HASHES)
            return
        if parsed.path == "/":
            self.send_redirect("/login")
            return
        self.send_text(404, "not found\n")


class ReuseServer(http.server.ThreadingHTTPServer):
    allow_reuse_address = True


def serve_http():
    server = ReuseServer(("0.0.0.0", 80), Handler)
    server.serve_forever()


def serve_https():
    server = ReuseServer(("0.0.0.0", 443), Handler)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain("/run/lab/server.crt", "/run/lab/server.key")
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    context.maximum_version = ssl.TLSVersion.TLSv1_2
    context.set_ciphers("AES128-SHA:@SECLEVEL=0")
    server.socket = context.wrap_socket(server.socket, server_side=True)
    server.serve_forever()


if __name__ == "__main__":
    threading.Thread(target=serve_https, daemon=True).start()
    serve_http()
