"""Real Swagger UI request/response screenshots; bearer tokens stay outside crops."""
import json
import os
import secrets
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'_local/browser-python'))
from playwright.sync_api import sync_playwright
from shared.models import now

P='/Tamer-Lammam'
DIRECTORY=ROOT/'docs/evidence/tamer-services'
BASES={'threats':'http://127.0.0.1:8004','logs':'http://127.0.0.1:8005','reports':'http://127.0.0.1:8006'}


def main():
    credentials=json.loads((ROOT/'_local/demo-credentials.json').read_text())
    captures=[]; DIRECTORY.mkdir(parents=True,exist_ok=True)
    previous_manifest=DIRECTORY/'manifest.json'
    previous=json.loads(previous_manifest.read_text()).get('captures',[]) if previous_manifest.exists() else []
    with sync_playwright() as playwright:
        browser=playwright.chromium.launch(executable_path=os.environ.get('CHROME_PATH','/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'),headless=True)
        try:
            page=browser.new_page(viewport={'width':1440,'height':1800},device_scale_factor=1)
            tokens={}; schemas={}
            for role,account in credentials.items():
                result=page.request.post('http://127.0.0.1:8001/Joseph-Ghanem/users/login',data={'identifier':account['username'],'password':account['password']})
                if result.status!=200:
                    raise RuntimeError('Private demo login failed')
                tokens[role]=result.json()['access_token']
            for service,base in BASES.items():
                schemas[service]=page.request.get(base+P+'/openapi.json').json()

            def capture(title,service,method,route,expected,role='admin',body=None,params=None):
                page.goto(BASES[service]+P+'/docs',wait_until='networkidle')
                page.locator('.swagger-ui .opblock').first.wait_for()
                page.locator('.auth-wrapper .authorize').click()
                page.locator('.dialog-ux input').fill(tokens[role])
                page.locator('.dialog-ux').get_by_role('button',name='Apply credentials',exact=True).click()
                page.locator('.dialog-ux').get_by_role('button',name='Close',exact=True).click()
                definition=schemas[service]['paths'][P+route][method.lower()]
                operation=page.locator(f'[id="operations-{definition["tags"][0]}-{definition["operationId"]}"]')
                operation.locator('.opblock-summary').click()
                operation.get_by_role('button',name='Try it out',exact=True).click()
                for key,value in (params or {}).items():
                    field=operation.locator(f'input[placeholder="{key}"]')
                    if field.count():
                        field.fill(str(value))
                    else:
                        operation.locator('.parameters-container tr').filter(has_text=key).locator('select').select_option(str(value))
                if body is not None:
                    operation.locator('textarea.body-param__text').fill(json.dumps(body,indent=2))
                with page.expect_response(lambda response: response.url.startswith(BASES[service]+P) and response.request.method==method) as pending:
                    operation.get_by_role('button',name='Execute',exact=True).click()
                response=pending.value
                if response.status!=expected:
                    raise RuntimeError(f'{title}: expected {expected}, got {response.status}')
                table=operation.locator('.live-responses-table'); table.wait_for()
                table.locator('.response-col_status').filter(has_text=str(expected)).wait_for()
                slug=str(len(captures)+1).zfill(2)+'-'+title.lower().replace(' ','-')
                request_file=None
                if body is not None:
                    request_file=slug+'-request.png'
                    operation.locator('textarea.body-param__text').screenshot(path=str(DIRECTORY/request_file),animations='disabled')
                operation.locator('.request-url').evaluate('(el) => el.scrollIntoView({block:"start"})')
                start=operation.locator('.request-url').bounding_box(); end=table.bounding_box()
                scroll=page.evaluate('window.scrollY')
                # Start at the URL element itself: GET curl commands can end
                # with a bearer header immediately above it. Never pad upward.
                top=max(0,scroll+start['y'])
                curl=operation.locator('.curl-command')
                if curl.count():
                    curl_box=curl.bounding_box()
                    if curl_box and top < scroll+curl_box['y']+curl_box['height']-1:
                        raise RuntimeError('Refusing a screenshot crop that intersects the curl command')
                response_file=slug+'-response.png'
                page.screenshot(path=str(DIRECTORY/response_file),full_page=True,clip={
                    'x':min(start['x'],end['x']),'y':top,'width':max(start['width'],end['width']),
                    'height':scroll+end['y']+end['height']-top+8},animations='disabled')
                data=None if expected==204 else response.json()
                captures.append({'caption':'Tamer Lammam — '+title,'service':service,'method':method,'route':P+route,'role':role,
                                 'status':response.status,'request':body,'parameters':params or {},'request_file':request_file,
                                 'response_file':response_file,'response':data,'captured_at':now().isoformat()})
                print(f'{response.status}: {title}',flush=True)
                return data

            suffix=secrets.token_hex(6)
            body={'threat_type':'Domain','threat_value':'capture-'+suffix+'.example','description':'Synthetic screenshot verification indicator.','severity':'High','source':'Tamer screenshot lab'}
            threat=capture('Create threat','threats','POST','/threats',201,body=body)
            capture('List threats','threats','GET','/threats',200,params={'limit':2})
            capture('Retrieve threat','threats','GET','/threats/{threat_id}',200,params={'threat_id':threat['id']})
            capture('Search threats','threats','GET','/threats/search',200,params={'threat_type':'Domain','source':'Tamer screenshot lab','limit':2})
            capture('Update threat','threats','PUT','/threats/{threat_id}',200,body={'severity':'Critical','description':'Reviewed synthetic indicator'},params={'threat_id':threat['id']})
            capture('Reject duplicate indicator','threats','POST','/threats',409,body=body)
            capture('Reject invalid IP','threats','POST','/threats',422,body={**body,'threat_type':'IP Address','threat_value':'999.1.1.1'})
            capture('Reject analyst threat deletion','threats','DELETE','/threats/{threat_id}',403,role='analyst',params={'threat_id':threat['id']})
            capture('Delete threat','threats','DELETE','/threats/{threat_id}',204,params={'threat_id':threat['id']})
            log=capture('Create audit record','logs','POST','/logs',201,body={'user_id':credentials['employee']['id'],'action':'screenshot_review','description':'Synthetic record created by the administrator during actual execution.','severity':'Information','related_service':'tamer_screenshots'})
            capture('List audit logs','logs','GET','/logs',200,role='auditor',params={'limit':2})
            capture('Retrieve audit record','logs','GET','/logs/{log_id}',200,params={'log_id':log['id']})
            capture('Search audit logs','logs','GET','/logs/search',200,params={'action':'screenshot_review','limit':2})
            capture('Retrieve logs by user','logs','GET','/logs/user/{user_id}',200,params={'user_id':credentials['employee']['id'],'limit':2})
            capture('Automatic failed login logs','logs','GET','/logs/search',200,params={'action':'login_failed','limit':2})
            capture('Automatic permission violation logs','logs','GET','/logs/search',200,params={'action':'permission_denied','limit':2})
            capture('Reject analyst log deletion','logs','DELETE','/logs/{log_id}',403,role='analyst',params={'log_id':log['id']})
            capture('Delete audit record','logs','DELETE','/logs/{log_id}',204,params={'log_id':log['id']})
            for name in ['summary','incidents','assets','threats','activity']:
                capture('Generate '+name+' report','reports','GET','/reports/'+name,200,role='auditor')
            capture('Generate vulnerabilities report','reports','GET','/reports/vulnerabilities',200,role='auditor')
            capture('Reject analyst report access','reports','GET','/reports/summary',403,role='analyst')
        finally:
            browser.close()
    (DIRECTORY/'manifest.json').write_text(json.dumps({'source':'Unmodified pixel crops from real Swagger UI executions. Bearer credentials and curl commands are outside all response crops. Request-body images are separate.','captures':captures},indent=2)+'\n')
    current_files={r[field] for r in captures for field in ['request_file','response_file'] if r.get(field)}
    for record in previous:
        for field in ['request_file','response_file']:
            filename=record.get(field)
            if filename and Path(filename).name==filename and filename not in current_files:
                path=DIRECTORY/filename
                if path.exists():
                    path.unlink()
    gallery=['# Actual service execution screenshots (Tamer Lammam)','',
             'Real local Swagger executions, captured in isolated Chrome. These are application screenshots, not Postman desktop screenshots. Bearer tokens stay outside the response crops; request bodies have separate unmodified captures. All 18 required endpoint handlers have successful execution evidence, including the vulnerability report sourced from Joe’s running API.','',
             'Reproduce with `.venv/bin/python -m scripts.capture_tamer_services` after starting services and installing the optional Playwright tooling described in the learning gallery.','']
    for entry in captures:
        gallery.extend(['## '+entry['caption'],'',f'`{entry["method"]} {entry["route"]}` — {entry["role"]}; HTTP {entry["status"]}.',''])
        if entry['request_file']:
            gallery.extend([f'![{entry["caption"]} — request]({entry["request_file"]})',''])
        gallery.extend([f'![{entry["caption"]} — actual server response]({entry["response_file"]})',''])
    (DIRECTORY/'README.md').write_text('\n'.join(gallery))
    print(f'Saved {len(captures)} executed cases and their real screenshots.')


if __name__=='__main__':
    main()
