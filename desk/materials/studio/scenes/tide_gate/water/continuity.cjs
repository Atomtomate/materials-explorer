'use strict';
// A separate spatial check across the same daylight and dawn interval for both
// geometries. Use the same three-pixel strips as the primary meters.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const {projection}=require('./assembly.cjs');
const {project}=require('./turn_meter.cjs');
const hash=p=>require('node:crypto').createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const folder=path.join(__dirname,'assembly','aligned');
const root=path.resolve(process.argv[2]||'D:/Constellate-render-cache/TideGate/water/aligned');
const ratio=(a,b)=>(a-b)/(a+b);
const round=(_,v)=>typeof v==='number'?Number(v.toPrecision(6)):v;

async function meter(tag) {
  const file=ext=>path.join(root,tag+ext);
  const rec=JSON.parse(fs.readFileSync(file('.json'),'utf8'));
  const [x0,y0,r,b]=rec.clip,w=r-x0;
  assert.equal(hash(file('.png')),rec.files[tag+'.png']);
  const buf=await sharp(file('.png')).removeAlpha().toColourspace('srgb').raw().toBuffer();
  const v=rec.variant,turn=v.mode==='turned',fromShoal=projection(rec);
  const rows=v.stairs.map(([,d],j)=>{
    function at(u,key){
      const offset=key==='slab'?.52:key==='tile'?.123:.003;
      const depth=key==='slab'?d:key==='tile'?d-.008:(d+v.depthBelow[j])/2;
      const pos=x=>turn?project(rec,j,x,offset,depth):fromShoal(j,x,offset,key==='tile');
      let [lo,hi]=turn?v.ends[j]:[.9,5];
      assert(pos(lo)[0]<=u&&pos(hi)[0]>=u,tag+' outside run '+j+' '+u);
      for(let i=0;i<32;i++){
        const mid=(lo+hi)/2;
        if(pos(mid)[0]<u)lo=mid;else hi=mid;
      }
      const y=Math.floor(pos(lo)[1]);
      assert(y>y0&&y<b-1,tag+' outside gate '+j+' '+u+' '+y);
      let total=0;
      for(let l=-1;l<=1;l++){
        const k=3*((y+l-y0)*w+u-x0);
        total+=.2126*buf[k]+.7152*buf[k+1]+.0722*buf[k+2];
      }
      return total/3;
    }
    const block=(left,n,key)=>Array.from({length:n},(_,i)=>at(left+i,key)).reduce((a,b)=>a+b)/n;
    function variation(key){
      const strips=Array.from({length:7},(_,i)=>{
        const x=808+i*18;
        return ratio(block(x,18,'slab'),block(x,18,key));
      });
      const order=[...strips].sort((a,b)=>a-b);
      return {strips,median:order[3],positive:strips.filter(x=>x>0).length,
        above05:strips.filter(x=>x>.05).length};
    }
    return {depth:d,tile:variation('tile'),riser:turn?variation('riser'):undefined};
  });
  return {png:rec.files[tag+'.png'],rows};
}

async function main(){
  const requested=process.argv.slice(3).filter(a=>!a.startsWith('--'));
  const tags=['day-both','day-turned','dawn-both','dawn-turned'];
  const result={x0:808,columns:18,blocks:7};
  for(const tag of (requested.length?requested:tags)){
    const row=await meter(tag);
    result[tag]=row;
    console.log(tag,JSON.stringify(row.rows.map(r=>[r.tile.positive,r.tile.above05,r.tile.median,
      r.riser?.positive,r.riser?.above05,r.riser?.median]),round));
  }
  if(process.argv.includes('--save')){
    assert.equal(requested.length,0);
    fs.writeFileSync(path.join(folder,'continuity.json'),JSON.stringify(result,round,2)+'\n');
  }
}
main().catch(e=>{console.error(e);process.exitCode=1;});
