#!/usr/bin/env bash
set -euo pipefail
source /common/lib.sh

mkdir -p /run/sshd /run/lab /var/log
make_flag hydra
id alice >/dev/null 2>&1 || useradd -m -s /bin/sh alice
echo 'alice:victim123' | chpasswd
echo 'root:lab' | chpasswd
install -d -m 0700 -o alice -g alice /home/alice/.ssh
printf 'FLAG_SSH=%s\n' "$(cat /run/lab/hydra.flag)" >/home/alice/.ssh/environment
chown alice:alice /home/alice/.ssh/environment
chmod 0600 /home/alice/.ssh/environment
ssh-keygen -A >/dev/null
cat >/etc/ssh/sshd_config.d/lab.conf <<'EOF'
PasswordAuthentication yes
PermitRootLogin yes
PermitUserEnvironment yes
UsePAM no
EOF

printf 'nameserver 10.30.50.53\noptions attempts:1 timeout:1\n' >/etc/resolv.conf
if [[ -n "${APP_HOST:-}" && -n "${APP_IP:-}" ]]; then
  printf '%s %s\n' "$APP_IP" "$APP_HOST" >>/etc/hosts
fi
if [[ "${LAB_BUSINESS_TRAFFIC:-1}" == "1" ]]; then
  python3 /configs/client.py >/var/log/victim-traffic.log 2>&1 &
fi
nohup sniff-detector -i "$(data_if)" >/var/log/sniff-detector.log 2>&1 &

if [[ "${LAB_BROWSER:-1}" == "1" ]]; then
  export DISPLAY=:1
  Xvfb :1 -screen 0 1280x800x24 >/var/log/xvfb.log 2>&1 &
  sleep 1
  openbox >/var/log/openbox.log 2>&1 &
  chromium \
    --no-sandbox \
    --disable-gpu \
    --disable-dev-shm-usage \
    --no-first-run \
    --remote-debugging-address=0.0.0.0 \
    --remote-debugging-port=9222 \
    --remote-allow-origins=* \
    --window-size=1280,800 \
    --window-position=0,0 \
    --user-data-dir=/tmp/chromium \
    "${LAB_BROWSER_URL:-about:blank}" \
    >/var/log/chromium.log 2>&1 &
  x11vnc \
    -display :1 \
    -forever \
    -shared \
    -nopw \
    -localhost \
    -rfbport 5900 \
    >/var/log/x11vnc.log 2>&1 &
  websockify \
    --web=/usr/share/novnc \
    0.0.0.0:6080 \
    127.0.0.1:5900 \
    >/var/log/novnc.log 2>&1 &
fi

exec /usr/sbin/sshd -D -e
