'use strict';
const {test,after}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const work=path.resolve(__dirname,'../.work');
fs.mkdirSync(work,{recursive:true});
const cache=fs.mkdtempSync(path.join(work,'preview-cache-'));
process.env.NOCTURNE_CACHE=cache;
process.env.NOCTURNE_PYTHON=path.join(cache,'no-python');
const store=require('../store.cjs');
assert.equal(store.dir,cache);
const jobs=require('../jobs.cjs');
after(()=>{
  jobs.shutdown();
  assert.equal(path.dirname(fs.realpathSync(cache)),fs.realpathSync(work));
  fs.rmSync(cache,{recursive:true,force:true,maxRetries:3});
});

for(const cabinet of [true,false]){
  const name=cabinet?'Cabinet':'Instrument';
  test(name+' rechecks session artifacts and recovers missing or damaged previews',async t=>{
    const I=cabinet?require('../design.js'):require('../../library/scenes/engine.js');
    const plates=cabinet?require('../previews.js'):require('../../library/previews.js');
    const runtime=cabinet?require.resolve('../runtime.js'):require.resolve('../../library/runtime.js');
    const renderer=cabinet?require('../renderer.cjs'):require('../scene-renderer.cjs');
    // Real jobs, storage and HTTP artifact validation. No renderer or working stock.
    const data=fs.readFileSync(path.resolve(store.root,cabinet?'':'library',plates.plates[0].file));
    const frame=t.mock.method(renderer,'frame',async()=>({receipt:store.save(data,'webp')}));
    const server=await require('../server.cjs').listen({port:0});
    t.after(()=>new Promise(resolve=>server.close(resolve)));
    const location=new URL('http://127.0.0.1:'+server.address().port);
    let requests=0;
    const scope={[name]:I,[name+'Plates']:plates,location,setTimeout,DOMException,
      fetch(url,options){requests++;return fetch(new URL(url,location),options)}};
    vm.runInNewContext(fs.readFileSync(runtime,'utf8'),scope);
    const studio=cabinet?scope.Studio:scope.InstrumentStudio;
    const spec=I.create(),options={width:720};
    assert.equal((await studio.render(spec)).cached,true);
    assert.equal(requests,0,'bundled previews work offline');
    const initial=await studio.render(spec,options);
    assert.equal(initial.status,'complete');
    assert.equal((await studio.render(spec,options)).cached,true);
    assert.equal(frame.mock.callCount(),1);
    const controller=new AbortController();
    const pending=studio.render(spec,options,undefined,controller.signal);
    controller.abort();
    await assert.rejects(pending,{name:'AbortError'});
    const request=scope.fetch;
    scope.fetch=async()=>({ok:false,status:503});
    await assert.rejects(studio.render(spec,options),/verify the saved preview/);
    assert.equal(studio.preview(spec,options),initial.url);
    assert.equal(frame.mock.callCount(),1);
    scope.fetch=request;
    for(const damage of ['deleted','truncated']){
      if(damage==='deleted')fs.unlinkSync(initial.file);
      else fs.writeFileSync(initial.file,'bad');
      assert.equal(jobs.status(initial.id).error.code,'DAMAGED_OUTPUT');
      const count=frame.mock.callCount();
      const repaired=await studio.render(spec,options);
      assert.equal(frame.mock.callCount(),count+1,damage);
      assert.equal(repaired.status,'complete');
      assert.equal(repaired.url,initial.url);
      assert.equal(studio.preview(spec,options),initial.url);
      assert.deepEqual(store.artifact(initial.sha256+'.webp'),data);
    }
  });
}
