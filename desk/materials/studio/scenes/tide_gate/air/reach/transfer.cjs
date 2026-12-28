'use strict';
// node scenes/tide_gate/air/reach/transfer.cjs CACHE [--controls] [--save | --replay]
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const {read}=require('../../../trial/surfaces.cjs');
const sharp=require('node:module').createRequire(require.resolve('../../../../composer/package.json'))('sharp');
const m=require('./meter.cjs');
const {section,compare}=require('./shore.cjs');
const json=file=>JSON.parse(fs.readFileSync(file,'utf8'));
const digest=file=>createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const local=name=>path.join(__dirname,name);
const round=(_,v)=>typeof v==='number'?+v.toPrecision(9):v;
const Y=rgb=>Float64Array.from(rgb[0],(r,i)=>.2126*r+.7152*rgb[1][i]+.0722*rgb[2][i]);
const tags=['near','middle','far'];
const projections=require('./windows.json');
const core=(i,key)=>tags[i]+key;

function windows(){
  const boxes={};
  for(const key of ['shaft','darkAir','waterHit','windward','lowerHook','nearBlue','warmThrow'])
    boxes[key]=projections.areas[key];
  for(const [index,[x,y]] of projections.buoys.entries()){
    const z=1.177-1.64,d=y+3.4,ppm=1536*32/36/(d+.012*z);
    const u=768+ppm*x*Math.hypot(1,.012),v=432+ppm*(.012*d-z);
    for(const [key,a,b] of [['Core',-.14,.14],['Left',-.49,-.33],['Right',.33,.49]])
      boxes[core(index,key)]=[u+ppm*a,v-.18*ppm,u+ppm*b,v+.18*ppm].map(v=>Math.ceil(v-.5));
  }
  return {...boxes,nearRightHigh:[1436,473,1450,488],nearRightLow:[1436,488,1450,504],
          inner:[1332,416,1368,488],outer:[1440,416,1504,488],tail:[1464,416,1504,488],
          crest:[1464,416,1504,452],foot:[1464,472,1504,488],cap:[1400,432,1413,448]};
}

function row(f,rgb,box){
  const q=m.at({...f,rgb},box);
  return {mean:q.mean,median:q.median,blocks:q.blocks,rgb:q.rgb};
}
function lamps(areas){
  const out={};
  for(const k of tags){
    const c=areas[k+'Core'];
    const relative=flank=>({stops:Math.log2(c.mean/flank.mean),
      medianStops:Math.log2(c.median/flank.median),
      codeContrast:(c.display.mean-flank.display.mean)/(c.display.mean+flank.display.mean)});
    out[k]={buoys:c.Buoys.mean,total:c.mean,display:c.display.mean,
            left:relative(areas[k+'Left']),right:relative(areas[k+'Right'])};
  }
  return out;
}

async function scan(dir,f,boxes){
  const {w,h}=f;
  const px=await sharp(f.png).removeAlpha().toColourspace('srgb').raw().toBuffer();
  assert.equal(px.length,w*h*3);
  const bytes=[0,1,2].map(c=>Uint8Array.from({length:w*h},(_,i)=>px[3*i+c]));
  const printed={...f,signal:Y(bytes)};
  const areas={};
  for(const [name,box] of Object.entries(boxes)){
    areas[name]={...row(f,f.rgb,box),display:row(printed,bytes,box)};
  }
  for(const name of ['Buoys','Natural','Beam','Near','Far']){
    const planes=read(path.join(dir,f.meta.id+'-'+name+'.exr'),w,h);
    const rgb=['R','G','B'].map(k=>planes['Linear.'+k]);
    const g={...f,signal:Y(rgb)};
    for(const [key,box] of Object.entries(boxes))areas[key][name]=row(g,rgb,box);
  }
  return {areas,lamps:lamps(areas)};
}

function configuration(root,id){
  const info=json(path.join(root,id+'.json'));
  const medium=info.parts.air;
  const {variant,...same}=medium;
  const hook=same.banks.find(q=>q.name==='Windward hook');
  const spec=hook.redistribution;
  delete hook.redistribution;
  return {variant,same,spec};
}

function summary(drift,wall,boxes){
  const delta={};
  for(const [name,box] of Object.entries(boxes)){
    const patch=compare(drift,wall,box);
    const beam=compare({...drift,signal:drift.beam},{...wall,signal:wall.beam},box);
    delta[name]={...patch,beam:beam.signed,beamAbsolute:beam.absolute,beamMedianAbsolute:beam.medianAbsolute};
  }
  return delta;
}

