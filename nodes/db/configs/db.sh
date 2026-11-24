#!/usr/bin/env bash
set -euo pipefail

exec docker-entrypoint.sh mariadbd --bind-address=0.0.0.0
