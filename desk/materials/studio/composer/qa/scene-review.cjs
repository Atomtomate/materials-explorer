'use strict';
// node composer/qa/scene-review.cjs --check (read only) or --pack (publish)
// The scene runner is completely independent of this optional image review.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {execFileSync}=require('node:child_process');
const {zstdDecompressSync}=require('node:zlib');
const JSZip=require('jszip');
const sharp=require('sharp');
const {root,sha,write}=require('../store.cjs');
const {design,ruby,assertions}=require('../scene-trial.cjs');
const {I,R}=require('../station.cjs');
const out=path.resolve(root,'../../../output/nocturne');
const dir=path.join(out,'scene-trial');
const read=f=>fs.readFileSync(path.join(dir,f));
const json=data=>JSON.stringify(data,null,2)+'\n';
const settings=['window','platform'];
const images={
  window:'b3c72556f031884e9051915fd76a0355d693b5dd49d7b5070dcd80d9bb5460aa',
  platform:'350738dee174a89e41f843f20e2f3733c6e4126f3200027eb6971e0ac5ace2c2'
};
const fonts=[
  ...['eb-garamond','ibm-plex-sans'].flatMap(face=>[face+'-latin-wght-normal.woff2',face+'.LICENSE.txt']
    .map(file=>[file,'fonts/'+file])),['OFL-Cinzel.txt','games/wow/fonts/OFL-Cinzel.txt']
];
const assets=['index.html','review.css','review.js','README.md','BRIEF.md','prompts.md','native.json','fidelity.json',
  'inputs.json','evidence.js',...fonts.map(([file])=>'fonts/'+file)];
const link=master=>'../../../desk/materials/studio/library/'+I.link(master.scene.spec);

// The two complete records at 115b46b pin the CPU render, its runner, all
// four trial files and the six original reports. Only the device-selection
// migration below may differ when checking those exact records offline.
const cpu={
  native:'facd029bb7204eef54ebc955b8bb8911d7f7ab4c2064aef0a9ea8af26d329743',
  inputs:'6b116f0007e84022c03b9cfce024710ec4dad52d230a553227de173abd1ca25b'
};
const migration={
  render:'04202ff8ed66f3e505559fca97f41892d98894f62ff67082d656335bb41dac1f',
  runner:'940e5cd0ae5ce9a0fd9a0c3eded0c574a3748cbec5b2e19b996265be88a38484'
};
function sources(){
  const files=['render.py','window.py','railway.py','portable.py'];
  return {
    trial:Object.fromEntries(files.map(name=>[name,sha(fs.readFileSync(path.join(root,'library/trial',name)))])),
    runner:sha(fs.readFileSync(path.join(root,'composer/scene-trial.cjs')))
  };
}
function verifySources(nativeBytes,inputBytes,live){
  const {records,reports}=JSON.parse(nativeBytes);
  const saved=inputBytes&&JSON.parse(inputBytes);
  const historical=sha(nativeBytes)===cpu.native;
  if(historical){
    assert(saved,'The frozen CPU trial is read-only. Use --check.');
    assert.equal(sha(inputBytes),cpu.inputs,'Frozen CPU inputs changed');
    const {'render.py':original,...fixed}=records;
    const {'render.py':render,...current}=live.trial;
    assert.deepEqual(current,fixed,'A supporting trial source changed');
    if(render!==original||live.runner!==saved.runner)
      assert.deepEqual({render,runner:live.runner},migration,'Unrecognized change to the CPU trial sources');
  }else{
    assert.deepEqual(records,live.trial,'Native reports require the current trial sources');
    if(saved)assert.equal(saved.runner,live.runner,'Scene runner changed');
    const backend=reports['native-window'].backend;
    assert(require('../cycles.cjs').labels.includes(backend),'Expected a recorded Cycles backend');
    for(const [id,report] of Object.entries(reports))assert.equal(report.backend,backend,id+' changed backend');
  }
  if(saved)assert.deepEqual(saved.trial,records,'Trial records disagree');
  return {records,reports,historical,saved};
}

function checkScenePaths(bytes,name){
  // Blender UI state and bytes beyond a field's first NUL can retain old paths.
  if(!zstdDecompressSync){
    console.warn('Node lacks Zstandard support. Skipped the decompressed path check for '+name);
    return;
  }
  const raw=zstdDecompressSync(bytes);
  assert.equal(raw.toString('ascii',0,7),'BLENDER');
  assert(!/[\\/](?:Users|home|AppData|\.work)[\\/]/i.test(raw.toString('latin1')),
    name+' still has a local user or build path');
}

async function pack(data) {
  const zip=new JSZip();
  const hashes={};
  const add=(name,bytes)=>zip.file(name,bytes,{date:new Date('2026-12-26T00:00:00Z'),createFolders:false});
  for (const file of assets.sort()) {
    // Drop workspace links from the portable archive. Every other byte is shared.
    let bytes=file==='evidence.js'?Buffer.from('window.studyEvidence='+JSON.stringify(data)+';\n'):read(file);
    if(file==='index.html')bytes=Buffer.from(require('../../standalone.cjs')(bytes.toString('utf8'),controls=>
      '<header><div class="shell mast"><a class="brand" href="#compare">Materials Explorer</a>'+
      controls+'</div></header>'));
    hashes[file]=sha(bytes);
    add(file,bytes);
  }
  add('SHA256SUMS.txt',Object.entries(hashes).map(([name,digest])=>digest+'  '+name+'\n').join(''));
  const buffer=await zip.generateAsync({type:'nodebuffer',compression:'STORE'});
  const check=await JSZip.loadAsync(buffer,{checkCRC32:true});
  for (const [name,digest] of Object.entries(hashes))assert.equal(sha(await check.file(name).async('nodebuffer')),digest,name);
  assert(!(await check.file('evidence.js').async('string')).includes('editorLinks'));
  write(path.join(out,'Station-3A-trial.zip'),buffer);
  console.log('Portable review checked',Object.keys(check.files).length,'files,',buffer.length,'bytes, SHA-256',sha(buffer));
}

