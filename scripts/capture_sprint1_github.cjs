// Genuine local execution evidence; generated credentials stay in ignored _local.
const path=require('path');process.chdir(path.resolve(__dirname,'..'));
const {chromium}=require('../_local/evidence-tools/node_modules/playwright');
const {execFileSync}=require('child_process');const fs=require('fs');
const gh=process.env.GH_PATH || 'gh';
(async()=>{
 const token=execFileSync(gh,['auth','token'],{encoding:'utf8'}).trim();
 const browser=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true});
 try{
  const context=await browser.newContext({viewport:{width:1450,height:1000},extraHTTPHeaders:{Authorization:'Bearer '+token,Accept:'application/vnd.github+json'}});
  const directory='docs/evidence/sprint1/github';fs.mkdirSync(directory,{recursive:true});const records=[];
  for(const [owner,login,sha]of [['Joseph Ghanem','JosephGhanem','47781bb'],['Tamer Lammam','Tamlam10','e3f109c'],['Joe Dib','Djoe2490','53e5e68']]){
   const endpoint='https://api.github.com/repos/JosephGhanem/Joseph-Ghanem-Tamer-Lammam-Joe-Dib-430L/commits/'+sha;
   const page=await context.newPage();const response=await page.goto(endpoint);if(response.status()!==200)throw Error('GitHub evidence response '+response.status());
   const data=[await response.json()];if(!data.length)throw Error('No actual commits found for '+login);
   const pretty=page.locator('input[type=checkbox]');if(await pretty.count())await pretty.check();
   await page.screenshot({path:directory+'/'+login+'.png',fullPage:false});
   for(const commit of data)for(const file of commit.files || [])delete file.patch;
   records.push({caption:owner+' — actual GitHub commits API response',endpoint,captured_at:new Date().toISOString(),commits:data});await page.close();
  }
  fs.writeFileSync(directory+'/history.json',JSON.stringify({source:'Actual authenticated GitHub API pages in Chrome; no credentials included. Captured before final integration merges. Commit metadata retained; raw file patches excluded.',records},null,2)+'\n');
  console.log('Captured three genuine GitHub API response screenshots and actual commit records.');
 }finally{await browser.close();}
})().catch(e=>{console.error(e.message);process.exitCode=1});
