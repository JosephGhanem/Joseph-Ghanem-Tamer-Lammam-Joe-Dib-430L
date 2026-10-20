"""Capture real Swagger executions of the learning example in isolated Chrome.

Optional tooling: python -m pip install --target _local/browser-python playwright
Run the practice API first. This never opens your personal Chrome profile.
"""
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_local/browser-python'))
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8004'
ROUTE = '/Tamer-Lammam/practice/ip-indicators/validate'
DIRECTORY = ROOT / 'docs/evidence/tamer-learning'
CASES = [
    ('valid-ipv4', 'Validate a valid IPv4 indicator', {'value': '192.0.2.10'}, 200, '192.0.2.10'),
    ('canonical-ipv6', 'Normalize a valid IPv6 indicator',
     {'value': '2001:0db8:0000:0000:0000:0000:0000:0001'}, 200, '2001:db8::1'),
    ('invalid-ipv4', 'Reject an invalid IPv4 indicator', {'value': '999.1.1.1'}, 422, None),
    ('missing-value', 'Reject a missing required value', {}, 422, None),
]


def main():
    DIRECTORY.mkdir(parents=True, exist_ok=True)
    captures = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=os.environ.get('CHROME_PATH', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'),
            headless=True,
        )
        try:
            page = browser.new_page(viewport={'width': 1440, 'height': 1600}, device_scale_factor=1)
            for slug, title, payload, expected, value in CASES:
                page.goto(BASE + '/Tamer-Lammam/docs', wait_until='networkidle')
                operation = page.locator('.swagger-ui .opblock').first
                operation.locator('.opblock-summary').click()
                operation.get_by_role('button', name='Try it out', exact=True).click()
                operation.locator('textarea.body-param__text').fill(json.dumps(payload, indent=2))
                with page.expect_response(lambda response: response.url == BASE + ROUTE
                                          and response.request.method == 'POST') as pending:
                    operation.get_by_role('button', name='Execute', exact=True).click()
                response = pending.value
                if response.status != expected:
                    raise RuntimeError(f'{slug}: expected {expected}, got {response.status}')
                body = response.json()
                if value is not None and body.get('value') != value:
                    raise RuntimeError(f'{slug}: unexpected canonical value')
                if expected == 422 and body.get('status') != 'error':
                    raise RuntimeError(f'{slug}: expected a validation error body')
                table = operation.locator('.live-responses-table')
                table.wait_for(state='visible')
                table.locator('.response-col_status').filter(has_text=str(expected)).wait_for()
                page.evaluate('document.fonts.ready')
                filename = 'Tamer-Lammam-' + slug + '.png'
                operation.screenshot(path=str(DIRECTORY / filename), animations='disabled')
                captures.append({
                    'file': filename, 'caption': 'Tamer Lammam — ' + title,
                    'method': 'POST', 'route': ROUTE, 'request': payload,
                    'status': response.status, 'response': body,
                    'captured_at': datetime.now(timezone.utc).isoformat(),
                    'scope': 'IP-validation learning example; required service APIs pending',
                })
                print(f'{response.status}: {filename}')
        finally:
            browser.close()
    (DIRECTORY / 'manifest.json').write_text(json.dumps({
        'source': 'Actual Swagger UI executions in an isolated local Chrome session; unmodified screenshot pixels',
        'screenshots': captures,
    }, indent=2) + '\n')
    lines = [
        '# Real learning-example screenshots (Tamer Lammam)', '',
        'These images show actual requests executed through the local FastAPI Swagger UI. '
        'They are application screenshots, not Postman desktop screenshots. They document '
        'the AI-assisted IP-validation exercise only; they do not prove completion of '
        'Threat Intelligence, Audit Logging, or Security Reports. No image pixels or '
        'response text were fabricated or altered.', '',
        'Each capture includes the submitted JSON, request URL, and live server response. '
        'The manifest records actual requests, responses, status codes, and capture times. '
        'No passwords or tokens are used by this learning endpoint.', '',
        'Reproduce with the practice server running:', '',
        '```sh',
        '.venv/bin/python -m pip install --target _local/browser-python playwright',
        '.venv/bin/python -m scripts.capture_tamer_practice',
        '```', '',
    ]
    for capture in captures:
        lines.extend(['## ' + capture['caption'], '',
                      f"`POST {ROUTE}` — HTTP {capture['status']}.", '',
                      f"![{capture['caption']}]({capture['file']})", ''])
    (DIRECTORY / 'README.md').write_text('\n'.join(lines))
    print(f'Captured {len(captures)} real learning-example screenshots.')


if __name__ == '__main__':
    main()
