#!/usr/bin/env bash

data_if() {
  ip -o -4 addr show | awk -v ip="${LAB_IP}" '$4 ~ "^"ip"/" {print $2; exit}'
}

make_flag() {
  local name="$1"
  local path="/run/lab/${name}.flag"
  local seed
  mkdir -p /run/lab
  if [[ ! -s "$path" ]]; then
    seed="${LAB_SCENARIO_ID:-scenario}:${LAB_STUDENT_ID:-student}:${name}"
    printf 'flag{%s-%s}\n' \
      "${LAB_SCENARIO_ID:-scenario}" \
      "$(printf '%s' "$seed" | sha256sum | cut -c1-24)" >"$path"
  fi
}

wait_port() {
  local host="$1"
  local port="$2"
  local timeout="${3:-60}"
  for _ in $(seq 1 "$timeout"); do
    if (echo >"/dev/tcp/$host/$port") >/dev/null 2>&1; then
      return 0
    fi
    sleep 1
  done
  return 1
}
