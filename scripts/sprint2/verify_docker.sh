#!/bin/bash
set -euo pipefail
compose() { docker compose -f compose.sprint2.yaml "$@"; }
health() {
    local port="$1"
    for _ in {1..30}; do
        if curl -fsS "http://127.0.0.1:$port/Joseph-Ghanem/health" 2>/dev/null; then
            echo
            return
        fi
        sleep 1
    done
    return 1
}
compose ps -a
docker network inspect joseph-sprint2_default --format '{{range .Containers}}{{println .Name}}{{end}}'
docker volume inspect joseph-sprint2_pgdata --format '{{.Name}} {{.Driver}}'
for port in 8001 8002 8003; do health "$port"; done

# The disposable stack supplies a credential internally. Only status and generated IDs are printed.
compose exec -T users python - <<'PY'
from secrets import token_hex, token_urlsafe
from httpx import Client

prefix = '/Joseph-Ghanem'
with Client(timeout=10) as api:
    username = 'docker_' + token_hex(6)
    password = "Aa9!" + token_urlsafe(24)
    record = api.post(f'http://users:8001{prefix}/users/register', json={
        'username': username, 'password': password, 'full_name': 'Docker reporter',
        'email': username + '@example.com', 'department': 'Lab'})
    record.raise_for_status()
    login = api.post(f'http://users:8001{prefix}/users/login', json={'identifier': username, 'password': password})
    login.raise_for_status()
    headers = {'Authorization': 'Bearer ' + login.json()['access_token']}
    for host, resource in [('users:8001', f'users/{username}'), ('incidents:8003', 'incidents')]:
        response = api.get(f'http://{host}{prefix}/{resource}', headers=headers)
        response.raise_for_status()
        print(f'Docker cross-service authentication {resource.split("/")[0]}: HTTP {response.status_code}')
    print(f'Docker persistent test user ID: {record.json()["id"]}')
PY

for service in users assets incidents; do
    compose stop "$service"
    compose ps -a "$service"
    compose start "$service"
done
for port in 8001 8002 8003; do health "$port"; done
compose restart postgres
for port in 8001 8002 8003; do health "$port"; done
compose exec -T postgres psql -U joseph -d joseph_sprint2 -Atc "SELECT COUNT(*) FROM users WHERE username LIKE 'docker_%'"
compose logs --tail=10 users assets incidents
