'use strict';
const {test,after}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {spawnSync}=require('node:child_process');
const JSZip=require('jszip');

const parent=path.resolve(__dirname,'../.work');
fs.mkdirSync(parent,{recursive:true});
const scratch=fs.mkdtempSync(path.join(parent,'replay-'));
process.env.NOCTURNE_CACHE=scratch;
process.env.NOCTURNE_PYTHON=path.join(scratch,'no-python');
process.env.NOCTURNE_DEVICE='AUTO';
const jobs=require('../jobs.cjs');
const {verify}=require('../verify.cjs');
const {digest,sha}=require('../store.cjs');
const station=require('../station.cjs');
after(()=>{
  jobs.shutdown();
  assert.equal(path.dirname(fs.realpathSync(scratch)),fs.realpathSync(parent));
  assert.ok(path.basename(scratch).startsWith('replay-'));
  fs.rmSync(scratch,{recursive:true,force:true,maxRetries:3});
});

function run(bin,args,cwd,input,status=0){
  // A single PowerShell replay runs several Node commands on Windows on Arm.
  const timeout=bin==='powershell.exe'&&process.arch==='arm64'?90000:30000;
  const result=spawnSync(bin,args,{cwd,input,encoding:'utf8',windowsHide:true,timeout});
  assert.equal(result.status,status,result.error?.message||result.stderr);
  return status?result.stderr:result.stdout;
}
function powershell(cwd,commands){
  // Run only the expected commands, after matching them against the guide.
  const cli=path.relative(cwd,require.resolve('../cli.cjs'));
  const script=commands.map(line=>line.replace(/node (?:composer\/)?cli.cjs/,'node '+cli)+
    '\nif ($LASTEXITCODE) { exit $LASTEXITCODE }').join('\n');
  run('powershell.exe',['-NoProfile','-NonInteractive','-Command',script],cwd);
}
async function save(zip,file){
  // Repack edits with correct CRCs to exercise the content checks.
  fs.writeFileSync(file,await zip.generateAsync({type:'nodebuffer',compression:'STORE'}));
}

for(const [view,I,S,E,writer] of [
  ['dial',require('../design.js'),require('../runtime.js'),require('../export.cjs'),'composer/export.cjs'],
  ['gauge',require('../../library/scenes/engine.js'),require('../../library/runtime.js'),
    require('../scene-export.cjs'),'composer/scene-export.cjs'],
  ['lamp',station.I,station.S,station.E,'composer/scene-export.cjs']
]){
  test(I.catalog.model+' exports one identical package for a default or explicitly named current view',async()=>{
    const cwd=path.join(scratch,view);
    fs.mkdirSync(cwd);
    const spec=I.create({'scene.view':view},['scene.view']);
    const options={quality:'preview',width:900,views:[view]};
    assert.ok(S.bundled(spec));
    const cli=JSON.parse(run(process.execPath,[require.resolve('../cli.cjs'),'export','-'],cwd,JSON.stringify(spec)));
    const editor=jobs.start('export',spec,options);
    const observer=jobs.start('export',spec);
    assert.ok(observer.shared);
    assert.equal(jobs.cancel(observer.id).status,'canceled');
    const finished=await jobs.wait(editor.id);
    assert.equal(finished.status,'complete',finished.error?.message);
    const direct=await E.bundle(spec,S.settings({},spec),new AbortController().signal);
    for(const job of [cli,finished,direct]){
      assert.equal(job.cached,true);
      assert.deepEqual(job.settings.views,[view]);
      assert.equal(job.key,cli.key);
      assert.equal(job.sha256,cli.sha256);
    }

    const zip=await JSZip.loadAsync(fs.readFileSync(cli.file));
    const guide=await zip.file('README.md').async('string');
    const command="'"+JSON.stringify(options)+"' | node cli.cjs export design.json - --out repeat.zip";
    assert.ok(guide.split('\n').includes(command));
    if(process.platform==='win32'){
      fs.writeFileSync(path.join(cwd,'design.json'),await zip.file('design.json').async('nodebuffer'));
      powershell(cwd,[command]);
      assert.equal(sha(fs.readFileSync(path.join(cwd,'repeat.zip'))),cli.sha256);
    }
    assert.equal((await verify(cli.file)).key,cli.key);

    const copy=path.join(cwd,'changed.zip');
    const doc=JSON.parse(await zip.file('manifest.json').async('string'));
    const badGuide=e=>e.issue?.code==='MANIFEST'&&e.issue.path==='README.md';
    zip.file('README.md',guide+'Additional instructions');
    await save(zip,copy);
    await assert.rejects(verify(copy),badGuide);

    // Both earlier v1 variants remain verifiable with their original keys.
    // Changing only the reproduction line in a current package is an error.
    for(const views of [[view],undefined]){
      const oldCommand="node cli.cjs export design.json '"+JSON.stringify({...options,views})+"' --out repeat.zip";
      const oldGuide=guide.replace(command,oldCommand);
      zip.file('README.md',oldGuide);
      if(views){
        await save(zip,copy);
        await assert.rejects(verify(copy),badGuide);
      }else delete doc.settings.views;
      doc.provenance.code[writer]='0'.repeat(64);
      zip.file('manifest.json',JSON.stringify(doc));
      await save(zip,copy);
      const receipt=await verify(copy);
      assert.deepEqual(receipt.settings,doc.settings);
      assert.equal(receipt.key,digest(doc));
      assert.deepEqual(receipt.local.changed,[writer]);
      zip.file('README.md',oldGuide+'Additional instructions');
      await save(zip,copy);
      await assert.rejects(verify(copy),badGuide);
    }
  });
}

