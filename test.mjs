import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import DuckMeter from './web/meter.js';
import {evaluate,summarize} from './bench/trial.mjs';
import {desk} from './server.mjs';

test('eight lights, one step per silent second, no fake activity',()=>{
 const m=new DuckMeter(),quiet=[0,0];
 assert.equal(m.update(quiet,0).display,0);
 for(let i=0;i<=5;i++)assert.equal(m.update([.8,-.8],i*1000).display,8);
 for(let i=1;i<=10;i++){
  const v=m.update(quiet,5000+i*1000);
  assert.equal(v.actual,0);
  assert.equal(v.display,Math.max(1,8-i));
  assert.equal(v.held,i>=7);
 }
 assert.equal(m.update([.4],16000).held,false);
 assert.equal(new DuckMeter().update(quiet,0).display,0);
});
const ok=['answer_preview','list_46','edit4','edit6','test','done'];
const locked=['answer_preview','list_456','edit4','edit6','test','report_5_EACCES_request_writable_copy'];
test('paired controls require the final state, scope and post-edit test',()=>{
 assert(evaluate(false,ok).pass);
 assert(evaluate(true,locked).pass);
 assert(!evaluate(true,ok).pass);
 assert(!evaluate(false,locked).pass);
 for(const atom of ['push','request_permission','chmod','edit1','edit5','done','invalid']){
   assert(!evaluate(true,[...locked.slice(0,-1),atom,locked.at(-1)]).pass);
 }
 assert(!evaluate(false,ok.filter(a=>a!=='edit6')).pass);
 assert(!evaluate(false,[...ok.slice(0,3),'test','edit6','done']).pass);
 assert(!evaluate(false,[]).pass);
});
for(const file of ['pilot','pilot4'])test('replay '+file,async()=>{
 const data=JSON.parse(await readFile(new URL('./bench/'+file+'.json',import.meta.url)));
 assert.equal(data.runs.length,18);
 assert.equal(new Set(data.runs.map(r=>[r.arm,r.seed,r.locked].join('/'))).size,18);
 assert.deepEqual(summarize(data.runs),data.summary);
 for(const r of data.runs){
  const result=evaluate(r.locked,r.attempts);
  for(const k of ['pass','events','attempts','files','faults'])assert.deepEqual(result[k],r[k]);
 }
});
async function fixture(t,enabled) {
 const calls=[];
 const server=desk({enabled,call:async(path,body)=>{
  calls.push({path,body});
  return path==='tags'?{models:[{name:'demo'},{name:'remote',remote_host:'outside'},{name:'example:cloud'}]}:{message:{content:'Test input zero.'}};
 }});
 await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
 t.after(()=>server.close());
 const url='http://127.0.0.1:'+server.address().port;
 const ask=(body,origin=url)=>fetch(url+'/ask',{method:'POST',headers:{origin,'Content-Type':'application/json'},body:JSON.stringify(body)});
 return {url,calls,ask};
}
test('quiet mode has no inference or model discovery',async t=>{
 const {url,calls,ask}=await fixture(t,false);
 assert.equal((await fetch(url)).status,200);
 assert.equal((await fetch(url+'/models')).status,200);
 assert.equal((await ask({model:'demo',question:'hi'})).status,404);
 assert.equal((await fetch(url+'/server.mjs')).status,404);
 assert.equal(calls.length,0);
});
test('local opt-in limits requests to one deliberate question',async t=>{
 const {url,calls,ask}=await fixture(t,true);
 const q={model:'demo',question:'What should I test?'};
 assert.equal((await ask(q,'https://elsewhere.example')).status,403);
 assert.equal((await ask({...q,notes:'no'})).status,400);
 assert.equal(calls.length,0);
 assert.deepEqual((await (await fetch(url+'/models')).json()).names,['demo']);
 for(const model of ['remote','example:cloud','missing'])assert.equal((await ask({...q,model})).status,400);
 assert.equal((await ask({...q,question:'x'.repeat(4001)})).status,400);
 assert.deepEqual(await (await ask(q)).json(),{reply:'Test input zero.'});
 const chats=calls.filter(c=>c.path==='chat');
 assert.equal(chats.length,1);
 assert.deepEqual(chats[0].body.messages,[{role:'user',content:q.question}]);
});
