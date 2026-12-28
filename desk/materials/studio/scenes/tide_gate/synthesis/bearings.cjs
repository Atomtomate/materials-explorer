'use strict';
// node scenes/tide_gate/synthesis/bearings.cjs "$joint"
// No renderer. Check only within the sunbed-2 sweep, with one cross-series hash.
const path=require('node:path');
const assert=require('node:assert/strict');
const {load}=require('../bench/direct.cjs');
const {round}=require('./groups.cjs');
const directions=['2250-820','2100-820','2175-635','2200-635','2100-680','1850-560'];
const margins=[0,.026,.052,.078,.104];
const W=512,H=640,N=W*H;
function measure(grid,rec,j){
  const level=rec.levels[j],q=rec.medium,base=j*N*7;
  const [start,end]=q.ends[j],[front,depth]=q.stairs[j],back=q.back[j];
  assert.equal(depth,level.depth);
  const sine=Math.sin(rec.natural.elevation*Math.PI/180);
  const weights=rec.natural.colour.map((v,i)=>v*[.2126,.7152,.0722][i]*sine*rec.natural.energy);
  const y0=weights.reduce((a,b)=>a+b);
  assert(Math.abs(y0-rec.verticalIrradianceY)<1e-8);
  const bins=margins.map(margin=>({margin,n:0,dark:0,y:0,open:0,air:0,wet:0}));
  for(let i=0;i<N;i++){
    const x=.72+rec.pitch*((i%W)+.5);
    const u=2.28+rec.pitch*(Math.floor(i/W)+.5)-q.skew*(x-.9);
    const d=Math.min(x-start,end-x,u-front,back-u);
    if(!(d>0))continue;
    const k=base+i;
    const open=grid[k],air=grid[k+2*N],wet=grid[k+3*N];
    const y=grid[k+4*N]*weights[0]+grid[k+5*N]*weights[1]+grid[k+6*N]*weights[2];
    assert(open>=air&&air>=wet&&wet*y0+1e-7>=y&&y>=0);
    for(const bin of bins){
      if(d<=bin.margin)break;
      bin.n++;bin.y+=y;bin.open+=open;bin.air+=air;bin.wet+=wet;
      if(y<.001*y0)bin.dark++;
    }
  }
  const data=bins.map(({margin,n,y,dark,open,air,wet})=>
    ({margin,n,mean:y/n,dark:dark/n,open:open/n,air:air/n,wet:wet/n}));
  const main=data[2];
  assert.equal(main.n,level.cells);
  assert(Math.abs(main.mean-level.irradianceY)<1e-7);
  assert(Math.abs(main.dark-level.pBelowThousandth)<1e-7);
  for(const [ours,theirs] of [['open','unobstructed'],['air','sky'],['wet','stone']])
    assert(Math.abs(main[ours]-level.means[theirs])<1e-7);
  return data;
}
function inspect(joint,repeats=[]){
  const check=repeats.length>0;
  const chosen=check?repeats:directions;
  assert(chosen.every(n=>directions.includes(n)));
  assert.equal(new Set(chosen).size,chosen.length);
  const results=[];
  let base;
  for(const direction of chosen){
    const folder=path.join(joint,'sunbed-2');
    const original='dawn-quiet-2-609-13-'+direction;
    const file=check?'dawn-quiet-4-907-13-'+direction:original;
    const {rec,grid,raw,meta}=load(path.join(joint,'sunbed-2'),file);
    assert.deepEqual(direction.split('-').map(x=>Number(x)/100),[rec.natural.azimuth,rec.natural.elevation]);
    if(!base){
      base=rec;
      if(!check)assert.equal(raw,require('./incident.json').dawnCheck.raw);
    }
    if(check){
      const other=load(folder,original);
      const ref=require('./bearings.json').results.find(row=>row.file===original);
      assert.equal(ref.raw,other.raw);assert.equal(ref.meta,other.meta);
      for(const field of ['medium','evidence','profile','source','fit','fittings','craft',
        'pitch','offset','harmonics','coefficients','bands','empty','hour','version','natural'])
        assert.deepEqual(rec[field],other.rec[field],field);
      if(direction==='2250-820')assert.equal(raw,require('./incident.json').dawn.raw);
    }
    for(const k of ['medium','evidence','profile','source','fit','fittings','craft','seed','sub',
        'pitch','offset','harmonics','coefficients','bands','empty','hour','version'])assert.deepEqual(rec[k],base[k],k);
    for(const k of ['angle','energy','colour','source','environment'])assert.deepEqual(rec.natural[k],base.natural[k],k);
    assert.equal(rec.seed,check?907:609);assert.equal(rec.sub,check?4:2);assert.equal(rec.pitch,.00875);
    assert.equal(rec.offset,.013);
    assert.equal(rec.air.back+rec.water.back+rec.water.hidden+rec.water.ambiguous,0);
    if(!check)assert.equal(rec.air.ambiguous,0);
    assert(rec.air.ambiguous<Math.max(2,rec.air.rays*.00001));
    assert.equal(rec.checks.water.disagree+rec.checks.air.disagree,0);
    const third=measure(grid,rec,2),fourth=measure(grid,rec,3);
    const ratio=fourth.map((d,i)=>d.mean/third[i].mean);
    results.push({file,raw,meta,azimuth:rec.natural.azimuth,elevation:rec.natural.elevation,
      third:third[2],fourth:fourth[2],ratio});
    if(check){
      // crest.clear treats unresolved air rays as fully blocked. Bound the total
      // omitted contribution by depositing all of it on either interior.
      // photons.refract and sunbed.integrate cancel the vertical component c.
      const slope=rec.harmonics.reduce((v,[a,x,y])=>v+Math.abs(a)*Math.hypot(x,y),0);
      assert(Math.abs(slope-rec.envelope.slope)<1e-8);
      const norm=Math.sin(rec.natural.elevation*Math.PI/180)*(1+Math.cos(rec.natural.angle*Math.PI/360))/2;
      const maxPower=rec.air.ambiguous*rec.verticalIrradianceY*Math.hypot(1,slope)/(norm*rec.sub**2);
      const delta=maxPower/Math.min(third[2].n,fourth[2].n);
      results.at(-1).horizon={rays:rec.air.rays,blockedUnresolved:rec.air.ambiguous,
        upperDeltaY:Math.ceil(delta*1e8)/1e8};
    }
  }
  return JSON.parse(JSON.stringify({margins,results},(_,v)=>typeof v==='number'?round(v):v));
}
if(require.main===module)console.log(JSON.stringify(inspect(process.argv[2],process.argv.slice(3)),null,2));
module.exports={inspect};
