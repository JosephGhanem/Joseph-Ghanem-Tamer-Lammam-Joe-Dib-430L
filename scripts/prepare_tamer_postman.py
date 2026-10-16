"""Create ignored, private Postman environments from the local demo accounts."""
import json
from pathlib import Path

from shared.config import settings

ROOT=Path(__file__).resolve().parents[1]


def main():
    accounts=json.loads((ROOT/'_local/demo-credentials.json').read_text())
    for docker in [False,True]:
        values=[]
        for role,account in accounts.items():
            for field in ['username','password','id']:
                value={'key':role+'_'+field,'value':str(account[field]),'enabled':True}
                if field=='password':
                    value['type']='secret'
                values.append(value)
        values.extend([{'key':'service_key','value':settings().service_secret,'type':'secret','enabled':True},
                       {'key':'run_id','value':'','enabled':True}])
        for source,port in [('users',8001),('assets',8002),('incidents',8003),('threats',8004),('logs',8005),('reports',8006),('vulnerabilities',8007)]:
            host='host.docker.internal' if docker else '127.0.0.1'
            values.append({'key':source+'_url','value':f'http://{host}:{port}','enabled':True})
        suffix='.docker' if docker else ''
        output=ROOT/f'_local/tamer-postman{suffix}.environment.json'
        output.write_text(json.dumps({'name':'Tamer local verification (private credentials)','values':values,'_postman_variable_scope':'environment'},indent=2)+'\n')
        output.chmod(0o600)
    print('Created private desktop and Docker Postman environments in ignored _local/. Never commit them.')


if __name__=='__main__':
    main()
