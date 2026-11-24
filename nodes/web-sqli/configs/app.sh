#!/usr/bin/env bash
set -euo pipefail
source /common/lib.sh

ip link add br0 type bridge 2>/dev/null || true
for IF_PATH in /sys/class/net/eth*; do
  IF="${IF_PATH##*/}"
  [[ "$IF" == "eth0" ]] && continue
  ip link set "$IF" master br0
  ip link set "$IF" up
done
ip addr replace 10.31.50.10/24 dev br0
ip link set br0 up

mkdir -p /run/lab
if [[ "${LAB_WEB_FEATURE:-}" == "ssrf" ]]; then
  make_flag ssrf
fi
if [[ "${LAB_WEB_FEATURE:-}" == "upload" ]]; then
  make_flag upload
fi

if [[ -n "${DB_HOST:-}" ]]; then
  for _ in $(seq 1 90); do
    if (echo >/dev/tcp/"${DB_HOST}"/3306) >/dev/null 2>&1; then
      break
    fi
    sleep 1
  done

  seed="${LAB_SCENARIO_ID:-web}:${LAB_STUDENT_ID:-student}"
  for _ in $(seq 1 60); do
    if php -r '
      $seed = getenv("LAB_SEED");
      $pdo = new PDO(
        "mysql:host=" . getenv("DB_HOST") . ";dbname=" . getenv("DB_NAME") . ";charset=utf8mb4",
        getenv("DB_USER"),
        getenv("DB_PASS"),
        [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]
      );
      $active = getenv("LAB_WEB_FEATURE");
      foreach (["sqli", "csrf", "xss", "upload"] as $name) {
        $flag = $name === $active
          ? "flag{" . getenv("LAB_SCENARIO_ID") . "-" . hash("sha256", $seed . "-" . $name) . "}"
          : "";
        $stmt = $pdo->prepare("UPDATE secrets SET flag = ? WHERE name = ?");
        $stmt->execute([$flag, $name]);
      }
      $orderFlag = $active === "idor"
        ? "flag{" . getenv("LAB_SCENARIO_ID") . "-" . hash("sha256", $seed . "-order") . "}"
        : "";
      $pdo->prepare("UPDATE orders SET flag = ? WHERE id = 2")->execute([$orderFlag]);
    ' >/dev/null 2>&1; then
      break
    fi
    sleep 1
  done
fi

if [[ "${LAB_WEB_FEATURE:-}" == "ssrf" ]]; then
  python3 /opt/internal_metadata.py >/var/log/internal-metadata.log 2>&1 &
fi
exec apache2-foreground
