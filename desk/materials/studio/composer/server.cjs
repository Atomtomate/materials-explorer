// Deliberately loopback-only. The browser, CLI and MCP share the same operation handlers.
'use strict';
const http=require('node:http');
const fs=require('node:fs');
const path=require('node:path');
const {isStudyViewer}=require('./public-assets.cjs');
const C=require('./design.js');
const setup=require('./setup.cjs').manager();
const {release,sha}=require('./store.cjs');
const instance=sha(release?.id||__dirname);
const {artifact,root}=require('./store.cjs');
const project=fs.realpathSync.native(path.resolve(root,'../../..'));
const entrance='/desk/materials/studio/index.html';
const editors={cabinet:entrance};
if(fs.existsSync(path.join(root,'library/index.html')))editors.instrument='/desk/materials/studio/library/index.html';
const types={
  csv:'text/csv; charset=utf-8',
  hdr:'application/octet-stream',html:'text/html; charset=utf-8',js:'text/javascript; charset=utf-8',css:'text/css; charset=utf-8',
  json:'application/json; charset=utf-8',md:'text/plain; charset=utf-8',txt:'text/plain; charset=utf-8',
  py:'text/plain; charset=utf-8',svg:'image/svg+xml',ico:'image/x-icon',woff2:'font/woff2',
  webp:'image/webp',png:'image/png',jpg:'image/jpeg',jpeg:'image/jpeg',gif:'image/gif',avif:'image/avif'
};
function publicFile(url){
  if(!/^\/(?:desk\/|assets\/fonts\/|examples\/constellate\/|output\/nocturne\/(?:scene-trial|bench-study)\/|docs\/|(?:index\.html|home\.css)$)/.test(url)||/[\\:\u0000-\u001f]/.test(url))return null;
  if(url.endsWith('/'))url+='index.html';
  const parts=url.slice(1).split('/');
  if(parts.some(s=>!s||/^(?:\.|node_modules$)|[. ]$/i.test(s)))return null;
  if(parts.some(s=>/^qa$/i.test(s))&&!isStudyViewer(url.slice(1)))return null;
  // The original catalog has six public recipe links. Keep general Node sources private.
  const recipe=/^\/desk\/materials\/studio\/(?:handled|blend|inlay|brass|veneer|stock)\.cjs$/.test(url);
  const type=recipe?types.txt:types[path.extname(url).slice(1).toLowerCase()];
  if(typeof type!=='string')return null;
  if(type===types.csv&&!/^\/desk\/materials\/studio\/scenes\/inventory\/(?:(?:(?:staged|observatory)\/)?(?:objects|parts)|revised-parts)\.csv$/.test(url))return null;
  const file=path.resolve(project,'.'+url);
  if(!file.startsWith(project+path.sep))return null;
  try{
    // The native realpath expands 8.3 short names and restores each name's case, so only the true spelling passes.
    if(fs.realpathSync.native(file)!==file||!fs.statSync(file).isFile())return null;
    return {file,type};
  }catch{return null}
}
function json(res,code,body){
  res.writeHead(code,{'Content-Type':types.json});
  res.end(JSON.stringify(body));
}
function error(res,status,code,message){json(res,status,{error:{code,path:'',message}})}
async function handle(req,res){
  res.setHeader('X-Content-Type-Options','nosniff');
  res.setHeader('Cache-Control','no-store');
  res.setHeader('Cross-Origin-Resource-Policy','same-origin');
  res.setHeader('Referrer-Policy','no-referrer');
  const {host,origin}=req.headers,port=req.socket.localPort;
  // Links from disk or another site may open a top-level document.
  const navigate=req.method==='GET'&&req.headers['sec-fetch-mode']==='navigate'&&req.headers['sec-fetch-dest']==='document';
  if(!['127.0.0.1:'+port,'localhost:'+port].includes(host)||(!navigate&&(
    (origin&&origin!=='http://'+host)||['cross-site','same-site'].includes(req.headers['sec-fetch-site'])))){
    return error(res,403,'ORIGIN','Open Studio on its own loopback address.');
  }
  let url;
  try{url=decodeURIComponent(req.url.split('?')[0])}
  catch{return error(res,400,'PATH','Invalid URL.')}
  if(url==='/api/studio/renderer'||url==='/api/studio/quit'){
    if(req.method!=='POST'||origin!=='http://'+host||req.headers['content-type']!=='application/json')
      return error(res,403,'ORIGIN','Open Materials Explorer on this computer.');
    let body='';
    for await(const chunk of req){
      body+=chunk;
      if(body.length>80)return error(res,413,'SIZE','Unexpected setup request.');
    }
    try{
      if(url==='/api/studio/quit'){
        if(!release||body!=='{}')return error(res,403,'SETUP','Use the desktop app.');
        const server=req.socket.server;
        setup.stop();require('./operations.cjs').shutdown();
        res.on('finish',()=>server.close());
        return json(res,200,{closed:true});
      }
      const data=JSON.parse(body);
      if(!data||Object.keys(data).length!==1||typeof data.action!=='string')throw Error('Expected one action.');
      return json(res,202,setup.start(data.action));
    }catch(e){return error(res,400,'SETUP',e.message)}
  }
  if(url==='/api/studio'){
    if(req.method!=='POST'||!/^application\/json(?:\s*;|$)/i.test(req.headers['content-type']||'')){
      return error(res,415,'JSON','Use POST and application/json.');
    }
    const chunks=[];
    let size=0;
    for await(const part of req){
      size+=part.length;
      if(size>96*1024)return error(res,413,'SIZE','Send up to 96 KiB.');
      chunks.push(part);
    }
    const {execute,issue}=require('./operations.cjs');
    try{
      const data=C.parse(Buffer.concat(chunks));
      if(typeof data?.method!=='string'||Object.keys(data).some(k=>!['method','params'].includes(k)))
        return error(res,400,'REQUEST','Expected a method and optional params.');
      const result=await execute(data.method,data.params);
      json(res,200,{result});
    }catch(e){json(res,400,{error:issue(e)})}
    return;
  }
  if(!['GET','HEAD'].includes(req.method))return error(res,405,'METHOD','Use GET or HEAD.');
  if(url==='/'){res.writeHead(302,{Location:entrance});return res.end()}
  if(url==='/api/studio/health')return json(res,200,{model:C.catalog.model,entrance,editors,instance,renderer:setup.status()});
  if(url==='/favicon.ico'){res.writeHead(204);return res.end()}
  if(url.startsWith('/artifact/')){
    const name=url.slice(10),data=artifact(name);
    if(data){
      const zip=name.endsWith('.zip');
      if(zip)res.setHeader('Content-Disposition','attachment; filename="nocturne-'+name.slice(0,12)+'.zip"');
      res.writeHead(200,{'Content-Type':zip?'application/zip':types.webp,'Content-Length':data.length});
      return res.end(data);
    }
  }else{
    const hit=publicFile(url);
    if(hit){
      // Isolate editor windows from an opener on a different origin.
      if(hit.type===types.html)res.setHeader('Cross-Origin-Opener-Policy','same-origin');
      if(hit.type===types.csv)res.setHeader('Content-Disposition','attachment');
      res.writeHead(200,{'Content-Type':hit.type,'Content-Length':fs.statSync(hit.file).size});
      if(req.method==='HEAD')return res.end();
      const stream=fs.createReadStream(hit.file);
      res.on('close',()=>stream.destroy());
      return stream.on('error',()=>res.destroy()).pipe(res);
    }
  }
  error(res,404,'NOT_FOUND','No Studio file at this address.');
}
function listen({port=47321}={}){
  return new Promise((resolve,reject)=>{
    const server=http.createServer((req,res)=>handle(req,res).catch(e=>{
      if(res.headersSent)res.destroy();
      else error(res,500,'SERVICE','Studio could not process this request.');
      console.error(e.message);
    }));
    server.requestTimeout=30000;
    server.on('error',reject);
    server.listen(port,'127.0.0.1',()=>resolve(server));
  });
}
module.exports={listen,entrance,editors,instance,setup};
