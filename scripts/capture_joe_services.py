"""Execute the Postman scenarios in real Swagger UI and capture unmodified crops.

This is Swagger evidence, not Postman desktop evidence. Login tokens never appear
in screenshots or the public manifest. Only safe response regions are captured.
"""
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit
from shared.models import now

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'_local/browser-python'))
from playwright.sync_api import sync_playwright

DIRECTORY = ROOT/'docs/evidence/joe-services'


def main():
    collection = json.loads((ROOT/'postman/Joe-Dib.postman_collection.json').read_text())
    environment = json.loads((ROOT/'_local/joe-postman.environment.json').read_text())
    values = {v['key']:v['value'] for v in environment['values']}
    captures, consoles = [], []
    DIRECTORY.mkdir(parents=True,exist_ok=True)

    def substitute(value):
        if isinstance(value,str):
            return re.sub(r'\{\{([^}]+)\}\}',lambda m: str(values[m[1]]),value)
        return value

    with sync_playwright() as playwright:
        browser=playwright.chromium.launch(executable_path=os.environ.get('CHROME_PATH','/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'),headless=True)
        try:
            page=browser.new_page(viewport={'width':1440,'height':1800},device_scale_factor=1)
            page.on('pageerror', lambda error: consoles.append(str(error)))
            for item in collection['item']:
                req=item['request']; method=req['method']; url=substitute(req['url'])
                parsed=urlsplit(url); base=parsed.scheme+'://'+parsed.netloc
                body=json.loads(substitute(req['body']['raw'])) if 'body' in req else None
                test='\n'.join(item['event'][0]['script']['exec'])
                expected=int(re.search(r'HTTP (\d+)',test)[1])
                auth=req.get('auth',{}); token=substitute(auth['bearer'][0]['value']) if auth.get('type')=='bearer' else None
                title=item['name'].removeprefix('Joe Dib — ')
                # Authentication and fixture provisioning use actual HTTP. Never
                # render successful login payloads (they contain bearer tokens).
                if title.startswith('Login ') or title=='Create affected asset':
                    result=page.request.fetch(url,method=method,data=body,
                                              headers={'Authorization':'Bearer '+token} if token else {})
                    if result.status != expected:
                        raise RuntimeError(f'{title}: HTTP {result.status}, expected {expected}')
                    data=result.json()
                else:
                    prefix='/Joe-Dib' if parsed.port in (8007,8008,8009) else ('/Tamer-Lammam' if parsed.port==8006 else '/Joseph-Ghanem')
                    schema=page.request.get(base+prefix+'/openapi.json').json()
                    matched=None
                    for route, methods in schema['paths'].items():
                        if method.lower() not in methods:
                            continue
                        pattern=re.sub(r'\{[^}]+\}',r'([^/]+)',route)
                        match=re.fullmatch(pattern,parsed.path)
                        if match:
                            params=dict(zip(re.findall(r'\{([^}]+)\}',route), match.groups()))
                            params.update(dict(parse_qsl(parsed.query)))
                            matched=(route,methods[method.lower()],params)
                            break
                    if matched is None:
                        raise RuntimeError('No OpenAPI route for '+parsed.path)
                    route, definition, params = matched
                    page.goto(base+prefix+'/docs',wait_until='networkidle')
                    page.locator('.swagger-ui .opblock').first.wait_for()
                    if token:
                        page.locator('.auth-wrapper .authorize').click()
                        page.locator('.dialog-ux input').fill(token)
                        page.locator('.dialog-ux').get_by_role('button',name='Apply credentials',exact=True).click()
                        page.locator('.dialog-ux').get_by_role('button',name='Close',exact=True).click()
                    operation=page.locator(f'[id="operations-{definition["tags"][0]}-{definition["operationId"]}"]')
                    operation.locator('.opblock-summary').click()
                    operation.get_by_role('button',name='Try it out',exact=True).click()
                    for key,value in params.items():
                        field=operation.locator(f'input[placeholder="{key}"]')
                        if field.count():
                            field.fill(str(value))
                        else:
                            operation.locator('.parameters-container tr').filter(has_text=key).locator('select').select_option(str(value))
                    if body is not None:
                        operation.locator('textarea.body-param__text').fill(json.dumps(body,indent=2))
                    with page.expect_response(lambda response: response.url.startswith(base+prefix) and response.request.method==method) as pending:
                        operation.get_by_role('button',name='Execute',exact=True).click()
                    response=pending.value
                    if response.status!=expected:
                        raise RuntimeError(f'{title}: expected {expected}, got {response.status}')
                    table=operation.locator('.live-responses-table'); table.wait_for()
                    table.locator('.response-col_status').filter(has_text=str(expected)).wait_for()
                    slug=str(len(captures)+1).zfill(2)+'-'+re.sub(r'[^a-z0-9]+','-',title.lower()).strip('-')
                    request_file=None
                    if body is not None:
                        request_file=slug+'-request.png'
                        operation.locator('textarea.body-param__text').screenshot(path=str(DIRECTORY/request_file),animations='disabled')
                    operation.locator('.request-url').evaluate('(el) => el.scrollIntoView({block:"start"})')
                    start=operation.locator('.request-url').bounding_box(); end=table.bounding_box()
                    scroll=page.evaluate('window.scrollY'); top=max(0,scroll+start['y']-28)
                    response_file=slug+'-response.png'
                    page.screenshot(path=str(DIRECTORY/response_file),full_page=True,clip={
                        'x':min(start['x'],end['x']),'y':top,'width':max(start['width'],end['width']),
                        'height':scroll+end['y']+end['height']-top+8},animations='disabled')
                    data=None if expected==204 else response.json()
                    public_body={k:('[redacted]' if k=='password' else v) for k,v in body.items()} if body else None
                    captures.append({'caption':'Joe Dib — '+title,'method':method,'route':route,'parameters':params,
                                     'status':expected,'request':public_body,'response':data,'request_file':request_file,
                                     'response_file':response_file,'captured_at':now().isoformat()})
                for variable,field in re.findall(r'pm.environment.set\("([^"]+)", pm.response.json\(\).([^);]+)\)',test):
                    values[variable]=data[field]
                print(f'{expected}: {title}',flush=True)
        finally:
            browser.close()
    (DIRECTORY/'manifest.json').write_text(json.dumps({'source':'Actual Swagger UI executions; unmodified request/response crops. Login credentials and bearer tokens excluded.',
                                                      'browser_page_errors':consoles,'captures':captures},indent=2)+'\n')
    gallery=['# Actual execution screenshots (Joe Dib)','',
             'Unmodified crops from real Swagger UI operations on the local PostgreSQL-backed system. These are Swagger screenshots, not Postman desktop screenshots. '
             'Every caption names Joe Dib and the API purpose. Synthetic input data was sent to actual running APIs. '
             'Login succeeds privately; successful login bodies are excluded because they contain bearer credentials. '
             'The failed-login capture shows the real error. See the manifest for timestamps, request bodies, and responses.', '',
             'Reproduce: start the backend, prepare the private Postman environment, then run `.venv/bin/python -m scripts.capture_joe_services`. '
             'Requires the optional Playwright installation under `_local/browser-python` and installed Chrome.','']
    for capture in captures:
        gallery.extend(['## '+capture['caption'],'',f'`{capture["method"]} {capture["route"]}` — HTTP {capture["status"]}.',''])
        if capture['request_file']:
            gallery.extend([f'![{capture["caption"]} — request]({capture["request_file"]})',''])
        gallery.extend([f'![{capture["caption"]} — actual response]({capture["response_file"]})',''])
    (DIRECTORY/'README.md').write_text('\n'.join(gallery))
    print(f'Saved {len(captures)} actual executions; {len(consoles)} browser page errors.')


if __name__ == '__main__':
    main()
