"""Create credentials for a new local Compose deployment."""
from pathlib import Path
from secrets import token_urlsafe

ROOT = Path(__file__).resolve().parents[2]
destination = ROOT / '_local/sprint2-secrets'
password = token_urlsafe(36)
destination.mkdir(mode=0o700)
for name, value in {
    'postgres_password': password,
    'database_url': f'postgresql+psycopg://joseph:{password}@postgres:5432/joseph_sprint2',
    'jwt_secret': token_urlsafe(48),
    'service_secret': token_urlsafe(48),
}.items():
    # Compose Desktop mounts these files into containers with different UIDs.
    # The enclosing host directory is accessible only to its owner.
    with (destination / name).open('x') as secret:
        secret.write(value + '\n')
    (destination / name).chmod(0o444)
print('Created ignored local Compose secrets')
