'use strict';
// node scenes/tide_gate/synthesis/bevel.cjs
// Keep the two sides of each measured edge. Test weak centres, geometry and resampling.
const assert=require('node:assert/strict');
const path=require('node:path');
const {digest}=require('../signal/globe/frames.cjs');
const {distance}=require('../signal/edge/colour.cjs');
const {pixels}=require('../signal/edge/measure.cjs');
const {mask,held,frames,plates}=require('../signal/edge/readings.json');
const decode=x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4;
const encode=x=>x<=.0031308?12.92*x:1.055*x**(1/2.4)-.055;
const lowerMedian=values=>values.slice().sort((a,b)=>a-b)[Math.floor((values.length-1)/2)];
const mean=a=>a.reduce((s,n)=>s+n,0)/a.length;
const [left,top,right,bottom]=held.clip;
const width=right-left,height=bottom-top;
const xy=id=>[id%1024,Math.floor(id/1024)];
const controls=['base','cobalt','pale'];

function outline(scale,dx,dy,members) {
  const count=new Map(),edges=[];
  for(const id of mask.stone){
    const [x,y]=xy(id),i=1024*Math.floor((y-dy)/scale)+Math.floor((x-dx)/scale);
    count.set(i,1+(count.get(i)||0));
  }
  const inside=k=>(count.get(k)||0)>=members;
  for(const k of count.keys())if(inside(k))
    for(const n of [k+1,k-1,k+1024,k-1024])if(!inside(n))edges.push([k,n]);
  return edges;
}

function measured(edges,bytes,scale,dx,dy,linear){
  const blocks=new Map(),sites=new Map(),ok=[];
  let weak=0;
  function block(k) {
    if(!blocks.has(k)){
      const [x,y]=xy(k),v=[0,0,0];
      for(let j=0;j<scale;j++)for(let i=0;i<scale;i++){
        const col=scale*x+dx+i-left,row=scale*y+dy+j-top;
        assert(col>=0&&col<width&&row>=0&&row<height);
        for(let c=0;c<3;c++){
          const a=bytes[3*(width*row+col)+c];
          v[c]+=(linear?decode(a/255):a)/(scale*scale);
        }
      }
      blocks.set(k,linear?v.map(x=>255*encode(x)):v);
    }
    return blocks.get(k);
  }
  for(const [k,n] of edges){
    const u=block(k),v=block(n),delta=distance(u,v).delta;
    const rgb=Math.hypot(...u.map((x,i)=>x-v[i]));
    if(rgb<15)weak++;
    ok.push(delta);
    if(!sites.has(k))sites.set(k,[]);
    sites.get(k).push({rgb,delta});
  }
  const rows=[...sites.values()];
  return {crossings:ok.length,centres:rows.length,weak,any:rows.filter(a=>a.some(e=>e.rgb<15)).length,
    all:rows.filter(a=>a.every(e=>e.rgb<15)).length,edge:lowerMedian(ok),
    centre:lowerMedian(rows.map(a=>mean(a.map(e=>e.delta))))};
}

async function inspect(){
  const data={};
  for(const mood of ['day','day2','dawn','night']){
    const tag=t=>mood==='day2'?'day-'+t+'2':mood+'-'+t;
    const run=data[mood]={photos:{},native:{},half:[]},images={};
    for(const t of controls){
      const name='plates/'+tag(t)+'.webp',file=path.join(__dirname,'../signal/edge',name);
      assert.equal(digest(file),plates[name]);
      run.photos[t]=plates[name];
      images[t]=await pixels(file);
      assert.equal(images[t].length,width*height*3);
      const q=run.native[t]=measured(outline(1,0,0,1),images[t],1,0,0,false);
      const base=frames[tag(t)].display[1024].edge;
      assert.deepEqual([q.weak,q.edge],[base.weak[1],base.oklab.median]);
    }
    for(const members of [1,2,3,4])for(const linear of [false,true])for(const dx of [0,1])for(const dy of [0,1]){
      const row={members,linear,dx,dy},edges=outline(2,dx,dy,members);
      for(const t of controls){
        const q=row[t]=measured(edges,images[t],2,dx,dy,linear);
        if(members===2&&!linear&&mood.startsWith('day')){
          const trial=frames[tag(t)].display[512].origins.find(v=>v.dx===dx&&v.dy===dy);
          assert.deepEqual([q.edge,q.crossings,q.weak],[trial.ok,trial.n,trial.weak]);
        }
      }
      run.half.push(row);
    }
  }
  return data;
}
module.exports={inspect,decode,encode};
if(require.main===module)inspect().then(s=>console.log(JSON.stringify(s,null,2))).catch(e=>{console.error(e);process.exitCode=1;});
