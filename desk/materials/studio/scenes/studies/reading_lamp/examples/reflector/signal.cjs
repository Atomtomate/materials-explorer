'use strict';
// Archive small, unscaled fragments of the separate Cycles passes.
// No rendering. Source PNGs come from sensor.py --images with the same AgX.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {hash}=require('./source.cjs');
const studio=path.resolve(__dirname,'../../../../..');
const sharp=require('node:module').createRequire(path.join(studio,'composer/package.json'))('sharp');
const folder=path.join(studio,'.work/study-reading_lamp/reflector');
const out=path.join(__dirname,'evidence','signal');
const [op,...names]=process.argv.slice(2);
assert([undefined,'--inspect','--publish'].includes(op));
sharp.concurrency(1);
const passes=['Noisy','Clean','Glow'];
const slots=key=>path.join(out,key+'.json');
const read=f=>JSON.parse(fs.readFileSync(f,'utf8'));
const round=v=>+v.toFixed(5);

function field(meta){
  const k=meta.factor/6;
  const [x,y]=meta.rect;
  assert(k===1||k===3);
  assert(meta.ev===1&&meta.view==='AgX'&&meta.look==='AgX - Medium High Contrast');
  return {left:k*(623-6*(x-1336)),top:k*(651-6*(y-266)),width:322*k,height:139*k};
}

function luma(data){
  const out=new Float64Array(data.length/3);
  for(let i=0;i<out.length;i++)
    out[i]=.2126*data[i*3]+.7152*data[i*3+1]+.0722*data[i*3+2];
  return out;
}

function hpf(a,w){
  let e=0,n=0;
  for(let i=w+1;i<a.length-w;i++)if(i%w>0&&i%w<w-1){
    e+=Math.abs(a[i]-(a[i-1]+a[i+1]+a[i-w]+a[i+w])*.25);
    n++;
  }
  return round(e/n);
}

const mae=(a,b)=>round(a.reduce((s,v,i)=>s+Math.abs(v-b[i]),0)/a.length);

function store(filename,bytes){
  if(fs.existsSync(filename))assert.equal(hash(fs.readFileSync(filename)),hash(bytes));
  else fs.writeFileSync(filename,bytes,{flag:'wx'});
}

async function crop(key){
  assert(/^[a-z0-9-]+-(part|flare)-[a-z]+$/.test(key));
  const meta=read(path.join(folder,'plates',key+'.json'));
  const box=field(meta);
  const seen={};
  const clips={};
  const source=path.join(folder,'plates',key+'.png');
  const bytes=fs.readFileSync(source);
  assert.equal(hash(bytes),meta.pngSHA256);
  const final=luma(await sharp(bytes).removeAlpha().extract(box).raw().toBuffer());
  for(const name of passes){
    const src=path.join(folder,'linear',key,name+'.exr');
    assert.equal(hash(fs.readFileSync(src)),meta.floatSHA256[name]);
    const file=path.join(folder,'signal',key,name+'.png');
    const picture=sharp(file).removeAlpha().extract(box);
    const raw=await picture.clone().raw().toBuffer();
    const archived=await picture.clone().webp({quality:97,effort:6,smartSubsample:true}).toBuffer();
    const a=seen[name]=luma(raw);
    assert.equal(a.length,box.width*box.height);
    const b=luma(await sharp(archived).removeAlpha().raw().toBuffer());
    const item=clips[name]={linear:meta.floatSHA256[name],rgb:hash(raw),webp:hash(archived),webpMAE:mae(a,b),
      structure:hpf(a,box.width)};
    if(op==='--publish')store(path.join(out,key+'-'+name.toLowerCase()+'.webp'),archived);
  }
  const metrics={denoising:mae(seen.Noisy,seen.Clean),bloom:mae(seen.Clean,seen.Glow),control:mae(seen.Glow,final)};
  assert(metrics.control<1);
  return {key,box,source:meta.pngSHA256,seed:meta.seed,samples:meta.samples,clips,metrics};
}

async function main(){
  if(op==='--publish')fs.mkdirSync(out,{recursive:true});
  if(!op)names.push(...fs.readdirSync(out).filter(p=>p.endsWith('.json')).map(p=>p.slice(0,-5)));
  assert(names.length);
  for(const key of names){
    const item=op?await crop(key):read(slots(key));
    assert.equal(item.key,key);
    if(op==='--publish')store(slots(key),JSON.stringify(item,null,2)+'\n');
    if(!op)for(const name of passes){
      const bytes=fs.readFileSync(path.join(out,key+'-'+name.toLowerCase()+'.webp'));
      assert.equal(hash(bytes),item.clips[name].webp);
      const {width,height}=await sharp(bytes).metadata();
      assert.equal(width,item.box.width);assert.equal(height,item.box.height);
    }
    console.log(key,item.samples,'spp, local difference',passes.map(k=>item.clips[k].structure),
       'mean absolute change',item.metrics);
  }
}
main().catch(e=>{console.error(e);process.exitCode=1;});
