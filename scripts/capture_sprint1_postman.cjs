/* Execute the team's real requests in Postman's signed-out desktop client.
 * Uses only UI controls over a localhost CDP connection. Screenshots are
 * unmodified panel crops. Password bodies, auth headers and JWTs are excluded.
 * Start scripts.sprint1_evidence_session and Postman with an isolated profile.
 * Optional tools: npm install --prefix _local/evidence-tools playwright newman
 */
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const {execFileSync} = require('child_process');
const {chromium} = require('../_local/evidence-tools/node_modules/playwright');
const ROOT = path.resolve(__dirname, '..');
process.chdir(ROOT);
const directory = path.join(ROOT, 'docs/evidence/sprint1/postman');
fs.mkdirSync(directory, {recursive: true});
const privatePath = path.join(ROOT, '_local/sprint1-ui-state.json');
const manifestPath = path.join(directory, 'manifest.json');
const session = JSON.parse(fs.readFileSync('_local/sprint1-session.json'));
let values = Object.fromEntries(Object.entries(session.urls).map(([k,v]) => [k+'_url',v]));
for (const [role, account] of Object.entries(session.accounts))
  for (const [field, value] of Object.entries(account)) values[role+'_'+field] = value;
values.service_key = session.env.SERVICE_SECRET;
values.run_id = Date.now().toString();
values.event_time = new Date().toISOString();
values.hash_indicator = crypto.randomUUID().replace(/-/g,'');
values.ip_indicator = '2001:db8:'+values.hash_indicator.substring(0,24).match(/.{1,4}/g).join(':');
let captures = [];
if (fs.existsSync(privatePath)) {
  const state = JSON.parse(fs.readFileSync(privatePath));
  if (state.database !== session.database) throw Error('UI state belongs to another session; archive/remove it first');
  values = state.values;
  captures = JSON.parse(fs.readFileSync(manifestPath)).captures;
}
const substitute = text => String(text).replace(/\{\{([^}]+)\}\}/g, (_,key) => {
  if (!(key in values)) throw Error('Missing private environment variable: '+key);
  return values[key];
});
function* flatten(items) {
  for (const item of items) if (item.item) yield* flatten(item.item); else yield item;
}
function snapshot(label, table) {
  execFileSync(process.env.EVIDENCE_PYTHON || path.join(ROOT,'.venv/bin/python'),
    ['-m','scripts.export_sprint1_database',label,...(table ? [table] : [])],
    {cwd:ROOT,stdio:'pipe'});
}
function safe(value) {
  if (Array.isArray(value)) return value.map(safe);
  if (value && typeof value === 'object') return Object.fromEntries(Object.entries(value).map(
    ([k,v]) => [k,/password|token|secret|service.key/i.test(k) ? '[excluded from shared evidence]' : safe(v)]));
  return value;
}
function save() {
  fs.writeFileSync(manifestPath,JSON.stringify({source:'Actual Postman desktop UI executions against disposable PostgreSQL. Images are unmodified panel crops. Credential bodies/headers and successful login token bodies are excluded.',captures},null,2)+'\n');
  fs.writeFileSync(privatePath,JSON.stringify({database:session.database,values}),{mode:0o600});
}

