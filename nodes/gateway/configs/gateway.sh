#!/usr/bin/env bash
set -euo pipefail

ip link add br0 type bridge 2>/dev/null || true
for IF_PATH in /sys/class/net/eth*; do
  IF="${IF_PATH##*/}"
  [[ "$IF" == "eth0" ]] && continue
  ip link set "$IF" master br0
  ip link set "$IF" up
done
if [[ -n "${LAB_BRIDGE_MAC:-}" ]]; then
  ip link set br0 address "$LAB_BRIDGE_MAC"
fi
ip addr replace 10.30.50.254/24 dev br0
ip link set br0 up
sysctl -w net.ipv4.ip_forward=1 >/dev/null
echo "gateway ready on br0; ip_forward=1"
exec tail -f /dev/null
