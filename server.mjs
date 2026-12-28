import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { pathToFileURL } from 'node:url';

const assets=new Map([['/','text/html'],['/desk.css','text/css'],['/meter.js','text/javascript'],['/desk.js','text/javascript'],['/duck.png','image/png']]);
const base='http://127.0.0.1:11434/api/';
async function ollama(path,body,signal) {
  const res=await fetch(base+path,{method:body?'POST':'GET',redirect:'error',
    signal,headers:{'Content-Type':'application/json'},body:body&&JSON.stringify(body)});
  if(!res.ok)throw Error('Ollama unavailable');
  return res.json();
}
export function desk({enabled=false,call=ollama}={}) {
  let busy=false;
  const names=async()=>{
    const data=await call('tags',undefined,AbortSignal.timeout(4000));
    return data.models.filter(m=>!m.remote_host&&!m.remote_model&&typeof m.name==='string'&&!/cloud/i.test(m.name)).map(m=>m.name);
  };
  return createServer(async(req,res)=>{
    const host='127.0.0.1:'+req.socket.localPort;
    const origin='http://'+host;
    res.setHeader('Cache-Control','no-store');
    res.setHeader('X-Content-Type-Options','nosniff');
    res.setHeader('Permissions-Policy','microphone=(self), camera=()');
    res.setHeader('Content-Security-Policy',"default-src 'self'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'; form-action 'none'");
    function json(code,data={}) {res.writeHead(code,{'Content-Type':'application/json'});res.end(JSON.stringify(data));}
    try{
      if(req.headers.host!==host || (req.headers.origin && req.headers.origin!==origin) ||
         ['cross-site','same-site'].includes(req.headers['sec-fetch-site']))return json(403);
      if(req.method==='GET'&&assets.has(req.url)) {
        const file=req.url==='/'?'index.html':req.url.slice(1);
        const content=await readFile(new URL('./web/'+file,import.meta.url));
        res.writeHead(200,{'Content-Type':assets.get(req.url)+'; charset=utf-8'});
        res.end(content);return;
      }
      if(req.method==='GET'&&req.url==='/models')return json(200,{enabled,names:enabled?await names():[]});
      if(!enabled||req.method!=='POST'||req.url!=='/ask')return json(404);
      if(req.headers.origin!==origin||req.headers['content-type']!=='application/json')return json(403);
      if(busy)return json(429);
      let raw='';
      req.setEncoding('utf8');
      for await(const chunk of req){raw+=chunk;if(raw.length>26000)return json(413);}
      let input;
      try{input=JSON.parse(raw);}catch{return json(400);}
      const {model,question}=input??{};
      if(typeof question!=='string'||!question.trim()||question.length>4000||
         typeof model!=='string'||Object.keys(input).length!==2)return json(400);
      if(busy)return json(429);
      busy=true;
      try{
        if(!(await names()).includes(model))return json(400);
        const controller=new AbortController();
        res.on('close',()=>controller.abort());
        const result=await call('chat',{model,stream:false,messages:[{role:'user',content:question}],
          options:{num_ctx:4096,num_predict:512,num_gpu:0,num_thread:4},keep_alive:'1m'},
          AbortSignal.any([controller.signal,AbortSignal.timeout(110000)]));
        if(!result.message?.content)throw Error('Empty reply');
        return json(200,{reply:result.message.content});
      }finally{busy=false;}
    }catch{if(!res.headersSent&&!res.destroyed)json(502);}
  });
}
if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href){
  const enabled=process.argv.includes('--ollama');
  const port=Number(process.env.DUCK_PORT||4309);
  const server=desk({enabled});
  server.listen(port,'127.0.0.1',()=>console.log('Deckwave Duck · http://127.0.0.1:'+server.address().port+'/ · model access '+(enabled?'on':'off')));
}
