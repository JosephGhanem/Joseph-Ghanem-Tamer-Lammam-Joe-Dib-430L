"""Build ignored private environments from locally generated demo credentials."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    template = json.loads((ROOT/'postman/Joe-Dib.environment.example.json').read_text())
    accounts = json.loads((ROOT/'_local/demo-credentials.json').read_text())
    for value in template['values']:
        for role, account in accounts.items():
            for field in ['username','password','id']:
                if value['key'] == role+'_'+field:
                    value['value'] = str(account[field])
    for docker in [False, True]:
        content = json.loads(json.dumps(template))
        if docker:
            for value in content['values']:
                if value['key'].endswith('_url'):
                    value['value'] = value['value'].replace('127.0.0.1', 'host.docker.internal')
        path=ROOT/('_local/joe-postman'+('.docker' if docker else '')+'.environment.json')
        path.write_text(json.dumps(content,indent=2)+'\n')
        path.chmod(0o600)
    print('Prepared ignored private environments; no credentials printed.')


if __name__ == '__main__':
    main()
