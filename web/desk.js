'use strict';
const $ = id => document.getElementById(id);
const mic=$('mic'),bill=$('bill'),state=$('state'),hint=$('hint'),vu=$('vu');
const lamps=$('lamps'),note=$('notes'),resume=$('resume'),notice=$('notice');
const model=$('model'),question=$('question'),reply=$('reply'),send=$('send');
for(const el of [vu,lamps]) for(let n=0;n<8;n++) el.append(document.createElement('i'));
let drawing='';
function paint({actual=0,display=0,held=false}={}) {
  const key=[actual,display,held].join('.');
  if(key===drawing)return;
  drawing=key;
  vu.setAttribute('aria-valuenow',actual);
  for(const el of [vu,lamps]) Array.from(el.children).forEach((light,i)=>{
    light.className = i>=display ? '' : held ? 'held' : 'lit';
  });
}
const resting=hint.textContent;
let session=null;
function stop(message=resting) {
  const s=session;
  session=null;
  if(s){
    cancelAnimationFrame(s.frame);
    s.stream?.getTracks().forEach(t=>t.stop());
    s.source?.disconnect();
    s.ctx?.close().catch(()=>{});
  }
  for(const el of [mic,bill]) el.setAttribute('aria-pressed','false');
  mic.textContent='Start mic';
  state.textContent='Mic off';
  hint.textContent=message;
  paint();
}
async function toggle() {
  if(session){stop(); return;}
  if(!navigator.mediaDevices?.getUserMedia || !window.AudioContext) {
    stop('Mic unavailable here. Use localhost or HTTPS, or just type.'); return;
  }
  const s=session={};
  state.textContent='Waiting';
  mic.textContent='Cancel';
  hint.textContent='Allow the mic in your browser, or keep using the notebook.';
  try {
    const ctx=s.ctx=new AudioContext();
    await ctx.resume();
    if(session!==s)return;
    const stream=await navigator.mediaDevices.getUserMedia({audio:{noiseSuppression:false,autoGainControl:false},video:false});
    if(session!==s){stream.getTracks().forEach(t=>t.stop());return;}
    s.stream=stream;
    const track=stream.getAudioTracks()[0];
    track.onended=()=>{if(session===s)stop('Mic disconnected. Notes are still here.');};
    const analyser=ctx.createAnalyser();
    analyser.fftSize=2048;
    s.source=ctx.createMediaStreamSource(stream);
    s.source.connect(analyser); // no output connection, no mic feedback
    const samples=new Float32Array(analyser.fftSize);
    const meter=new DuckMeter();
    const tick=now=>{
      if(session!==s)return;
      analyser.getFloatTimeDomainData(samples);
      paint(meter.update(samples,now));
      s.frame=requestAnimationFrame(tick);
    };
    for(const el of [mic,bill]) el.setAttribute('aria-pressed','true');
    mic.textContent='Stop mic';
    state.textContent='Mic live';
    hint.textContent='Levels only. A dim light holds your place. Tap it to leave a note.';
    tick(performance.now());
  } catch(e) {
    if(session===s)stop(e.name==='NotAllowedError'?'Mic permission declined. You can still type.':'Mic unavailable. Check the input, or type instead.');
  }
}
mic.onclick=bill.onclick=toggle;
window.addEventListener('pagehide',()=>stop());
document.addEventListener('visibilitychange',()=>{if(document.hidden&&session)stop('Mic stopped while away. Tap to restart.');});
const prompts=['What did you expect to happen?','What actually happened?','What’s the smallest safe check?'];
let current=0;
const entries=['','',''];
const steps=Array.from(document.querySelectorAll('[data-step]'));
function select(i) {
  entries[current]=note.value;
  current=i;
  steps.forEach((el,j)=>el.setAttribute('aria-pressed',j===i));
  $('prompt').textContent=prompts[i];
  note.value=entries[i];
  $('next').textContent=i===2?'Back to start ↺':'Next prompt →';
}
steps.forEach((el,i)=>el.onclick=()=>select(i));
$('next').onclick=()=>{select((current+1)%3);note.focus();};
select(0);
const storageKey='deckwave-duck.resume.v1';
const noSave='Storage unavailable. Copy your bookmark before closing.';
try {resume.value=localStorage.getItem(storageKey)||'';} catch {$('saved').textContent=noSave;}
resume.oninput=()=>{
  try {
    if(resume.value)localStorage.setItem(storageKey,resume.value);
    else localStorage.removeItem(storageKey);
    $('saved').textContent=resume.value?'Bookmark saved in this browser.':'Bookmark cleared.';
  }catch{$('saved').textContent=noSave;}
};
lamps.onclick=vu.onclick=()=>resume.focus();
$('copy').onclick=async()=>{
  entries[current]=note.value;
  const text=[...entries,resume.value].map((t,i)=>t.trim()&&[prompts[i]||'I was about to…',t.trim()].join('\n')).filter(Boolean).join('\n\n');
  if(!text){notice.textContent='Add a note first.';return;}
  try{await navigator.clipboard.writeText(text);notice.textContent='Notes copied.';}
  catch{notice.textContent='Clipboard unavailable. Select your notes to copy.';}
};
let active;
const companion=location.protocol==='http:' && location.hostname==='127.0.0.1';
if(!companion)$('modelHint').textContent='For an optional reply, start the local companion with node server.mjs --ollama and open its printed address. You can also copy notes into a chat yourself.';
$('answer').ontoggle=async()=>{
  if(!$('answer').open||!companion||model.children.length)return;
  try{
    const res=await fetch('/models',{cache:'no-store'});
    if(!res.ok)throw Error();
    const data=await res.json();
    if(!data.enabled){$('modelHint').textContent='Model access is off. Start the app with node server.mjs --ollama to enable it.';return;}
    if(!data.names.length)throw Error();
    for(const name of data.names)model.add(new Option(name,name));
    $('modelHint').textContent='Ollama · 127.0.0.1:11434. Check your model’s privacy settings. Notes, bookmark and microphone stay out of the request.';
    $('tools').hidden=false;
  }catch{$('modelHint').textContent='No local models available. Check Ollama, then close and reopen this panel.';}
};
question.oninput=()=>{send.disabled=!question.value.trim()||!!active;};
send.onclick=async()=>{
  if(active||!question.value.trim())return;
  const request={model:model.value,question:question.value};
  const controller=active=new AbortController();
  const timer=setTimeout(()=>controller.abort(),120000);
  question.disabled=model.disabled=send.disabled=true;
  reply.textContent='Waiting for '+request.model+'…';
  try{
    const res=await fetch('/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(request),signal:controller.signal});
    if(!res.ok)throw Error();
    const data=await res.json();
    if(active===controller)reply.textContent=request.model+'\n'+data.reply;
  }catch{if(active===controller)reply.textContent='Couldn’t reach that model. Your question is still here.';}
  finally{
    clearTimeout(timer);
    if(active===controller){
      active=null;
      question.disabled=model.disabled=false;
      question.oninput();
    }
  }
};
$('clear').onclick=()=>{
  if((entries.some(Boolean)||note.value||resume.value||question.value||reply.textContent)&&!confirm('Clear the notes, bookmark, and question on this desk?'))return;
  stop();
  active?.abort();active=null;
  question.disabled=model.disabled=false;
  question.value=reply.textContent=notice.textContent=note.value=resume.value='';
  entries.fill('');resume.oninput();select(0);question.oninput();
  $('answer').open=false;
};
