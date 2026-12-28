'use strict';
// node scenes/tide_gate/air/reach/eyelet.cjs CACHE/shore [--save | --replay]
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const {load}=require('./meter.cjs');
const hash=p=>createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const read=f=>JSON.parse(fs.readFileSync(f,'utf8'));
const mean=a=>a.reduce((s,n)=>s+n)/a.length;
const median=a=>{const b=a.slice().sort((x,y)=>x-y);return (b[(b.length-1)>>1]+b[b.length>>1])/2;};
const round=(_,v)=>typeof v==='number'?+v.toPrecision(8):v;

function classify(p){
  if(p.front && p.samples===16)return 'metal';
  if(!p.front && p.samples===0)return 'background';
  return 'mixed';
}
function bands(study,name){
  const pixels=study.pixels.filter(p=>!name||classify(p)===name);
  const mask=field=>pixels.map(p=>p[field]);
  const out={n:pixels.length};
  for(const field of ['D','E','F']){
    const series=mask(field);
    const delta=series.map((v,i)=>v-pixels[i].D);
    out[field]={mean:mean(series),median:median(series),signed:mean(delta),
        absolute:mean(delta.map(Math.abs)),medianAbsolute:median(delta.map(Math.abs))};
  }
  return out;
}

function readCap(dir,save,replay){
  assert(!(save&&replay),'Only the exact receipt set can replace the archive');
  const study=read(path.join(dir,'eyelet.json'));
  for(const [k,h] of Object.entries(study.inputs))
    assert.equal(hash(path.join(__dirname,k)),h);
  const name='day-wind-bank-off-1827-24';
  const receipts=study.receipts={};
  study.meter=hash(__filename);
  for(const label of ['D','E','F']){
    const f=load(path.join(dir,label),name);
    const shot=read(path.join(__dirname,'shore',label==='D'?'F':label,'metrics.json')).sets[1827][label];
    if(!replay)assert.equal(f.meta.receipt,shot.meta.receipt);
    for(const k of ['mood','seed','samples','rect','ev','volumeBounces','lights',
                    'neighbours','device','version','gate','indirectClamp','variant','banks'])
      assert.deepEqual(f.meta[k],shot.meta[k],k);
    assert.deepEqual(f.meta.device,study.device);
    assert.equal(f.meta.version,study.version);
    receipts[label]=f.meta.receipt;
    for(const p of study.pixels)p[label]=f.signal[(p.y-f.top)*f.w+p.x-f.left];
  }
  study.results={all:bands(study)};
  for(const [k,n] of Object.entries(study.count)){
    study.results[k]=bands(study,k);
    assert.equal(study.results[k].n,n);
  }
  console.table(Object.fromEntries(Object.entries(study.results).map(([k,row])=>
    [k,{n:row.n,...row.F}])));
  if(save)fs.writeFileSync(path.join(__dirname,'shore','eyelet.json'),JSON.stringify(study,round,2)+'\n');
}
if(require.main===module)readCap(process.argv[2],process.argv.includes('--save'),process.argv.includes('--replay'));
module.exports={bands};
