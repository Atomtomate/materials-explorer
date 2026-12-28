'use strict';
// A spectral ratio cancels distance falloff, albedo, exposure and a grey interface.
// In a physically consistent model, extinction depends only on distance in the medium.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {digest,planes}=require('./layers.cjs');
const {stats}=require('./mosaic.cjs');
const fits=(x,y,t)=>Math.abs(x-y)<t;
const channels=['Red','Green','Blue'];
const samples=[[24,1827],[37,917]];
const cases=['open','straight','clear','absorbing','openroof','split','outside','thin'];
const distances=[6,12,24];
const points=['clear','absorbing','thin','outside','split'];
const heights=[.14,.35,.61,.93];

function lengths(location,x,y,d,n){
  const [a,b,h]=location,L=Math.hypot(a-x,b-y);
  let lo=0,hi=L;
  for(let i=0;i<45;i++){
    const m=.5*(lo+hi),s=n*m/Math.hypot(m,d)-(L-m)/Math.hypot(L-m,h);
    if(s>0)hi=m;
    else lo=m;
  }
  const u=(lo+hi)*.5;
  return {water:Math.hypot(u,d),air:Math.hypot(L-u,h)};
}

function examine(dir,mode,angle,spp,seed,distance,code){
  const tag=[mode,angle*100,spp,seed].map(v=>typeof v==='string'?v:Math.round(v)).join('-');
  const bytes=fs.readFileSync(path.join(dir,tag+'.json')),q=JSON.parse(bytes);
  assert.equal(q.runner,code);
  assert.deepEqual([q.mode,q.distance,q.seed,q.samples,q.size,q.degrees,q.eyeInAir,q.subdivisions,
    q.diffuseBounces,q.volumeBounces,q.rough,q.diameter,q.ior],
    [mode,distance,seed,spp,[192,64],angle,true,39,1,5,0,.035,1.333]);
  assert.equal(q.mnee,!['open','straight'].includes(mode));
  assert.deepEqual(q.rows.map(r=>r.depth),heights);
  assert.equal(digest(fs.readFileSync(path.join(dir,tag+'.png'))),q.files[tag+'.png']);
  const rgb=planes(dir,tag,q);
  const patches=q.rows.map(({depth,eyePath,exact,eyeOnly},j)=>{
    const a=rgb.map(()=>[]),water=[],air=[],logs=[[],[]];
    let zeros=0;
    for(let i=48*j+12;i<48*j+36;i++)for(let row=16;row<48;row++){
      const index=row*192+i;
      const triplet=rgb.map((v,k)=>(a[k].push(v[index]),v[index]));
      assert(triplet.every(v=>Number.isFinite(v)&&v>=0));
      if(distance){
        const p=lengths(q.location,(i+.5-96)/48,(32-row-.5)/48,depth,q.ior);
        water.push(p.water);air.push(p.air);
      }
      if(triplet.every(v=>v===0)){zeros++;continue;}
      assert(triplet.every(v=>v>0));
      for(const [k,l] of [[0,2],[1,2]]){
        const d=-Math.log(triplet[k]/triplet[l])/(q.coefficient[k]-q.coefficient[l])-eyePath;
        logs[k].push(d);
      }
    }
    const intensity=a.map(stats);
    if(zeros)assert.equal(zeros,768);
    const path=(!zeros&&mode!=='clear'&&mode!=='open'&&mode!=='openroof')?stats(logs[0]):null;
    const green=path?stats(logs[1]):null;
    let residual=null,waterPath=null,airPath=null;
    if(distance){
      waterPath=stats(water).mean;airPath=stats(air).mean;
      if(path)residual=stats(air.map((d,i)=>Math.abs(d-logs[0][i])));
    }
    return {depth,eyePath,zeros,intensity,exact,eyeOnly,path,green,air:airPath,water:waterPath,vsAir:residual};
  });
  return {tag,sha:digest(bytes),png:q.files[tag+'.png'],device:q.device,version:q.version,
    coefficient:q.coefficient,transmission:q.transmittance,patches};
}