(async()=>{
  const port = fs.readFileSync(process.env.POSTMAN_PROFILE || '_local/postman-profile/DevToolsActivePort','utf8').split('\n')[0];
  const browser = await chromium.connectOverCDP('http://127.0.0.1:'+port);
  try {
    const page = browser.contexts()[0].pages()[0];
    page.setDefaultTimeout(8000);
    await page.setViewportSize({width:1600,height:1200});
    await page.keyboard.press('Escape');
    const editor = page.locator('#request-editor');
    async function textInput(locator,text) {
      if (await locator.evaluate(el=>el.isContentEditable)) await locator.click();
      else await locator.focus();
      await page.keyboard.press('Meta+A');
      await page.keyboard.press('Backspace'); await page.keyboard.insertText(text);
      await page.keyboard.press('Escape'); await page.keyboard.press('Tab');
    }
    let ordinal = 0;
    for (const owner of ['Joseph-Ghanem','Tamer-Lammam','Joe-Dib']) {
      const collection = JSON.parse(fs.readFileSync('postman/'+owner+'.postman_collection.json'));
      for (const item of flatten(collection.item)) {
        ordinal++;
        if (ordinal <= captures.length) continue;
        if (process.env.EVIDENCE_LIMIT && ordinal > Number(process.env.EVIDENCE_LIMIT)) return;
        const prerequest = (item.event||[]).filter(e=>e.listen==='prerequest').flatMap(e=>e.script.exec).join('\n');
        if (prerequest.includes("set('run_id'")) values.run_id = Date.now().toString();
        const req = item.request;
        const method = req.method;
        const url = substitute(typeof req.url === 'string' ? req.url : req.url.raw);
        const body = req.body ? substitute(req.body.raw) : null;
        const script = (item.event||[]).filter(e=>e.listen==='test').flatMap(e=>e.script.exec).join('\n');
        const expected = Number(script.match(/(?:status|HTTP) (\d{3})/)[1]);
        const alternate = script.match(/Expected status \d{3} or (\d{3})/);
        const allowed = alternate ? [expected,Number(alternate[1])] : [expected];
        const route = new URL(url).pathname;
        const title = item.name.replace(/^(Joseph Ghanem|Tamer Lammam|Joe Dib)\s*[—-]\s*/, '');
        const table = ({users:'users',assets:'assets',incidents:'incidents',threats:'threats',logs:'logs',
          vulnerabilities:'vulnerabilities',notifications:'notifications',playbooks:'playbooks',actions:'response_actions'})[route.split('/')[2]];
        const mutates = method !== 'GET' && expected < 300 && !route.endsWith('/login') && table;
        const id = String(ordinal).padStart(3,'0')+'-'+owner.toLowerCase()+'-'+title.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/-$/,'');
        if (mutates) snapshot(id+'-before',table);
        await page.getByPlaceholder('METHOD').click();
        await page.getByText(method,{exact:true}).filter({visible:true}).first().click();
        await textInput(page.locator('[contenteditable=true][role=combobox]').first(),url);
        await page.getByTestId('request-editor-tab--headers').click();
        if (await editor.locator('.goto-bulk-editor:visible').count())
          await editor.locator('.goto-bulk-editor:visible').click();
        const headers = (req.header||[]).filter(h=>!h.disabled).map(h=>h.key+': '+substitute(h.value));
        if (req.auth?.type === 'bearer') headers.push('Authorization: Bearer '+substitute(req.auth.bearer[0].value));
        if (body && !headers.some(h=>h.toLowerCase().startsWith('content-type:'))) headers.push('Content-Type: application/json');
        await editor.locator('textarea.textarea:visible').fill(headers.join('\n'));
        await page.getByTestId('request-editor-tab--body').click();
        if (body !== null) {
          await editor.getByText('raw',{exact:true}).click();
          const textDropdown = editor.getByText('Text',{exact:true}).filter({visible:true});
          if (await textDropdown.count()) {
            await textDropdown.click();
            await page.getByText('JSON',{exact:true}).filter({visible:true}).first().click();
          }
          await textInput(editor.locator('.monaco-editor:visible textarea').first(),JSON.stringify(JSON.parse(body)));
        } else await editor.getByText('none',{exact:true}).click();
        await page.waitForTimeout(140);
        await page.getByRole('button',{name:'Send',exact:true}).click();
        await page.waitForTimeout(550);
        await page.locator('.response-meta-status-code').filter({hasText:new RegExp('^('+allowed.join('|')+')$')}).waitFor();
        const actual = Number(await page.locator('.response-meta-status-code').innerText());
        if (!allowed.includes(actual)) throw Error(owner+' '+title+': expected '+allowed.join(' or ')+', got '+actual);
        const responseText = (await page.locator('.response-body-text-viewer .view-lines').allInnerTexts()).join('\n').replace(/\u00a0/g,' ');
        let response;
        try { response=JSON.parse(responseText); } catch { response=null; }
        for (const match of script.matchAll(/pm\.(?:environment|collectionVariables)\.set\(['"]([^'"]+)['"],\s*pm\.response\.json\(\)\.([^);]+)\)/g)) {
          if (actual >= 300) continue;
          const field=match[2];
          const fromText = responseText.match(new RegExp('"'+field+'"\\s*:\\s*("[^"\\n]*"|[0-9]+)'));
          const wrappedToken = field === 'access_token' ? responseText.match(/"access_token"\s*:\s*"([\s\S]*?)"/) : null;
          const value = response?.[field] ?? (wrappedToken ? wrappedToken[1].replace(/\s/g,'') : (fromText ? JSON.parse(fromText[1]) : undefined));
          if (value === undefined) throw Error('Cannot read response variable '+field+' for '+title);
          values[match[1]] = value;
        }
        const secretRequest = /"password"\s*:/.test(body||'');
        const tokenResponse = route.endsWith('/users/login') && actual === 200;
        const urlBox = await page.locator('[contenteditable=true][role=combobox]').first().boundingBox();
        const requestBox = await editor.boundingBox();
        const requestLastLine = body && !secretRequest ? await editor.locator('.monaco-editor:visible .view-line').last().boundingBox() : null;
        const requestBottom = requestLastLine ? Math.min(requestBox.y+requestBox.height,
          requestLastLine.y+requestLastLine.height+18) : requestBox.y+requestBox.height;
        const requestFile=id+'-request.png';
        await page.screenshot({path:path.join(directory,requestFile),scale:'css',clip:{
          x:requestBox.x,y:urlBox.y-12,width:requestBox.width,
          height:secretRequest ? urlBox.height+24 : requestBottom-urlBox.y+12}});
        const responseFile=id+'-response.png';
        if (tokenResponse) await page.locator('.response-meta-item__status').screenshot({path:path.join(directory,responseFile),scale:'css'});
        else {
          const panel=await page.locator('.response-viewer').boundingBox();
          const meta=await page.locator('.response-meta-item__status').boundingBox();
          const last=await page.locator('.response-body-text-viewer .view-line').last().boundingBox();
          const bottom=last ? Math.min(panel.y+panel.height,last.y+last.height+18) : panel.y+160;
          await page.screenshot({path:path.join(directory,responseFile),scale:'css',clip:{
            x:panel.x,y:Math.min(panel.y,meta.y),width:panel.width,height:bottom-Math.min(panel.y,meta.y)}});
        }
        if (mutates) snapshot(id+'-after',table);
        captures.push({owner:owner.replace(/-/g,' '),caption:owner.replace(/-/g,' ')+' — '+title,
          title,method,url,status:actual,expected:allowed.length>1 ? allowed : expected,request:body ? safe(JSON.parse(body)) : null,
          response:tokenResponse ? {note:'Successful login token body excluded; actual HTTP status captured'} : safe(response),
          request_file:requestFile,response_file:responseFile,credential_body_excluded:secretRequest,
          token_body_excluded:tokenResponse,captured_at:new Date().toISOString(),database_snapshots:mutates ? [id+'-before',id+'-after'] : []});
        save(); console.log(ordinal+'/187 '+actual+' '+owner+' — '+title);
      }
    }
    snapshot('schema-and-final-records');
    console.log('Completed all 187 Postman UI executions.');
  } finally { await browser.close(); }
})().catch(error=>{console.error(error.message);process.exitCode=1;});
