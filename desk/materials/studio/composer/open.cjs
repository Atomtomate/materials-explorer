// Entry point for the Windows shortcut. CLI, MCP and tests never open a browser.
'use strict';
const {spawn}=require('node:child_process');
const {listen,entrance,editors}=require('./server.cjs');
const C=require('./design.js');
async function openStudio({port=47321,launch=true,editor='cabinet'}={}){
  if(!Object.hasOwn(editors,editor))throw Error('Missing Studio editor. Check that the library folder is present.');
  for(const name of ['sharp','jszip','fontkit']){
    try{require.resolve(name)}catch{
      throw Error('Run pnpm --dir composer install --frozen-lockfile from the studio directory first.');
    }
  }
  let server;
  try{
    server=await listen({port});
    port=server.address().port;
  }catch(e){
    if(e.code!=='EADDRINUSE')throw e;
    let service;
    try{
      const response=await fetch('http://127.0.0.1:'+port+'/api/studio/health',
        {redirect:'error',signal:AbortSignal.timeout(2000)});
      service=await response.json();
    }catch{}
    if(service?.model!==C.catalog.model||service.entrance!==entrance)
      throw Error('Port '+port+' is in use. Run node composer/cli.cjs serve --port 0 and open the printed URL.');
    if(editor!=='cabinet'&&service.editors?.[editor]!==editors[editor])
      throw Error('An older Studio is running. Stop it with Ctrl+C in its window and reopen the instrument.');
  }
  const url='http://127.0.0.1:'+port+editors[editor];
  if(launch){
    console.log('\n  Nocturne materials studio\n  '+url+'\n');
    if(server){
      console.log('  Keep this window open while rendering. Press Ctrl+C to stop.\n');
      const stop=()=>{require('./operations.cjs').shutdown();server.close()};
      process.once('SIGINT',stop);
      process.once('SIGTERM',stop);
    }
    const browser=spawn('rundll32.exe',['url.dll,FileProtocolHandler',url],
      {windowsHide:true,stdio:'ignore',detached:true});
    browser.on('error',()=>console.error('Open the address above in your browser.'));
    browser.unref();
  }
  return {server,url};
}
async function checkStudio(){
  const {server,url}=await openStudio({port:0,launch:false});
  try{
    const response=await fetch(url,{signal:AbortSignal.timeout(5000)});
    if(!response.ok||!(await response.text()).includes('composer/app.js'))throw Error('Studio could not serve the cabinet page.');
    const {sha,root}=require('./store.cjs');
    function checkPlates(name,pack,base){
      for(const entry of pack.plates){
        const file=require('node:path').join(root,base,entry.file);
        if(sha(require('node:fs').readFileSync(file))!==entry.sha256)throw Error('Damaged preview '+entry.file);
      }
      console.log('Verified '+pack.plates.length+' '+name+' previews.');
    }
    checkPlates('cabinet',require('./previews.js'),'');
    if(editors.instrument){
      const instrument=await openStudio({port:server.address().port,launch:false,editor:'instrument'});
      const page=await fetch(instrument.url,{signal:AbortSignal.timeout(5000)});
      if(!page.ok||!(await page.text()).includes('scenes/engine.js'))throw Error('Could not serve the instrument editor.');
      checkPlates('instrument',require('../library/previews.js'),'library');
      if(require('node:fs').existsSync(require('node:path').join(root,'library/station/previews.js')))
        checkPlates('station',require('../library/station/previews.js'),'library');
    }
  }finally{server.close()}
}
if(require.main===module){
  const run=process.argv.includes('--check')?checkStudio:
    ()=>openStudio({editor:process.argv.includes('--instrument')?'instrument':'cabinet'});
  run().catch(e=>{console.error(e.message);process.exitCode=1});
}
module.exports={openStudio};
