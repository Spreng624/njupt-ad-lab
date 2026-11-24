#!/usr/bin/env bash
set -euo pipefail

: "${LAB_STUDENT_ID:?LAB_STUDENT_ID is required}"
LAB_USER="$LAB_STUDENT_ID"
if [[ ! "$LAB_USER" =~ ^[A-Za-z][A-Za-z0-9._-]*$ ]]; then
  printf 'invalid Linux username from LAB_STUDENT_ID: %s\n' "$LAB_USER" >&2
  exit 1
fi

if ! id "$LAB_USER" >/dev/null 2>&1; then
  useradd --create-home --shell /bin/bash "$LAB_USER"
fi
cat >/etc/sudoers.d/90-njupt-ad-lab <<EOF
Defaults env_keep += "LAB_SCENARIO_ID LAB_STUDENT_ID LAB_IP LAB_IF LAB_PREFIX"
$LAB_USER ALL=(ALL:ALL) NOPASSWD:ALL
EOF
chmod 0440 /etc/sudoers.d/90-njupt-ad-lab

cat >"/home/$LAB_USER/.bashrc" <<'EOF'
if [[ $- == *i* ]]; then
  if [[ $(id -u) -eq 0 ]]; then
    __lab_sigil='#'
  else
    __lab_sigil='$'
  fi
  PS1='┌──(\u㉿\h)-[\w]\n└─'"${__lab_sigil}"' '
  unset __lab_sigil
fi
EOF
chown "$LAB_USER:$LAB_USER" "/home/$LAB_USER/.bashrc"

cat >/root/.bashrc <<'EOF'
if [[ $- == *i* && $(id -u) -eq 0 && -n "${LAB_STUDENT_ID:-}" ]]; then
  exec sudo -iu "$LAB_STUDENT_ID"
fi
EOF

sysctl -w net.ipv4.ip_forward=1 >/dev/null
mkdir -p /captures /tmp/lab

case "${LAB_SCENARIO_ID:-}" in
  06|07|08|09|10|11)
    printf '10.31.50.10 app.lab.test\n' >>/etc/hosts
    printf '10.31.50.20 db.lab.test\n' >>/etc/hosts
    printf '10.31.50.21 bot.lab.test\n' >>/etc/hosts
    printf '10.31.50.99 evil.lab.test\n' >>/etc/hosts
    cat <<BANNER
==============================================================
 njupt-ad-lab: ${LAB_SCENARIO_ID}
 identity: ${LAB_USER} (sudo enabled)
 app      http://app.lab.test
 bot      http://bot.lab.test:8080/report?url=...
 callback http://evil.lab.test:8000
==============================================================
 tools: sqlmap nikto ffuf curl tshark
BANNER
    ;;
  *)
    printf '10.30.50.10 app.intranet.lab server.intranet.lab\n' >>/etc/hosts
    cat <<BANNER
==============================================================
 njupt-ad-lab: ${LAB_SCENARIO_ID}
 identity: ${LAB_USER} (sudo enabled)
 server   10.30.50.10
 victim   10.30.50.21
 dns      10.30.50.53
 gateway  10.30.50.254
==============================================================
 tools: nmap rustscan masscan arp-scan tshark tcpdump hydra john nikto scapy
 helpers: /opt/tools/arp_spoof.py /opt/tools/dns_spoof.py /opt/tools/sniff-sim.py
BANNER
    ;;
esac

exec tail -f /dev/null