function run(root){
  const code=digest(fs.readFileSync(path.join(__dirname,'manifold.py')));
  const chart=[],finite=[];
  for(const angle of [8.2,37]){
    const results={};
    for(const mode of cases){
      const record=examine(root,mode,angle,24,1827,0,code);
      results[mode]=record;
      for(const p of record.patches){
        if(['open','straight'].includes(mode)){
          assert(p.intensity.every((c,k)=>fits(c.mean,p.exact[k],.00012)));
        }
        if(['clear','openroof'].includes(mode)){
          assert(p.intensity.every((c,k)=>fits(c.mean,p.exact[k]/(1.333**2),.0025)));
        }
        if(['thin','absorbing','split'].includes(mode))assert.equal(p.zeros,768);
        if(mode==='outside'){
          assert(p.path&&p.path.mean<.009&&p.path.mean>0);
        }
      }
    }
    chart.push({angle,results});
    console.log('Sun',angle,'open / straight / clear / absorbing / outside / thin',
      ['open','straight','clear','absorbing','outside','thin'].map(k=>+results[k].patches[3].intensity[0].mean.toFixed(5)));
  }
  for(const [spp,seed] of samples)for(const d of distances){
    const results={};
    for(const mode of points){
      const r=examine(path.join(root,'r'+d),mode,75,spp,seed,d,code);
      results[mode]=r;
      for(const p of r.patches){
        assert(p.water<=1.05&&p.water>=p.depth);
        if(mode==='split')assert.equal(p.zeros,768);
        if(mode==='clear')assert.equal(p.zeros,0);
        if(mode==='outside')assert(p.path&&fits(p.path.mean,.001,.0004));
        if(mode==='absorbing'||mode==='thin'){
          assert.equal(p.path.n,768);
          assert(p.vsAir.mean<.006);
          assert(fits(p.green.mean,p.path.mean,.00035));
        }
      }
    }
    finite.push({d,spp,seed,results});
    console.log('Lamp',d,seed,'effective lengths',results.absorbing.patches.map(p=>+p.path.mean.toFixed(5)));
  }
  const p=finite.flatMap(x=>[...x.results.absorbing.patches,...x.results.thin.patches]);
  const peak=Math.max(...p.map(x=>x.vsAir.mean)),p95=Math.max(...p.map(x=>x.vsAir.p95));
  const eye=chart.map(q=>q.results.outside.patches.map(x=>x.path.mean));
  const estimate=[0,1,2,3].map(j=>finite.map(x=>x.results.absorbing.patches[j].path.mean));
  const repeat=Math.max(...estimate.flatMap(row=>row.slice(0,3).map((v,i)=>Math.abs(v-row[i+3]))));
  console.log({peak,p95,repeat,eye});
  const result={chart,finite,code,channels,peak,p95,repeat};
  fs.writeFileSync(path.join(root,'report.json'),JSON.stringify(result,null,2)+'\n');
  return result;
}
function compare(root,finite){
  const folder='manifold-8',dir=path.join(root,folder);
  const proof=JSON.parse(fs.readFileSync(path.join(dir,'report.json')));
  const code=digest(fs.readFileSync(path.join(__dirname,'manifold.py')));
  assert.equal(code,proof.code);
  function checked(sub,r){
    const target=path.join(dir,sub,r.tag);
    assert.equal(digest(fs.readFileSync(target+'.json')),r.sha);
    assert.equal(digest(fs.readFileSync(target+'.png')),r.png);
    return [sub,r.tag].filter(Boolean).join('/');
  }
  const sources=[
    {title:'Shadow caustics · Blender manual',url:'https://docs.blender.org/manual/en/5.2/render/cycles/object_settings/object_data.html#caustics',
      use:'Which surfaces and paths are eligible. The documented limits include participating media and bump.'},
    {title:'Transmittance · Physically Based Rendering',url:'https://www.pbr-book.org/4ed/Volume_Scattering/Transmittance',
      use:'How measured extinction yields an effective path length in a uniform medium.'}
  ];
  const sites=heights.map((d,i)=>({key:'card'+(i+1),label:Math.round(d*100)+' cm',
    name:Math.round(d*100)+' cm · 768 pixels',shapes:[{rect:[48*i+12,16,48*i+36,48]}],
    explain:'All 24 × 32 samples come from inside this diffuse card. Raw red and blue travel together in a white beam.'}));
  const base={study:'water',notes:'MANIFOLD.md',secondary:true,folder,sites,sources,
    series:'Calibration · Flat water',held:'Four grey cards and an overhead orthographic eye. Water index 1.333. The camera, 24 samples, seed 1827 and a black environment stay fixed. These are small CPU references.',
    next:'Check a second implementation before generalising. Keep this method out of the harbour while the distance test fails.'};
  const legend=heights.map(h=>Math.round(h*100)+' cm');
  if(finite){
    const set=proof.finite.slice(0,3);
    const list=[[0,'absorbing'],[2,'absorbing'],[1,'absorbing'],[0,'thin'],[2,'thin'],[0,'outside']];
    const controls=list.map(([j,k])=>checked('r'+set[j].d,set[j].results[k]));
    const columns=list.map(([j,k])=>{
      const rows=set[j].results[k].patches;
      assert(rows.every(p=>p.path));
      return ['water','air','path'].flatMap(field=>rows.map(r=>(field==='path'?r.path.mean:r[field]).toFixed(4)));
    });
    assert(proof.repeat<.00002&&proof.peak<.00014);
    return {...base,tag:'manifold-lamp',title:'Which part of the ray lost red?',short:'Move the lamp',
      labels:['6 m','24 m','12 m','6 m · dilute','24 m · dilute','6 m · outer skin'],controls,
      matches:[['Distance','0','1'],['Halfway','0','2'],['Dilute','3','4'],['Boundary','0','5']],
      caption:'Move a white lamp away from the pool. Keep its nominal intensity at the centre fixed by increasing power with squared distance. Infer attenuation length from the red to blue ratio.',
      look:'The four cards get deeper from left to right. At fixed depth the underwater distance should barely change. Watch how the red disappears even when the lamp moves entirely through air.',
      result:'After subtracting the return trip to the eye, the colour loss tracks metres in air. For the shallow card the estimated length changes from 6.176 to 24.040 m. The trip through the liquid stays near 0.145 m.',
      limit:'This specific Cycles configuration uses manifold next event estimation with an absorbing medium. The result is a failed calibration. In the last control the absorption boundary is set 1 mm above the surface.',
      readings:{title:'Separate the two legs',rows:['Water','Air','Inferred'].flatMap(k=>legend.map(d=>k+' · '+d)),columns,
        note:'Metres. The water and air rows use geometric refraction to the centre of the lamp. The inferred rows use the two colour channels and exclude the eye leg. Dilute uses 4% of each absorption coefficient.'}};
  }
  const list=[[0,'clear'],[0,'absorbing'],[0,'thin'],[0,'outside'],[0,'straight'],[1,'clear'],[1,'absorbing'],[1,'outside'],[1,'straight']];
  const controls=list.map(([j,k])=>checked('',proof.chart[j].results[k]));
  const columns=list.map(([j,k])=>{
    const rows=proof.chart[j].results[k].patches;
    return [...rows.map(r=>r.intensity[0].mean.toFixed(5)),...rows.map(r=>r.exact[0].toFixed(5))];
  });
  return {...base,tag:'manifold',title:'Why did the cards go black?',short:'A failed caustic',
    labels:['Low sun · clear','Low sun · water','1 in 10,000','Outer skin','Straight','High sun · clear','High sun · water','High · outer skin','High · straight'],
    controls,matches:[['Absorption','0','1'],['Trace amount','0','2'],['Move boundary','1','3'],['High sun','5','6'],['Straight rays','4','8']],
    caption:'Enable absorption below a smooth, flat interface, dilute it ten thousand times, or move its top a millimetre. The two sun elevations are 8.2° and 37°.',
    look:'All four cards return light when the clear surface is present. If the water is absorbing, the shallow card should remain brighter than the deep one.',
    result:'With the sun at either height, adding absorption zeros all 3,072 sampled pixels. Even one ten-thousandth of the coefficient does this. A separate boundary 1 mm above the water restores the image but loses most of the expected inward attenuation.',
    limit:'In this test Cycles uses a method that omits volume transport in the caustic solve. The clear result also falls below the flat physical reference. The straight control removes refraction to test absorption independently.',
    readings:{title:'Raw red against a physical reference',rows:['Measured','Expected'].flatMap(k=>legend.map(d=>k+' · '+d)),columns,
      note:'One unit is the horizontal matte return in air. The refractive reference uses Fresnel power and the two physical distances. Straight uses a transparent roof and the geometrically longer path.'}};
}
function graphics(root){
  const summary=JSON.parse(fs.readFileSync(path.join(root,'report.json')));
  const records=[];
  const max=v=>Math.max(...v);
  for(const d of [6,24,0]){
    const gpu=examine(path.join(root,'cuda'+d),'absorbing',d?75:8.2,24,1827,d,summary.code);
    const cpu=d?summary.finite.find(r=>r.d===d&&r.seed===1827).results.absorbing:summary.chart[0].results.absorbing;
    assert.equal(gpu.device.backend,'CUDA');
    assert.equal(gpu.version,cpu.version);
    assert.deepEqual(gpu.coefficient,cpu.coefficient);
    if(!d){
      for(const row of gpu.patches)assert.equal(row.zeros,768);
      console.log('CUDA sun, four black cards');
      records.push({d,gpu,cpu:cpu.sha});
      continue;
    }
    const error=max(gpu.patches.map((r,j)=>Math.abs(r.path.mean-cpu.patches[j].path.mean)));
    const residual=max(gpu.patches.map(r=>r.vsAir.mean));
    assert(error<.00005&&residual<.0002);
    console.log('CUDA lamp',d,error,residual);
    records.push({d,gpu,cpu:cpu.sha,error,residual});
  }
  fs.writeFileSync(path.join(root,'graphics.json'),JSON.stringify(records,null,2)+'\n');
  return records;
}
module.exports={examine,run,lengths,compare,graphics};
if(require.main===module)(process.argv.includes('--gpu')?graphics:run)(process.argv[2]);
