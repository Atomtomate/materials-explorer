// Package already rendered plates. Never launch Blender, rescale or grade.
'use strict';
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
sharp.concurrency(1);
sharp.cache(false);
const digest=b=>createHash('sha256').update(b).digest('hex');
const dir=path.join(__dirname,'plates');
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const base=read(path.join(__dirname,'manifest.json'));
const ledger=path.join(dir,'records.json');

async function collect(folder, name, key) {
  const receipt=path.join(folder,name+'.json'), record=read(receipt);
  const old=fs.existsSync(ledger)?read(ledger):{};
  const group=key||name;
  if(!/^[a-z0-9-]+$/.test(group))throw Error('Use a short lower-case key');
  let wanted=[];
  if(record.matched){
    const base=old[record.matched];
    assert.equal(record.matched,'reader-dawn');
    for(const field of ['mood','view','size','version','eye','target','lens','field','device',
                        'seed','samples','threads','light','source'])assert.deepEqual(record[field],base[field],field);
    assert.deepEqual(record.fit,base.states.field.fit);
    assert.equal(record.control,base.states.field.sha256);
    const guard=read(path.join(__dirname,'mantle.json'));
    assert.equal(record.added['wick.py'],guard.source);
    assert.deepEqual(record.observed,guard.inlet.lamp);
    wanted=[[record.file,record.sha256,group]];
  }else if(record.states){
    assert.equal(record.device.backend,'CPU');
    assert.equal(record.threads,1);
    wanted=['control','field'].map(state=>{
      const r=record.states[state];
      assert.equal(r.fit.state,state);
      return [r.file,r.sha256,group+'-'+state];
    });
  } else {
    assert.equal(record.view,'inlet');
    assert.deepEqual(record.camera,base.camera);
    if(group.startsWith('fitted-')){
      const trial=read(path.join(__dirname,'fitted','manifest.json'));
      const measured=read(path.join(__dirname,'measurements.json'));
      const mantle=read(path.join(__dirname,'mantle.json'));
      const original=old[record.mood];
      assert.equal(group,'fitted-'+record.mood);
      for(const field of ['camera','size','version','device','seed','samples','exposure','lights'])
        assert.deepEqual(record[field],original[field],field+' differs from original');
      for(const field of ['source','fit','fittings','craft'])
        assert.deepEqual(record[field],trial[field],field+' differs from the eight-mesh survey');
      assert.deepEqual(record.parts.inventory.carriers,measured.carriers);
      assert.deepEqual(record.parts.inventory.carriers,trial.fitted);
      assert.equal(record.objects,trial.active.objects);
      assert.equal(record.source['wick.py'],mantle.source);
      assert.equal(record.parts.wick.circuit,'Pilot');
      const expected=record.mood==='day'?trial.seat:{...mantle.inlet.lamp,mood:record.mood};
      assert.deepEqual(record.parts.wick.seat,expected);
      assert.equal(record.parts.wick.lit,record.lights.Pilot);
    }else if(group.startsWith('later-')){
      // Same camera, different environment. Never insert into the matched set.
      assert.equal(group,'later-'+record.mood);
      const later=read(path.join(__dirname,'joint','landing.json'));
      const original=old[record.mood];
      for(const field of ['camera','size','version','device','seed','samples','exposure','lights'])
        assert.deepEqual(record[field],original[field],field+' differs from original');
      for(const field of ['source','fit','fittings','craft'])
        assert.deepEqual(record[field],later[field],field+' differs from the later trial');
      assert.deepEqual(record.parts.inventory.carriers,later.fitted);
      assert.equal(record.objects,later.activeObjects);
      if(record.mood===later.mood)assert.equal(later.receipt,digest(fs.readFileSync(receipt)));
    }else if(group.startsWith('joint-')){
      const trial=read(path.join(__dirname,'joint','manifest.json'));
      const original=old[record.mood];
      assert.equal(group,'joint-'+record.mood);
      for(const field of ['camera','size','version','device','seed','samples','exposure','lights'])
        assert.deepEqual(record[field],original[field],field+' differs from original');
      assert.deepEqual(record.natural,original.light);
      assert.deepEqual(record.source,trial.source);
      assert.deepEqual(record.fit,trial.fit);
      assert.deepEqual(record.fittings,trial.fittings);
      assert.deepEqual(record.parts.inventory.carriers,trial.fitted);
      assert.equal(record.objects,trial.active.objects);
    }else{
      const changed=Object.keys(record.source).filter(f=>record.source[f]!==base.source[f]);
      assert.deepEqual(changed,[], 'Different source for '+name+' · '+changed.join(', '));
      assert.equal(record.objects,base.original.objects);
    }
    wanted=[[name+'.png',record.files[name+'.png'],group]];
  }
  const images={};
  fs.mkdirSync(dir,{recursive:true});
  for (const [file,hash,slug] of wanted) {
    assert.equal(path.basename(file),file);
    const bytes=fs.readFileSync(path.join(folder,file));
    assert.equal(digest(bytes),hash,file);
    const pixels=sharp(bytes);
    const info=await pixels.metadata();
    assert.deepEqual([info.width,info.height],record.size);
    const output=await pixels.webp((record.states||record.matched)?{lossless:true,effort:2}:{quality:94,effort:2}).toBuffer();
    const dest=slug+'.webp';
    fs.writeFileSync(path.join(dir,dest),output);
    images['plates/'+dest]={origin:file,input:hash,sha256:digest(output)};
  }
  const {mood,view,size,version,camera,eye,target,lens,field,device,seed,samples,threads,
    light,natural,lights,exposure,source,states,fit,fittings,objects}=record;
  old[group]={receipt:digest(fs.readFileSync(receipt)),mood,view,size,version,camera,eye,
    target,lens,field,device,seed,samples,threads,light:light||natural,lights,
    exposure,source,states,images};
  if(record.matched)Object.assign(old[group],{matched:record.matched,control:record.control,
    fit:record.fit,observed:record.observed,emitter:record.emitter,added:record.added});
  if(group.startsWith('joint-'))Object.assign(old[group],{fit,fittings,objects});
  if(group.startsWith('fitted-'))Object.assign(old[group],{fit,fittings,objects,craft:record.craft,wick:record.parts.wick});
  if(group.startsWith('later-'))Object.assign(old[group],{fit,fittings,objects,craft:record.craft});
  fs.writeFileSync(ledger,JSON.stringify(old,null,2)+'\n');
  console.log(group, size.join(' × '),Object.keys(images).join(', '));
}
if(require.main===module){
  const [, , dir,name,key]=process.argv;
  if(!dir||!name)throw Error('node collect.cjs SOURCE_DIRECTORY RECORD_STEM [PLATE_NAME]');
  collect(dir,name,key).catch(e=>{console.error(e);process.exitCode=1;});
}
