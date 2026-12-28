'use strict';
// node scenes/tide_gate/synthesis/dilution.cjs PATH_TO_MANIFOLD_8
// Compare two densities within each colour channel. Do not mix seeds or light positions.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {digest,planes}=require('../bench/layers.cjs');
const mean=x=>x.reduce((s,n)=>s+n,0)/x.length;
const mae=(x,y)=>mean(x.map((v,k)=>Math.abs(v-y[k])));

// Solve for the direction in air by matching the total horizontal distance.
// This is independent of the interface position solve in the study's meter.
function distances(horizontal,d,h,index){
  let lo=0,hi=Math.atan2(horizontal,h);
  for(let i=0;i<48;i++){
    const angle=(lo+hi)/2,water=Math.asin(Math.sin(angle)/index);
    if(h*Math.tan(angle)+d*Math.tan(water)<horizontal)lo=angle;else hi=angle;
  }
  const theta=(lo+hi)/2,phi=Math.asin(Math.sin(theta)/index);
  return [h/Math.cos(theta),d/Math.cos(phi)];
}
function inspect(root){
  const code=digest(fs.readFileSync(path.resolve(__dirname,'../bench/manifold.py')));
  const proof=JSON.parse(fs.readFileSync(path.join(root,'report.json')));
  assert.equal(code,proof.code);
  const runs=[];
  for(const [samples,seed] of [[24,1827],[37,917]])for(const radius of [6,12,24]){
    const folder=path.join(root,'r'+radius);
    const control=proof.finite.find(r=>r.d===radius&&r.seed===seed);
    assert.equal(control.spp,samples);
    const read=kind=>{
      const tag=[kind,7500,samples,seed].join('-');
      const bytes=fs.readFileSync(path.join(folder,tag+'.json')),f=JSON.parse(bytes);
      assert.equal(digest(bytes),control.results[kind].sha);
      assert.equal(f.runner,code);
      assert.deepEqual([f.mode,f.device.backend,f.size,f.samples,f.seed,f.distance,f.degrees,f.mnee,f.eyeInAir],
        [kind,'CPU',[192,64],samples,seed,radius,75,true,true]);
      return [f,planes(folder,tag,f),digest(bytes)];
    };
    const [a,strong,one]=read('absorbing'),[b,dilute,two]=read('thin');
    for(const k of Object.keys(a))if(!['tag','mode','files','coefficient'].includes(k))
      assert.deepEqual(a[k],b[k],k);
    const [sx,sy,sz]=a.location;
    const delta=a.coefficient.map((v,c)=>{
      assert(Math.abs(.04*v-b.coefficient[c])<1e-10);
      return v-b.coefficient[c];
    });
    const cards=a.rows.map(({depth,eyePath},j)=>{
      assert.equal(depth,eyePath);
      const air=[],water=[],values=[[],[],[]];
      for(let y=16;y<48;y++)for(let x=48*j+12;x<48*j+36;x++){
        const d=Math.hypot(sx-(x+.5-96)/48,sy-(32-y-.5)/48);
        const [upper,lower]=distances(d,depth,sz,a.ior);
        air.push(upper);water.push(lower);
        const k=y*192+x;
        for(let c=0;c<3;c++){
          const ratio=strong[c][k]/dilute[c][k];
          assert(ratio>0&&ratio<1);
          values[c].push(-Math.log(ratio)/delta[c]-eyePath);
        }
      }
      assert.equal(air.length,768);
      const test=control.results.absorbing.patches[j];
      assert(Math.abs(mean(air)-test.air)<1e-9&&Math.abs(mean(water)-test.water)<1e-9);
      return {depth,air:mean(air),water:mean(water),channels:values.map(v=>({
        length:mean(v),errorAir:mae(v,air),errorWater:mae(v,water)}))};
    });
    runs.push({samples,seed,radius,receipts:[one,two],cards});
  }
  return {code,runs};
}
// For the three CUDA repeats only the undiluted control exists.
// Check all three ratios against the two-density result and the equivalent CPU image.
function graphics(root,control){
  const list=JSON.parse(fs.readFileSync(path.join(root,'graphics.json')));
  const ratios=[[0,2],[0,1],[1,2]];
  const rows=list.map(({d,gpu,cpu})=>{
    const tag='absorbing-'+(d?'7500':'820')+'-24-1827';
    const load=(folder,hash,backend)=>{
      const dir=path.join(root,folder),file=fs.readFileSync(path.join(dir,tag+'.json')),f=JSON.parse(file);
      assert.equal(digest(file),hash);assert.equal(f.runner,control.code);
      const {files,device,...rest}=f;
      assert.equal(device.backend,backend);
      return [rest,planes(dir,tag,f)];
    };
    const [a,p]=load('cuda'+d,gpu.sha,'CUDA'),[r,q]=load(d?'r'+d:'',cpu,'CPU');
    assert.deepEqual(a,r);
    const cards=a.rows.map(({depth},j)=>{
      const bins=ratios.map(()=>[[],[]]);
      let zeros=0;
      for(let y=16;y<48;y++)for(let x=48*j+12;x<48*j+36;x++){
        const i=192*y+x;
        if(!d){
          assert([p,q].every(ch=>ch.every(a=>a[i]===0)));
          zeros++;continue;
        }
        for(const [k,[c,n]] of ratios.entries())for(const [m,s] of [q,p].entries()){
          const L=-Math.log(s[c][i]/s[n][i])/(a.coefficient[c]-a.coefficient[n])-depth;
          assert(Number.isFinite(L));
          bins[k][m].push(L);
        }
      }
      if(!d)return {depth,zeros};
      const card=control.runs.find(f=>f.seed===1827&&f.radius===d).cards[j];
      assert.equal(card.depth,depth);
      return {depth,air:card.air,ratios:bins.map(([u,w])=>({cpu:mean(u),gpu:mean(w)}))};
    });
    return {d,cpu,gpu:gpu.sha,cards};
  });
  return {ratios,rows};
}
module.exports={inspect,distances,graphics};
if(require.main===module){
  const root=process.argv[2],data=inspect(root);
  console.log(JSON.stringify(process.argv.includes('--graphics')?graphics(root,data):data,null,2));
}
