#!/bin/bash
set -euo pipefail
sprint_python="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
export PGHOST=127.0.0.1
random_secret() { "$sprint_python" -c 'from secrets import token_urlsafe; print(token_urlsafe(48))'; }
database="joseph_435_postman_$("$sprint_python" -c 'from secrets import token_hex; print(token_hex(6))')"
createdb "$database"
scratch="$(mktemp -d)"
lab_pid=
cleanup() {
    if [[ -n "$lab_pid" ]]; then
        kill "$lab_pid" 2>/dev/null || true
        wait "$lab_pid" 2>/dev/null || true
    fi
    dropdb --force "$database"
    rm -rf "$scratch"
}
trap cleanup EXIT
export DATABASE_URL="postgresql+psycopg://$(id -un)@127.0.0.1:${PGPORT:-5432}/$database"
export JWT_SECRET="$(random_secret)" SERVICE_SECRET="$(random_secret)" LAB_PASSWORD="$(random_secret)"
export AUTH_RATE_LIMIT=3 AUTH_RATE_WINDOW_SECONDS=60
export USERS_URL=http://127.0.0.1:8301 ASSETS_URL=http://127.0.0.1:8302 INCIDENTS_URL=http://127.0.0.1:8303
"$sprint_python" -m alembic upgrade head
"$sprint_python" -m scripts.sprint2.postman_lab >"$scratch/server.log" 2>&1 &
lab_pid=$!
for i in {1..40}; do
    if curl -fsS --max-time 1 http://127.0.0.1:8303/Joseph-Ghanem/health >/dev/null 2>&1; then
        break
    fi
    sleep 0.25
done
"$sprint_python" - "$scratch/environment.json" <<'PY'
import json
import os
import sys

with open(sys.argv[1], 'w') as target:
    json.dump({'name': 'Sprint II disposable lab', 'values': [
        {'key': 'labPassword', 'value': os.environ['LAB_PASSWORD'], 'enabled': True}
    ]}, target)
PY
postman collection run postman/Joseph-Sprint-II.postman_collection.json -e "$scratch/environment.json" --disable-unicode
