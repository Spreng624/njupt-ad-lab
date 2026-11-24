#!/usr/bin/env python3
import os
import shutil
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


APP_URL = os.environ.get("APP_URL", "http://app.lab.test")
ADMIN_USER = os.environ.get("ADMIN_USER", "admin")
ADMIN_PASS = os.environ.get("ADMIN_PASS", "admin123")


def ensure_hosts():
    Path("/etc/hosts").write_text(
        Path("/etc/hosts").read_text(encoding="utf-8")
        + "\n10.31.50.10 app.lab.test\n10.31.50.99 evil.lab.test\n10.31.50.21 bot.lab.test\n",
        encoding="utf-8",
    )


def visit(url):
    options = webdriver.ChromeOptions()
    options.binary_location = "/usr/bin/chromium"
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    service = webdriver.ChromeService(executable_path=shutil.which("chromedriver"))
    driver = webdriver.Chrome(service=service, options=options)
    try:
        driver.get(f"{APP_URL}/login.php")
        driver.find_element(By.NAME, "username").send_keys(ADMIN_USER)
        driver.find_element(By.NAME, "password").send_keys(ADMIN_PASS)
        driver.find_element(By.CSS_SELECTOR, 'button[type="submit"]').click()
        WebDriverWait(driver, 10).until(lambda current: "/login.php" not in current.current_url)
        driver.get(url)
        time.sleep(4)
    finally:
        driver.quit()


class Handler(BaseHTTPRequestHandler):
    def send_body(self, status, body):
        data = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/health":
            self.send_body(200, "ok\n")
            return
        if parsed.path == "/report":
            target = urllib.parse.parse_qs(parsed.query).get("url", [""])[0]
            if not target.startswith(("http://", "https://")):
                self.send_body(400, "invalid URL\n")
                return

            def run():
                try:
                    visit(target)
                    print(f"visited {target}", flush=True)
                except Exception as exc:
                    print(f"visit failed {target}: {exc}", flush=True)

            threading.Thread(target=run, daemon=True).start()
            self.send_body(202, "scheduled\n")
            return
        self.send_body(404, "not found\n")

    def log_message(self, fmt, *args):
        print(fmt % args, flush=True)


if __name__ == "__main__":
    ensure_hosts()
    print(f"admin bot ready; app={APP_URL}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
