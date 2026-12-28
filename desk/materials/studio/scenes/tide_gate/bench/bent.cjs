'use strict';
// Pair the two shadow policies with the same flight in the same complete scene.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {digest}=require('./layers.cjs');
const {load,stats}=require('./mosaic.cjs');
const {opens}=require('./landing.cjs');
const {mask}=require('./returned.cjs');
const sum=a=>a.reduce((s,n)=>s+n,0);
const names=['native','blocked','mapped','bent','cut'];
const prefix='dawn-2100-680-shelf';
async function run(root){
  const frames=[],captures=[];
  let ref;
  for(const [i,name] of names.entries()){
    const bend=i>=3;
    const mode=bend?names[i-3]:name;
    const dir=path.join(root,bend?'lightmap-2':'lightmap-1'),tag=prefix+'-'+mode;
    const plate=await load(dir,tag);
    const r=plate.rec;
    const data=opens(dir,tag,r,'Natural');
    if(!ref)ref=r;
    for(const k of ['mood','view','camera','lights','device','version','size','seed','samples','volumeBounces',
                    'exposure','clampIndirect','natural','fit','fittings','craft','objects','materials','vertices','faces'])
      assert.deepEqual(ref[k],r[k],k);
    assert.deepEqual(r.size,[896,504]);assert.equal(r.view,'shelf');
    assert.equal(r.natural.azimuth,21);assert.equal(r.natural.elevation,6.8);
    assert.equal(r.parts.focusing.mode,'ripple');assert.equal(r.parts.focusing.spectrum,'quiet');
    for(const [k,h] of Object.entries(ref.source)){
      if(k!=='expose.py'||!bend)assert.equal(h,r.source[k],k);
      assert.equal(digest(fs.readFileSync(path.join(dir,'code/scenes/tide_gate',k))),r.source[k],k);
    }
    for(const [k,v] of Object.entries(ref.parts)){
      if(k==='incident')continue;
      if(k==='water')assert.deepEqual(r.parts.water,{...v,shadowApproximation:!bend});
      else assert.deepEqual(v,r.parts[k],k);
    }
    if(bend){
      assert.equal(r.parts.bent.sourceCount,0);assert(r.parts.bent.refractiveCaustics);
      assert.equal(r.parts.bent.directTransmittance,null);assert.equal(r.parts.bent.filterGlossy,1);
      assert.equal(digest(fs.readFileSync(path.join(dir,'code/scenes/tide_gate/bent.py'))),r.source['bent.py']);
    }
    const here=r.parts.incident;
    assert.equal(here.mode,mode);assert.equal(here.excluded,mode!=='native');assert.equal(here.newLights,0);
    for(const [k,v] of Object.entries(ref.parts.incident))if(!['mode','excluded'].includes(k))
      assert.deepEqual(here[k],v,k);
    const sha=digest(fs.readFileSync(path.join(dir,tag+'.json')));
    captures.push({folder:path.basename(dir),tag,name,sha,png:r.files[tag+'.png'],raw:r.files[tag+'-Natural.exr']});
    frames.push({...plate,linear:data,local:Float32Array.from(plate.pixels,(x,i)=>x-data[i])});
  }
  const earlier=JSON.parse(fs.readFileSync(path.join(root,'lightmap-1',prefix+'-return.json')));
  const {rows}=mask(ref);
  rows.push({name:'Patch',indices:Array.from({length:64*28},(_,i)=>(120+Math.floor(i/64))*896+256+i%64)});
  const comparison=rows.map(({name,indices},j)=>{
    const reading={n:indices.length,name,states:{}};
    for(const f of frames.keys()){
      const values={};
      for(const field of ['pixels','display','linear','local']){
        const a=indices.map(i=>frames[f][field][i]);
        values[field]=sum(a)/a.length;
      }
      reading.states[names[f]]=values;
      if(j<5&&f<3){
        const prev=earlier.measured[j];
        assert.equal(prev.name,name);
        assert.equal(prev.n,indices.length);
        for(const k of ['pixels','display'])assert.equal(prev.channels[k][names[f]].mean,values[k]);
      }
    }
    reading.pairs={};
    for(const [a,b] of [[0,1],[1,2],[0,2],[0,3],[3,4]]){
      const metric={};
      for(const k of ['pixels','display','linear','local']){
        const d=indices.map(i=>frames[b][k][i]-frames[a][k][i]);
        metric[k]={delta:stats(d).mean,absolute:stats(d.map(Math.abs)).mean};
      }
      reading.pairs[names[a]+'-'+names[b]]=metric;
    }
    return reading;
  });
  const result={camera:ref.camera,size:ref.size,device:ref.device,slots:ref.parts.incident.receivers,seed:ref.seed,
    samples:ref.samples,captures,comparison};
  fs.writeFileSync(path.join(root,'lightmap-2','bent.json'),JSON.stringify(result,null,2)+'\n');
  console.log('Mean Y ·',...names,'  |  display changes · exclude / map / bend / bend exclude (mean abs)');
  for(const r of comparison){
    const show=k=>r.pairs[k].display;
    console.log(r.name,r.n,...names.map(k=>r.states[k].pixels.toFixed(6)),' | ',
       ...['native-blocked','blocked-mapped','native-bent','bent-cut'].map(k=>show(k).delta.toFixed(3)),show('bent-cut').absolute.toFixed(3));
  }
  return result;
}
module.exports={run};
if(require.main===module)run(process.argv[2]).catch(e=>{console.error(e);process.exitCode=1;});
