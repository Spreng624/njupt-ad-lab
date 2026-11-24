#!/usr/bin/env python3
import http.client
import socket
import ssl
import subprocess
import time
import urllib.parse


APP = "app.intranet.lab"
TARGET = "10.30.50.10"
TLS_CONTEXT = ssl._create_unverified_context()
TLS_CONTEXT.minimum_version = ssl.TLSVersion.TLSv1_2
TLS_CONTEXT.maximum_version = ssl.TLSVersion.TLSv1_2
TLS_CONTEXT.set_ciphers("AES128-SHA:@SECLEVEL=0")


def log(message):
    print(time.strftime("%Y-%m-%dT%H:%M:%S"), message, flush=True)


def request(path, cookie=""):
    conn = http.client.HTTPSConnection(APP, 443, timeout=3, context=TLS_CONTEXT)
    headers = {"User-Agent": "lab-victim"}
    if cookie:
        headers["Cookie"] = f"session={cookie}"
    conn.request("GET", path, headers=headers)
    response = conn.getresponse()
    body = response.read().decode("utf-8", "replace")
    cookie = response.getheader("Set-Cookie", "")
    conn.close()
    return response.status, body, cookie


def ping(host):
    return subprocess.run(
        ["ping", "-c", "1", "-W", "1", host],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    ).returncode == 0


def main():
    session = ""
    cycle = 0
    time.sleep(2)
    while True:
        cycle += 1
        try:
            ip = socket.gethostbyname(APP)
            log(f"cycle={cycle} dns={APP}:{ip}")
        except OSError as exc:
            log(f"cycle={cycle} dns failure: {exc}")
            time.sleep(5)
            continue

        try:
            if session:
                path = "/api/transfer?account=acct-1&amount=1"
                status, body, _ = request(path, session)
                log(f"session transfer status={status} body={body.strip()!r}")
            status, body, set_cookie = request("/login?user=alice&pass=victim123")
            log(f"login status={status} body={body.strip()!r}")
            for part in set_cookie.split(";"):
                key, _, value = part.strip().partition("=")
                if key == "session":
                    session = value
            if session:
                path = "/api/transfer?account=acct-1&amount=1"
                status, body, _ = request(path, session)
                log(f"transfer status={status} body={body.strip()!r}")
        except OSError as exc:
            log(f"http failure: {exc}")
            session = ""

        log(f"ping server ok={ping(TARGET)} failed-target ok={ping('10.30.50.250')}")
        try:
            with socket.create_connection((TARGET, 443), timeout=2) as raw:
                with TLS_CONTEXT.wrap_socket(raw, server_hostname=APP):
                    log("tls handshake complete")
        except OSError as exc:
            log(f"tls failure: {exc}")

        time.sleep(10)


if __name__ == "__main__":
    main()
