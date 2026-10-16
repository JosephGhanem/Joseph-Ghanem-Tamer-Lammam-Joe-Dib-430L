"""Capture an explicitly labeled viewer of actual authenticated GitHub API data."""
import argparse
import html
import json
import os
import subprocess
import sys
from pathlib import Path
from shared.models import now

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'_local/browser-python'))
from playwright.sync_api import sync_playwright


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--gh',default='gh',help='Path to the authenticated GitHub CLI')
    options=parser.parse_args()
    repo='JosephGhanem/Joseph-Ghanem-Tamer-Lammam-Joe-Dib-430L'
    def api(path):
        return json.loads(subprocess.check_output([options.gh,'api',path],text=True))
    account=api('user')
    if account['login'].lower()!='djoe2490':
        raise SystemExit('Expected djoe2490; refusing to attribute another account.')
    commits=api('repos/'+repo+'/commits?sha=joe-services&per_page=12')
    records=[{'sha':c['sha'],'github_author':(c.get('author') or {}).get('login'),
              'git_author':c['commit']['author']['name'],'date':c['commit']['author']['date'],
              'message':c['commit']['message'],'url':c['html_url']} for c in commits]
    pulls=api('repos/'+repo+'/pulls?state=open&head=JosephGhanem:joe-services')
    snapshot={'captured_at':now().isoformat(),'source':'Authenticated GitHub API, rendered in a simple local Chrome viewer; not a GitHub website screenshot.',
              'repository':repo,'branch':'joe-services','authenticated_account':account['login'],
              'commits':records,'pull_requests':[{'number':p['number'],'url':p['html_url'],'draft':p['draft'],'author':p['user']['login']} for p in pulls]}
    directory=ROOT/'docs/evidence/joe-github'; directory.mkdir(parents=True,exist_ok=True)
    (directory/'history.json').write_text(json.dumps(snapshot,indent=2)+'\n')
    rows=''.join('<tr>'+''.join('<td>'+html.escape(str(r[k]))+'</td>' for k in ['sha','github_author','git_author','date','message'])+'</tr>' for r in records)
    content='<html><head><meta charset="utf-8"><style>body{font:16px system-ui;margin:30px;color:#14263a}table{border-collapse:collapse;width:100%;font-size:13px}td,th{border:1px solid #aab;padding:10px;text-align:left;max-width:250px;overflow-wrap:anywhere}th{background:#eef3f7}</style></head><body><h1>Joe Dib — Actual GitHub Commit History</h1><p>'+html.escape(repo)+' | joe-services | authenticated account: '+html.escape(account['login'])+'</p><p>Actual authenticated GitHub API results in a local viewer. This is not the GitHub website UI. Teammates retain their original authorship.</p><p>Snapshot: '+html.escape(snapshot['captured_at'])+'</p><table><tr><th>Commit</th><th>GitHub author</th><th>Git author</th><th>Date</th><th>Message</th></tr>'+rows+'</table></body></html>'
    viewer=directory/'history.html'; viewer.write_text(content)
    with sync_playwright() as playwright:
        browser=playwright.chromium.launch(executable_path=os.environ.get('CHROME_PATH','/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'),headless=True)
        try:
            page=browser.new_page(viewport={'width':1600,'height':1100})
            page.goto(viewer.as_uri()); page.screenshot(path=str(directory/'history.png'),full_page=True)
        finally:
            browser.close()
    (directory/'README.md').write_text('# GitHub history evidence (Joe Dib)\n\nThis screenshot shows actual authenticated GitHub API commit data rendered in a labeled local Chrome viewer. It is not the GitHub website UI. The snapshot precedes the commit adding this evidence. Raw data is preserved in `history.json`; no access token is included.\n\n![Joe Dib — Actual GitHub history](history.png)\n')
    print('Captured real GitHub history; authenticated account:',account['login'])


if __name__=='__main__':
    main()
