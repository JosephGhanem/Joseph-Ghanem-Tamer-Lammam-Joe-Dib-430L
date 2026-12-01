#!/bin/bash
set -euo pipefail
root="$(git rev-parse --show-toplevel)"
sprint_python="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
before_ref="${2:-fe7466f}"
scratch="$(mktemp -d)"
database="joseph_435_profile_$("$sprint_python" -c 'from secrets import token_hex; print(token_hex(6))')"
export PGHOST=127.0.0.1
createdb "$database"
trap 'dropdb "$database"; rm -rf "$scratch"' EXIT
export DATABASE_URL="postgresql+psycopg://$(id -un)@127.0.0.1:${PGPORT:-5432}/$database"
export JWT_SECRET="$("$sprint_python" -c 'from secrets import token_urlsafe; print(token_urlsafe(48))')"
export SERVICE_SECRET="$("$sprint_python" -c 'from secrets import token_urlsafe; print(token_urlsafe(48))')"
git archive "$before_ref" | tar -x -C "$scratch"
mkdir -p "$scratch/scripts/sprint2"
cp "$root/scripts/sprint2/profile_services.py" "$scratch/scripts/sprint2/"
(
    cd "$scratch"
    "$sprint_python" -m alembic upgrade head
    "$sprint_python" -m scripts.sprint2.profile_services "$root/docs/evidence/sprint2/before" --seed
)
cd "$root"
"$sprint_python" -m alembic upgrade head
"$sprint_python" -m scripts.sprint2.profile_services "$root/docs/evidence/sprint2/after"
