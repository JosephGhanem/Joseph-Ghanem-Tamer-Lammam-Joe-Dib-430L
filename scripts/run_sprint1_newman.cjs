// Genuine local execution evidence; generated credentials stay in ignored _local.
const path=require('path');process.chdir(path.resolve(__dirname,'..'));
const fs=require('fs');const newman=require('../_local/evidence-tools/node_modules/newman');const crypto=require('crypto');
const session=JSON.parse(fs.readFileSync('_local/sprint1-session.json'));
const values=Object.fromEntries(Object.entries(session.urls).map(([k,v])=>[k+'_url',v]));for(const[r,a]of Object.entries(session.accounts))for(const[k,v]of Object.entries(a))values[r+'_'+k]=String(v);
values.service_key=session.env.SERVICE_SECRET;
(async()=>{const results=[];for(const owner of ['Joseph-Ghanem','Tamer-Lammam','Joe-Dib']){
 const environment={name:'Private disposable evidence session',values:Object.entries({...values,run_id:Date.now().toString()+'-'+crypto.randomBytes(3).toString('hex')}).map(([key,value])=>({key,value,enabled:true}))};
 const summary=await new Promise((resolve,reject)=>newman.run({collection:JSON.parse(fs.readFileSync('postman/'+owner+'.postman_collection.json')),environment,reporters:[],timeoutRequest:10000},(e,s)=>e?reject(e):resolve(s)));
 const safe={owner,requests:summary.run.stats.requests.total,assertions:summary.run.stats.assertions.total,failures:summary.run.failures.map(f=>({name:f.source.name,error:f.error.message}))};results.push(safe);console.log(JSON.stringify(safe));if(safe.failures.length)throw Error('Newman failures for '+owner);
 }fs.writeFileSync('docs/evidence/sprint1/newman-summary.json',JSON.stringify({source:'Actual Newman execution against the same disposable nine-service evidence environment; all credentials excluded.',executed_at:new Date().toISOString(),collections:results},null,2)+'\n')})().catch(e=>{console.error(e.message);process.exitCode=1});
