// Optional developer tool: uses a fresh Chrome profile, never your personal profile.
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '..');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || path.join(root, '_local/browser/node_modules/playwright'));
const prefix = '/Joseph-Ghanem';
const bases = {users:'http://127.0.0.1:8001', assets:'http://127.0.0.1:8002', incidents:'http://127.0.0.1:8003'};

async function main() {
  const credentials = JSON.parse(fs.readFileSync(path.join(root, '_local/demo-credentials.json')));
  const directory = path.join(root, 'docs/evidence/screenshots');
  fs.mkdirSync(directory, {recursive:true});
  const browser = await chromium.launch({executablePath:process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless:true});
  const page = await browser.newPage({viewport:{width:1440,height:1400},deviceScaleFactor:1});
  const priorManifest=path.join(directory,'manifest.json');
  const previousCaptures=fs.existsSync(priorManifest) ? JSON.parse(fs.readFileSync(priorManifest)).screenshots : [];
  const tokens = {}, schemas = {}, captures = [];
  try {
    for (const [role, account] of Object.entries(credentials)) {
      const response = await page.request.post(bases.users+prefix+'/users/login', {data:{identifier:account.username, password:account.password}});
      if (response.status() !== 200) throw new Error('Demo login failed for '+role);
      tokens[role] = (await response.json()).access_token;
    }
    for (const [name, base] of Object.entries(bases)) {
      const response = await page.request.get(base+prefix+'/openapi.json');
      schemas[name] = await response.json();
    }
    async function capture(title, service, method, route, expected, {role=null, body=null, params={}, hideResponseBody=false}={}) {
      await page.goto(bases[service]+prefix+'/docs');
      await page.locator('.swagger-ui .opblock').first().waitFor();
      if (role) {
        await page.locator('.auth-wrapper .authorize').click();
        await page.locator('.dialog-ux input').fill(tokens[role]);
        await page.locator('.dialog-ux').getByRole('button',{name:'Apply credentials',exact:true}).click();
        await page.locator('.dialog-ux').getByRole('button',{name:'Close',exact:true}).click();
      }
      const operation = schemas[service].paths[prefix+route][method.toLowerCase()];
      const op = page.locator(`[id="operations-${operation.tags[0]}-${operation.operationId}"]`);
      await op.locator('.opblock-summary').click();
      await op.getByRole('button',{name:'Try it out',exact:true}).click();
      for (const [name,value] of Object.entries(params)) {
        await op.locator(`input[placeholder="${name}"]`).fill(String(value));
      }
      if (body !== null) await op.locator('textarea.body-param__text').fill(JSON.stringify(body,null,2));
      const responsePromise = page.waitForResponse(response => response.url().startsWith(bases[service]+prefix) && response.request().method()===method);
      await op.getByRole('button',{name:'Execute',exact:true}).click();
      const response = await responsePromise;
      if (response.status() !== expected) throw new Error(`${title}: expected ${expected}, got ${response.status()}`);
      const table = op.locator('.live-responses-table');
      await table.waitFor();
      await op.locator('.request-url').evaluate(el=>el.scrollIntoView({block:'start'}));
      const start = await op.locator('.request-url').boundingBox();
      const end = await table.boundingBox();
      const bodyBox = hideResponseBody ? await table.locator('.highlight-code').first().boundingBox() : null;
      const bottom=bodyBox ? bodyBox.y-4 : end.y+end.height;
      const file = String(captures.length+1).padStart(2,'0')+'-'+title.toLowerCase().replace(/[^a-z0-9]+/g,'-')+'.png';
      // Crop actual pixels from Request URL through Server response, excluding
      // Swagger's curl command above them (it may contain a bearer token).
      await page.screenshot({path:path.join(directory,file),clip:{x:Math.floor(Math.min(start.x,end.x)),y:Math.max(0,Math.floor(start.y-28)),width:Math.ceil(Math.max(start.width,end.width)),height:Math.ceil(bottom-Math.max(0,start.y-28)+8)},animations:'disabled'});
      captures.push({file,caption:'Joseph Ghanem — '+title,service,method,route:prefix+route,role:role||'public',status:response.status(),url:response.url(),captured_at:new Date().toISOString(),token_body_outside_crop:hideResponseBody});
      console.log(`${response.status()} ${title} -> ${file}`);
      return response.status()===204 ? null : response.json();
    }
    const suffix=Date.now().toString();
    const registration={full_name:'Screenshot Demo',username:'capture_'+suffix,email:'capture_'+suffix+'@example.com',password:'Synthetic-Example123!',department:'Demo'};
    const user=await capture('Register employee','users','POST','/users/register',201,{body:registration});
    await capture('Successful employee login','users','POST','/users/login',200,{body:{identifier:user.username,password:registration.password},hideResponseBody:true});
    await capture('List users first page','users','GET','/users',200,{role:'auditor',params:{limit:2}});
    await capture('User not found','users','GET','/users/{username}',404,{role:'admin',params:{username:'missing_'+suffix}});
    await capture('Reject duplicate username','users','POST','/users/register',409,{body:registration});
    await capture('Reject incorrect login','users','POST','/users/login',401,{body:{identifier:credentials.employee.username,password:'incorrect'}});
    await capture('Retrieve user profile','users','GET','/users/{username}',200,{role:'admin',params:{username:user.username}});
    await capture('Update user profile','users','PUT','/users/{user_id}',200,{role:'admin',params:{user_id:user.id},body:{department:'Engineering'}});
    await capture('Reject unauthorized user deletion','users','DELETE','/users/{user_id}',403,{role:'employee',params:{user_id:user.id}});
    await capture('Delete unreferenced user','users','DELETE','/users/{user_id}',204,{role:'admin',params:{user_id:user.id}});
    const assetBody={name:'Screenshot server '+suffix,asset_type:'Server',ip_address:'192.0.2.30',department:'Demo',owner_id:credentials.employee.id,criticality:'High',status:'Active'};
    await capture('Reject invalid asset IP','assets','POST','/assets',422,{role:'admin',body:{...assetBody,ip_address:'999.1.1.1'}});
    const asset=await capture('Create asset','assets','POST','/assets',201,{role:'admin',body:assetBody});
    await capture('List assets first page','assets','GET','/assets',200,{role:'auditor',params:{limit:2}});
    await capture('Retrieve specific asset','assets','GET','/assets/{asset_id}',200,{role:'admin',params:{asset_id:asset.id}});
    const removable=await capture('Create removable asset','assets','POST','/assets',201,{role:'admin',body:{...assetBody,name:'Removable screenshot asset '+suffix}});
    await capture('Delete unreferenced asset','assets','DELETE','/assets/{asset_id}',204,{role:'admin',params:{asset_id:removable.id}});
    await capture('Update asset status','assets','PUT','/assets/{asset_id}',200,{role:'admin',params:{asset_id:asset.id},body:{status:'Under Maintenance'}});
    await capture('Search assets by IP','assets','GET','/assets/search',200,{role:'auditor',params:{ip_address:'192.0.2.30'}});
    await capture('Reject employee asset access','assets','GET','/assets',403,{role:'employee'});
    await capture('Asset not found','assets','GET','/assets/{asset_id}',404,{role:'admin',params:{asset_id:2147483647}});
    const incident=await capture('Report incident','incidents','POST','/incidents',201,{role:'employee',body:{title:'Screenshot incident '+suffix,description:'Synthetic local verification',category:'Unauthorized access',severity:'High',reporter_id:credentials.employee.id,asset_id:asset.id}});
    await capture('List incidents first page','incidents','GET','/incidents',200,{role:'auditor',params:{limit:2}});
    await capture('Incident not found','incidents','GET','/incidents/{incident_id}',404,{role:'admin',params:{incident_id:2147483647}});
    await capture('Reject unauthorized incident assignment','incidents','PUT','/incidents/{incident_id}/assign',403,{role:'employee',params:{incident_id:incident.id},body:{analyst_id:credentials.analyst.id}});
    await capture('Assign incident to analyst','incidents','PUT','/incidents/{incident_id}/assign',200,{role:'admin',params:{incident_id:incident.id},body:{analyst_id:credentials.analyst.id}});
    await capture('Reject skipped lifecycle step','incidents','PUT','/incidents/{incident_id}/status',409,{role:'analyst',params:{incident_id:incident.id},body:{status:'Closed'}});
    await capture('Add investigation note','incidents','POST','/incidents/{incident_id}/notes',201,{role:'analyst',params:{incident_id:incident.id},body:{content:'Reviewed synthetic local evidence.'}});
    for (const state of ['Under Investigation','Mitigated','Resolved','Closed']) {
      await capture('Advance incident to '+state,'incidents','PUT','/incidents/{incident_id}/status',200,{role:'analyst',params:{incident_id:incident.id},body:{status:state}});
    }
    await capture('Retrieve incident and notes','incidents','GET','/incidents/{incident_id}',200,{role:'employee',params:{incident_id:incident.id}});
    await capture('Reject deletion of referenced asset','assets','DELETE','/assets/{asset_id}',409,{role:'admin',params:{asset_id:asset.id}});
    const currentFiles=new Set(captures.map(item=>item.file));
    for (const old of previousCaptures) if (!currentFiles.has(old.file) && path.basename(old.file)===old.file && fs.existsSync(path.join(directory,old.file))) fs.unlinkSync(path.join(directory,old.file));
    fs.writeFileSync(path.join(directory,'manifest.json'),JSON.stringify({source:'Unmodified pixel crops of real Swagger UI executions in isolated Chrome',screenshots:captures},null,2)+'\n');
    const gallery=['# Live application screenshots (Joseph Ghanem)','', 'Captured from the running FastAPI Swagger UI using a separate temporary Chrome profile. These are real application responses, not Postman desktop screenshots. Each image crops the Request URL and Server response area; the curl section containing authorization tokens is outside the crop. The successful-login capture also ends before the token response body. No response text or image pixels were fabricated or edited. The JSON manifest records routes, roles, status codes, and capture times.','',...captures.flatMap(item=>['## '+item.caption,'',`${item.method} \`${item.route}\` — role: ${item.role}; HTTP ${item.status}.`,'',`![${item.caption}](${item.file})`,''])];
    fs.writeFileSync(path.join(directory,'README.md'),gallery.join('\n').trimEnd()+'\n');
    console.log(`Captured ${captures.length} genuine application screenshots.`);
  } finally {
    await browser.close();
  }
}
main().catch(error=>{console.error(error.message);process.exitCode=1;});
