'use strict';
// Four separate receivers. No straight Sun path is substituted for a reflected,
// refracted, or disjoint path through the ventilator.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {digest}=require('./layers.cjs');
const {load,verify,convergence}=require('./direct.cjs');
const {measure,register}=require('./glitter.cjs');
const {load:frame,masks}=require('./mosaic.cjs');
const {opens}=require('./landing.cjs');
const sum=a=>a.reduce((s,n)=>s+n,0);
const dot=(a,b)=>sum(a.map((p,i)=>p*b[i]));
const unit=a=>a.map(v=>v/Math.hypot(...a));
const near=(x,y,tol=1e-6)=>assert.ok(Number.isFinite(x+y)&&Math.abs(x-y)<tol,x+' != '+y);
function prepare(dir){
  const read=k=>JSON.parse(fs.readFileSync(path.join(dir,k+'.json')));
  const rings=read('radii'),pier=read('dawn');
  const hash=k=>digest(fs.readFileSync(path.join(dir,'code/scenes/tide_gate',k)));
  function source(data){
    for(const [k,h] of Object.entries(data.source)){
      assert.equal(h,hash(k),k);
      if(!k.startsWith('bench/'))assert.equal(pier.source[k],h,k);
    }
    for(const [name,h] of Object.entries(data.evidence||{}))assert.equal(hash('bench/'+name),h);
  }
  for(const [k,h] of Object.entries(rings.source))assert.equal(h,hash(k.split('.').at(-1)+'.py'));
  const {axis,centre,sourceCount}=rings.bore.info;
  assert.equal(sourceCount,0);
  assert.deepEqual(pier.parts.port.sight,rings.bore.info);
  assert.equal(rings.diameter,pier.natural.angle);
  assert.deepEqual(axis,pier.natural.direction);
  const d=centre.map((v,i)=>v-rings.observer[i]);
  near(dot(unit(d),axis),1);
  const radius=Math.hypot(...d)*Math.tan(rings.diameter*Math.PI/360);
  near(rings.bore.perimeter[0].radius,radius);
  for(const t of rings.bore.perimeter){
    if(t.radius<=.55)assert.equal(t.open,rings.samples);
    if(t.radius>=.56&&t.radius<=.85)assert.equal(t.open,0);
  }
  for(let i=0;i<5;i++){
    const a=rings.solid.states[i],b=rings.bore.states[i];
    assert.equal(a.glint,b.glint);
    assert.equal(b.eye,rings.samples);
  }
  assert.equal(rings.samples,2049);
  const samples={};
  for(const arm of ['solid','bore']){
    const sight=read(arm);
    source(sight);
    assert.equal(sight.samples,97);
    assert.deepEqual(sight.fit,Object.values(pier.fit));
    assert.deepEqual(sight.fittings,pier.fittings);
    assert.deepEqual(sight.craft,pier.craft.filter(k=>arm==='bore'||k!=='sight'));
    const row=az=>sight.rows.find(r=>r.azimuth===az&&r.elevation===8.2);
    const current=row(21),legacy=row(22.5);
    assert.equal(current.locker.equivalent,current.locker.sum/sight.samples);
    assert.deepEqual(current.clouds,{eye:0,glint:0,locker:0});
    const calc=(sub,seed)=>{
      const label='dawn-quiet-'+[sub,seed,13,2100,820].join('-');
      const data=load(path.join(dir,arm),label);
      const rec=data.rec;
      source(rec);
      assert.equal(rec.sub,sub);assert.equal(rec.seed,seed);assert.equal(rec.profile,'quiet');
      assert.equal(rec.offset,.013);assert.equal(rec.empty,false);assert.equal(rec.hour,'dawn');
      assert.deepEqual(rec.craft,sight.craft);
      const grid=verify(data,{...pier,craft:sight.craft});
      const Y0=6.35*Math.sin(8.2*Math.PI/180)*dot(rec.natural.colour,[.2126,.7152,.0722]);
      near(Y0,rec.verticalIrradianceY);
      const fraction=grid.tests.map(v=>v.means[4]);
      for(let j=0;j<4;j++)near(fraction[j]*Y0,rec.levels[j].irradianceY,2e-7);
      const n=sum(grid.tests.map(t=>t.count));
      const mean=Y0*sum(grid.tests.map((t,i)=>t.count*fraction[i]))/n;
      return {grid,raw:{label,fraction,Y0,mean,area:n*rec.pitch**2,ambiguous:rec.air.ambiguous,
        rays:rec.air.rays,sha:data.raw,metadata:data.meta}};
    };
    const first=calc(2,609),repeat=calc(4,907);
    const agree=convergence(first.grid,repeat.grid);
    assert(agree.every(a=>a.r>.94&&Math.abs(a.delta)<.002));
    samples[arm]={gate:rings[arm].states[0],current,legacy,
      first:first.raw,repeat:repeat.raw,agreement:agree};
    console.log(arm,first.raw.mean,repeat.raw.mean,Math.min(...agree.map(r=>r.r)));
  }
  assert.deepEqual(samples.bore.current.locker,samples.solid.current.locker);
  assert.equal(samples.bore.current.glint,samples.solid.current.glint);
  assert.equal(samples.bore.current.eye,1);
  for(const k of ['first','repeat']){
    const a=samples.solid[k],b=samples.bore[k];
    near(a.area,b.area);
    near(a.mean,b.mean,.0003);
    for(const [i,v] of a.fraction.entries())near(v,b.fraction[i],.001);
  }
  return {rings,samples,radius};
}
function sunMask(d){
  const {camera:[eye,look,lens],size:[w,h],natural}=d.rec;
  assert.deepEqual(eye,[0,-3.4,1.64]);assert.equal(lens,32);
  const forward=unit(look.map((v,i)=>v-eye[i]));
  const up=[0,-forward[2],forward[1]],u=[1,0,0],f=lens*w/36;
  const dir=unit(natural.direction);
  const cx=w/2+f*dot(dir,u)/dot(forward,dir),cy=h/2-f*dot(dir,up)/dot(forward,dir);
  const cap=Math.cos(natural.angle*Math.PI/360),inside=[],coords=[];
  for(let y=Math.floor(cy)-11;y<=cy+11;y++)for(let x=Math.floor(cx)-11;x<=cx+11;x++){
    const wx=x+.5-w/2,wy=h/2-y-.5;
    const ray=unit(forward.map((v,i)=>v*f+wx*u[i]+wy*up[i]));
    if(dot(ray,dir)>=cap){
      inside.push(y*w+x);coords.push([x,y]);
    }
  }
  const flux=sum(inside.map(i=>d.day[i]));
  return {cx,cy,disk:inside.length,white:inside.filter(i=>d.display[i]>=248).length,
    peak:Math.max(...inside.map(i=>d.day[i])),mean:flux/inside.length,flux,coords};
}
async function run(dir){
  const evidence=prepare(dir);
  const raw={};
  let reference;
  for(const [arm,tag] of [['bore','dawn'],['solid','dawn-plain']]){
    const d=await frame(dir,tag);
    const {rec}=d;
    if(!reference)reference=rec;
    for(const k of ['camera','size','view','mood','seed','samples','natural','fit','fittings','lights',
                    'version','device','volumeBounces','clampIndirect','exposure'])
      assert.deepEqual(rec[k],reference[k],k);
    assert.deepEqual(rec.craft,reference.craft.filter(k=>arm==='bore'||k!=='sight'));
    for(const k of ['water','focusing','gardens','air','sky','signal'])assert.deepEqual(rec.parts[k],reference.parts[k],k);
    for(const k of Object.keys(rec.source))assert.equal(rec.source[k],reference.source[k],k);
    assert.equal(rec.parts.focusing.mode,'chord');
    assert.equal(rec.parts.focusing.spectrum,'quiet');
    assert.deepEqual(rec.size,[1024,576]);
    const regions=masks(rec);
    d.day=opens(dir,tag,rec,'Natural');
    const glare=measure(d,1024),sun=sunMask(d),levels=register(d,regions.rows);
    raw[arm]={tag,glare,sun,levels,raw:rec.files[tag+'-Natural.exr'],png:rec.files[tag+'.png'],
      sha:digest(fs.readFileSync(path.join(dir,tag+'.json')))};
    console.log(tag,sun.cx,sun.cy,sun.disk,sun.white,sun.mean,sun.peak,sun.flux,
      glare.pixels,glare.wide,glare.tall,levels.map(t=>t.white));
  }
  assert.deepEqual(raw.solid.sun.coords,raw.bore.sun.coords);
  // The directly visible disc comes from the analytic world. Its centre
  // has an RGB multiplier of 43. Use the same print threshold as glitter.
  assert(raw.bore.sun.white>2*raw.solid.sun.white);
  assert(raw.bore.sun.flux>2*raw.solid.sun.flux);
  assert.equal(raw.bore.sun.white,raw.bore.sun.disk);
  const final={...evidence,raw};
  fs.writeFileSync(path.join(dir,'aperture.json'),JSON.stringify(final,null,2)+'\n');
  return final;
}
module.exports={prepare,run};
if(require.main===module){
  if(process.argv.includes('--geometry'))prepare(process.argv[2]);
  else run(process.argv[2]).catch(e=>{console.error(e);process.exitCode=1;});
}