test('invalid UTF-8 in any package JSON entry is a coded input error',async()=>{
  const spec=require('../design.js').create();
  const result=await jobs.wait(jobs.start('export',spec).id);
  assert.equal(result.status,'complete',result.error?.message);
  const copy=path.join(scratch,'encoding.zip');
  for(const name of ['design.json','recipe.json','manifest.json']){
    const zip=await JSZip.loadAsync(fs.readFileSync(result.file));
    zip.file(name,Buffer.from([0xc9]));
    await save(zip,copy);
    const {error}=JSON.parse(run(process.execPath,[require.resolve('../verify.cjs'),copy],scratch,undefined,2));
    assert.equal(error.code,'ENCODING');
    assert.equal(error.path,name);
  }
});

test('the room save examples preserve the locked midnight and change only the lamp',()=>{
  const guide=fs.readFileSync(path.resolve(__dirname,'../../scenes/README.md'),'utf8').replaceAll('\r','');
  const commands=[
    `'{"model":"nocturne.room@1"}' | node composer/cli.cjs new - --out first-light.json`,
    `'{"mood.time":"00:00"}' | node composer/cli.cjs patch first-light.json - --out midnight.json`,
    `'["mood.time"]' | node composer/cli.cjs lock midnight.json - --out fixed-night.json`,
    `'{"mood.lamp":"off"}' | node composer/cli.cjs patch fixed-night.json - --out lamp-off.json`
  ];
  assert.ok(guide.includes(commands.join('\n')));
  if(process.platform!=='win32')return;
  powershell(scratch,commands);
  const read=name=>JSON.parse(fs.readFileSync(path.join(scratch,name+'.json'),'utf8'));
  assert.deepEqual(read('first-light').mood,{time:'06:15',lamp:'auto'});
  assert.deepEqual(read('midnight').mood,{time:'00:00',lamp:'auto'});
  assert.deepEqual(read('fixed-night'),{...read('midnight'),locks:['mood.time']});
  assert.deepEqual(read('lamp-off'),{...read('fixed-night'),mood:{time:'00:00',lamp:'off'}});
});
