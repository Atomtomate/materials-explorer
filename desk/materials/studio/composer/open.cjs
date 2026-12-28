// Desktop launcher. CLI, MCP and tests never open a browser.
'use strict';
const {spawn}=require('node:child_process');
const {listen,entrance,editors,instance,setup}=require('./server.cjs');
const {work,json,write}=require('./store.cjs');
const path=require('node:path');
const portFile=path.join(work,'service.json');
const pages={...editors,home:'/index.html'};
const C=require('./design.js');
async function openStudio({port=47321,launch=true,editor='cabinet'}={}){
  if(!Object.hasOwn(pages,editor))throw Error('Missing Studio editor. Check that the library folder is present.');
  for(const name of ['sharp','jszip','fontkit']){
    try{require.resolve(name)}catch{
      throw Error('Run pnpm run setup from the project root first.');
    }
  }
  let server;
  const preferred=port;
  try{
    server=await listen({port});
    port=server.address().port;
  }catch(e){
    if(e.code!=='EADDRINUSE')throw e;
    const saved=json(portFile)?.port;
    let found=false;
    for(const candidate of new Set([port,saved])){
      if(!Number.isInteger(candidate)||candidate<1||candidate>65535)continue;
      try{
        const response=await fetch('http://127.0.0.1:'+candidate+'/api/studio/health',
          {redirect:'error',signal:AbortSignal.timeout(1500)});
        const service=await response.json();
        if(service.instance===instance&&service.model===C.catalog.model&&service.entrance===entrance){
          port=candidate;found=true;break;
        }
      }catch{}
    }
    if(!found){server=await listen({port:0});port=server.address().port}
  }
  if(server&&preferred===47321)write(portFile,JSON.stringify({port}));
  const url='http://127.0.0.1:'+port+pages[editor];
  if(launch){
    console.log('\n  Materials Explorer\n  '+url+'\n');
    if(server){
      console.log('  Keep this window open while rendering. Press Ctrl+C to stop.\n');
      const stop=()=>{setup.stop();require('./operations.cjs').shutdown();server.close()};
      process.once('SIGINT',stop);
      process.once('SIGTERM',stop);
    }
    const [command,...args]=process.platform==='win32'?['rundll32.exe','url.dll,FileProtocolHandler',url]:
      [process.platform==='darwin'?'open':'xdg-open',url];
    const browser=spawn(command,args,
      {windowsHide:true,stdio:'ignore',detached:true});
    browser.on('error',()=>console.error('Open the address above in your browser.'));
    browser.unref();
  }
  return {server,url};
}
function checkPreviews(){
  const {sha,root}=require('./store.cjs');
  const fs=require('node:fs');
  function checkPlates(name,pack,base){
    // The dial indexes plates by design ID. The other editors use arrays.
    const plates=Object.values(pack.plates);
    for(const entry of plates){
      const file=path.join(root,base,entry.file);
      if(sha(fs.readFileSync(file))!==entry.sha256)throw Error('Damaged preview '+entry.file);
    }
    console.log('Verified '+plates.length+' '+name+' previews.');
  }
  const cabinet=require('./previews.js'),studio=require('./runtime.js');
  for(const entry of cabinet.plates){
    if(studio.bundled(C.create(entry.changes))!==entry)
      throw Error('Cabinet preview no longer matches its design. Check the batch defaults for '+entry.file);
  }
  checkPlates('cabinet',cabinet,'');
  checkPlates('dial',require('../patterns/manifest.json'),'patterns');
  if(editors.instrument){
    checkPlates('instrument',require('../library/previews.js'),'library');
    if(fs.existsSync(path.join(root,'library/station/previews.js')))
      checkPlates('station',require('../library/station/previews.js'),'library');
  }
}
async function checkStudio(){
  const {server,url}=await openStudio({port:0,launch:false});
  try{
    const response=await fetch(url,{signal:AbortSignal.timeout(5000)});
    if(!response.ok||!(await response.text()).includes('composer/app.js'))throw Error('Studio could not serve the cabinet page.');
    if(editors.instrument){
      const instrument=await openStudio({port:server.address().port,launch:false,editor:'instrument'});
      const page=await fetch(instrument.url,{signal:AbortSignal.timeout(5000)});
      if(!page.ok||!(await page.text()).includes('scenes/engine.js'))throw Error('Could not serve the instrument editor.');
    }
    checkPreviews();
  }finally{server.close()}
}
if(require.main===module){
  const run=process.argv.includes('--check')?checkStudio:process.argv.includes('--check-renderer')?
    ()=>require('./setup.cjs').probe(require('./store.cjs').runtime(),new AbortController().signal,true).then(()=>console.log('Verified a new local render.')):
    ()=>openStudio({editor:process.argv.includes('--instrument')?'instrument':process.argv.includes('--home')?'home':'cabinet'});
  run().catch(e=>{console.error(e.message);process.exitCode=1});
}
module.exports={openStudio,checkPreviews};