async function main(){
  const args=process.argv.slice(2);
  assert(args.length===0||args.length===1&&['--check','--pack'].includes(args[0]),
    'Use node composer/qa/scene-review.cjs [--check | --pack]');
  const check=args.includes('--check'),live=sources();
  const nativeBytes=read('native.json'),inputBytes=check?read('inputs.json'):null;
  const {records,reports:native,historical,saved}=verifySources(nativeBytes,inputBytes,live);
  assert(nativeBytes.equals(Buffer.from(json({records,reports:native}))),'Unexpected native.json bytes');
  const source=await require('../handoff.cjs').handoff();
  const handoff=await JSZip.loadAsync(source,{checkCRC32:true});
  for(const name of Object.keys(handoff.files))assert(read(name).equals(await handoff.file(name).async('nodebuffer')),name);
  const editorLinks={},masters={},resolved={};
  for(const k of settings){
    const master=masters[k]=design(read(k+'.json'));
    const alt=masters['ruby-'+k]=design(read('ruby-'+k+'.json'));
    assert.equal(alt.text,ruby(master).text);
    editorLinks[k]=link(master);
    editorLinks['ruby-'+k]=link(alt);
    for (const [id,entry] of [[k,master],['ruby-'+k,alt]]) {
      resolved[id]={values:entry.scene.values,locks:entry.scene.spec.locks};
    }
    assert.equal(sha(read('ai-'+k+'.png')),images[k]);
    assets.push(k+'.json',k+'.webp','ruby-'+k+'.json','ai-'+k+'.png');
  }
  assert.deepEqual(I.patch(masters.window.scene.spec,{'environment.id':'platform'}),masters.platform.scene.spec);
  const frames=['native-window','native-platform','native-window-platform','native-platform-window','ruby-window','ruby-platform'];
  assert.deepEqual(Object.keys(native).sort(),[...frames].sort());
  for(const id of frames){
    const [kind,setting,light=setting]=id.split('-');
    const master=masters[kind==='ruby'?id:light];
    const report=native[id];
    assertions(report,setting,master);
    assert.deepEqual(report.panel,native[kind+'-window'].panel);
    for(const key of ['mountsMm','mountsPx','contextCamera','assemblyCamera','seed'])
      assert.deepEqual(report[key],native['native-window'][key],key);
    assert.deepEqual(report.contacts,native['native-'+setting].contacts);
    assert.equal(report.samples,48);
    assert.equal(report.lightingPower,master.scene.values['light.power']);
    assert.equal(report.contacts.length,setting==='window'?2:4);
    if(kind==='native'&&setting===light){
      assert(report.blendReopened);
      if(args.includes('--pack')||fs.existsSync(path.join(dir,id+'.blend'))){
        const scene=read(id+'.blend');
        assert.equal(sha(scene),report.blendSHA256);
        checkScenePaths(scene,id);
        assets.push(id+'.blend');
      }
    }
    const png=read(id+'.png'),meta=await sharp(png).metadata();
    assert.deepEqual([meta.width,meta.height,meta.format],[1536,1024,'png']);
    assert.equal(sha(png),report.imageSHA256);
    assert.equal(sha(await sharp(png).removeAlpha().raw().toBuffer()),report.rgbSHA256);
    assert(!png.includes(Buffer.from('tEXtFile\0')));
    assets.push(id+'.png');
  }
  assert.equal(new Set(frames.map(id=>native[id].imageSHA256)).size,frames.length);
  const measure=(...flags)=>JSON.parse(execFileSync(process.execPath,[path.join(__dirname,'scene-fidelity.cjs'),...flags]));
  const control=measure('--control'),fidelity=measure();
  for(const k of settings){
    const a=control[k].panelRGB;
    assert.equal(a.exact,a.total);
    assert(fidelity[k].registration.rmsPx<1);
  }
  const renderer=R.build();
  const inputs={handoff:sha(source),rendererInputs:renderer.files,trial:records};
  const comparison={aiImages:images,prompts:sha(read('prompts.md')),
    identitySamples:Object.fromEntries(settings.map(k=>[k,control[k].panelRGB.total]))};
  if(check){
    // The runner was verified against its own source generation above.
    const {runner,...rest}=saved;
    assert.deepEqual(rest,{...inputs,...comparison},'Scene trial inputs changed');
    assert(inputBytes.equals(Buffer.from(json(saved))),'Unexpected inputs.json bytes');
  }
  function save(name,bytes){
    if(check)assert(read(name).equals(Buffer.from(bytes)),name+' does not match the reviewed bytes');
    else write(path.join(dir,name),bytes);
  }
  for(const [name,file] of fonts)save('fonts/'+name,fs.readFileSync(path.resolve(root,'../../../assets',file)));
  if(!check)save('inputs.json',json({...inputs,runner:live.runner,...comparison}));
  save('fidelity.json',json(fidelity));
  save('evidence.js','window.studyEvidence='+JSON.stringify({fidelity,native,resolved,editorLinks})+';\n');
  if(check)console.log(historical?'Read-only review of the frozen CPU trial at 115b46b.':
    'Read-only review of the current trial on '+native['native-window'].backend+'.');
  console.log('Two masters, two variants, six native renders, two unmodified AI edits and image controls verified. Packed scenes checked:',assets.filter(f=>f.endsWith('.blend')).length);
  if(args.includes('--pack'))await pack({fidelity,native,resolved});
}
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1;});
module.exports={sources,verifySources};
