// Genuine local execution evidence; generated credentials stay in ignored _local.
const path=require('path');process.chdir(path.resolve(__dirname,'..'));
const fs=require('fs');const {chromium}=require('../_local/evidence-tools/node_modules/playwright');
const source=JSON.parse(fs.readFileSync('docs/evidence/sprint1/database-snapshots.json'));
const final=source.snapshots.findLast(s=>s.label==='schema-and-final-records');const captures=JSON.parse(fs.readFileSync('docs/evidence/sprint1/postman/manifest.json')).captures;
const escape=v=>String(v??'NULL').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const dir='docs/evidence/sprint1/database';fs.mkdirSync(dir,{recursive:true});
const style='<!doctype html><meta charset="utf-8"><style>body{font:20px Arial;color:#193b56;margin:30px;background:#f6f8fb}h1{font-size:30px;margin-bottom:10px}p{font-size:18px;line-height:1.4}pre{white-space:pre-wrap;font:16px monospace;background:#e8eef5;padding:18px;overflow-wrap:anywhere}table{width:100%;border-collapse:collapse;table-layout:fixed;background:white;font-size:18px}th,td{border:1px solid #b9c8d6;text-align:left;vertical-align:top;padding:10px;overflow-wrap:anywhere}th{background:#e8eef5}td:first-child,th:first-child{width:24%}</style>';
(async()=>{const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true});try{const p=await b.newPage({viewport:{width:1550,height:1100},deviceScaleFactor:1});
 async function render(label,title,description,query,html){const file=dir+'/'+label+'.html';fs.writeFileSync(file,style+'<h1>'+escape(title)+'</h1><p>'+escape(description)+'</p><pre>'+escape(query)+'</pre>'+html);await p.goto('file://'+process.cwd()+'/'+file);await p.locator('body').screenshot({path:dir+'/'+label+'.png'});}
 for(const [table,result]of Object.entries(final.queries)){
  const rows=result.rows.slice(0,['schema','keys','delivery'].includes(table)?16:2);let html='';
  if(['schema','keys','delivery'].includes(table)){
   const fields=Object.keys(rows[0]||{});html='<table><tr>'+fields.map(f=>'<th>'+escape(f)+'</th>').join('')+'</tr>'+rows.map(r=>'<tr>'+fields.map(f=>'<td>'+escape(r[f])+'</td>').join('')+'</tr>').join('')+'</table>';
  }else{
   html='<table><tr><th>Column</th>'+rows.map((_,i)=>'<th>Actual record '+(i+1)+'</th>').join('')+'</tr>'+Object.keys(rows[0]||{}).map(k=>'<tr><td>'+escape(k)+'</td>'+rows.map(r=>'<td>'+escape(typeof r[k]==='object'&&r[k]!==null?JSON.stringify(r[k]):r[k])+'</td>').join('')+'</tr>').join('')+'</table>';
  }
  await render(table,'PostgreSQL — '+table,'Joseph Ghanem; Tamer Lammam; Joe Dib — actual SQL export, captured '+final.captured_at+'. Showing '+rows.length+' of '+result.rows.length+' returned rows. Labeled query viewer; not pgAdmin or Postman.',result.sql,html);
 }
 const choices=[['profile','Update own profile'],['asset','Update asset status'],['incident','Advance to Under Investigation'],['threat','Update threat'],['notification','Mark notification read'],['action','Step 1 Completed']];
 for(const[label,fragment]of choices){const c=captures.find(c=>c.title.toLowerCase().includes(fragment.toLowerCase())&&c.database_snapshots.length);if(!c)throw Error('Missing before/after '+fragment);const [before,after]=c.database_snapshots.map(s=>source.snapshots.find(x=>x.label===s));const table=Object.keys(before.queries)[0];const old=before.queries[table].rows;const next=after.queries[table].rows;
  const changes=next.filter(r=>JSON.stringify(r)!==JSON.stringify(old.find(x=>x.id===r.id)));const rec=changes[0];if(!rec)throw Error('No changed row for '+fragment);const prev=old.find(r=>r.id===rec.id)||{};
  const html='<table><tr><th>Column</th><th>Before</th><th>After</th></tr>'+Object.keys(rec).map(k=>'<tr><td>'+escape(k)+'</td><td>'+escape(typeof prev[k]==='object'&&prev[k]!==null?JSON.stringify(prev[k]):prev[k])+'</td><td>'+escape(typeof rec[k]==='object'&&rec[k]!==null?JSON.stringify(rec[k]):rec[k])+'</td></tr>').join('')+'</table>';
  await render('before-after-'+label,c.owner+' — '+c.title,'Real persisted record '+rec.id+' in '+table+'. Before '+before.captured_at+'; after '+after.captured_at+'. Values are taken directly from the actual paired SELECT snapshots.',before.queries[table].sql,html);
 }
 console.log('Captured actual table, key, schema and six before/after SQL-result viewers.');
}finally{await b.close()}})().catch(e=>{console.error(e.message);process.exitCode=1});