async function transfer(cache,controls,save,replay=false) {
  assert(!((controls||replay)&&save),'Only the original series can replace the archive');
  const folder=path.join(cache,'transfer'),base=path.join(cache,'final');
  const rays=json(path.join(cache,'rays.json'));
  const archive=require('./metrics.json').frames;
  const inputs=Object.fromEntries(['../drift.py','../wall.py','../wind.py','harbour.py','meter.cjs',
      'lock.json','windows.json','transfer.cjs','shore.cjs'].map(k=>[k,digest(local(k))]));
  const day=require('./shore/F/metrics.json').sets[1827];
  const boxes=windows(),output={inputs,boxes,pairs:{}},index={};
  if(save)fs.mkdirSync(local('transfer'),{recursive:true});
  for(const light of ['night','dawn']){
    const id=light+'-wind-inlet-on-1827-24';
    const open=m.load(base,id.replace('-wind-','-open-'));
    const wall=m.load(base,id);
    const known=archive[wall.key];
    for(const f of [wall,open]){
      const original=archive[f.key].meta;
      if(!replay)assert.equal(f.meta.receipt,original.receipt);
      for(const field of ['mood','seed','samples','rect','ev','volumeBounces','lights',
                          'neighbours','device','version','gate','indirectClamp','beamState',
                          'solar','sunAngle','energy','objects','airObjects','banks','variant'])
        assert.deepEqual(f.meta[field],original[field],field);
    }
    const pair=output.pairs[light]={open:open.meta.receipt};
    const labels=controls?['D']:['D','F'];
    const config=configuration(base,id);
    assert.equal(config.variant,'wall');
    assert.equal(config.spec,undefined);
    for(const label of labels){
      const dir=label==='D'?base:folder;
      const frame=label==='D'?wall:m.load(dir,id);
      const {meta}=frame;
      for(const field of ['mood','seed','samples','rect','ev','volumeBounces','lights',
                          'neighbours','device','version','gate','indirectClamp','beamState',
                          'solar','sunAngle','energy','objects','airObjects'])
        assert.deepEqual(meta[field],wall.meta[field],field);
      assert.equal(meta.banks,day[label].meta.banks);
      assert.equal(meta.variant,day[label].meta.variant);
      assert.equal(meta.variant,inputs[label==='D'?'../wall.py':'../drift.py']);
      assert.deepEqual(meta.solar,light==='night'?[119,29]:[22.5,8.2]);
      assert.equal(meta.seed,1827);
      assert.equal(meta.samples,24);
      assert.equal(meta.airObjects,11);
      assert(Object.keys(meta.lights).length===8&&Object.values(meta.lights).every(Boolean));
      if(label==='F'){
        const candidate=configuration(dir,id);
        assert.equal(candidate.variant,'drift');
        assert.deepEqual(candidate.same,config.same);
        assert.deepEqual(candidate.spec.shoal,[.275,-1.80,-.15,.18]);
        pair.delta=summary(frame,wall,boxes);
      }
      const {areas,lamps}=await scan(dir,frame,boxes);
      const stats=m.inspect(frame,rays.mask,rays.receiverMasks);
      const outer=section(frame,open);
      const q=pair[label]={id:frame.key,meta,areas,lamps,hull:stats.hull,rock:stats.rockEdge,
              stripes:stats.stripes,outer,coreWater:stats.areas.waterCore};
      assert.equal(stats.circuit.shaft.Beam,areas.shaft.Beam.mean);
      if(save){
        const file=(label==='D'?'plates/':'transfer/')+frame.key+'.webp';
        if(label==='F')await sharp(frame.png).webp({lossless:true,effort:4}).toFile(local(file));
        const raw=p=>sharp(p).removeAlpha().toColourspace('srgb').raw().toBuffer();
        assert.deepEqual(await raw(frame.png),await raw(local(file)));
        q.file=file;
        q.hash=digest(local(file));
        if(label==='D')assert.equal(q.hash,known.plateHash);
        index[frame.key]={rect:meta.rect,file,lamp:lamps.near.buoys,
          flank:lamps.near.right.stops,beam:areas.shaft.Beam.mean,cliff:areas.outer.mean};
      }
      console.log(light,label,frame.meta.secondsAfterQueue,'s',
          'near',lamps.near.buoys.toFixed(5),'right',lamps.near.right.stops.toFixed(4),
          'shaft',areas.shaft.Beam.mean.toFixed(6),'water',areas.waterHit.Beam.mean.toFixed(6),
          'outer',areas.outer.mean.toFixed(5));
    }
  }
  if(save){
    fs.writeFileSync(local('transfer/metrics.json'),JSON.stringify(output,round,2)+'\n');
    fs.writeFileSync(local('transfer/readings.js'),'const transfer = '+JSON.stringify({index,boxes},round)+';\n');
  }
  return output;
}
if(require.main===module)transfer(process.argv[2],process.argv.includes('--controls'),
    process.argv.includes('--save'),process.argv.includes('--replay')).catch(e=>{console.error(e);process.exitCode=1;});
module.exports={transfer,windows,lamps};
