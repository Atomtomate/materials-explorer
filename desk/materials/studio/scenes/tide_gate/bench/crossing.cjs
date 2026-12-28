'use strict';
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {digest}=require('./layers.cjs');
const {load,stats,masks}=require('./mosaic.cjs');
const {opens}=require('./landing.cjs');
const {measure}=require('./glitter.cjs');
const same=(a,b,keys)=>{for(const k of keys)assert.deepEqual(a[k],b[k],k);};
const skip=(a,...keys)=>Object.fromEntries(Object.entries(a).filter(([k])=>!keys.includes(k)));

function match(a,b){
  same(a,b,['mood','size','camera','view','seed','samples','natural','lights','device','version','volumeBounces',
    'exposure','clampIndirect','lightgroups','objects','faces','vertices','fit','fittings','craft']);
  assert.deepEqual([a.size,a.samples,a.seed,a.view],[[1024,576],40,1827,'inlet']);
  assert.deepEqual(skip(a.source,'bent.py'),b.source);
  assert.deepEqual(skip(a.parts,'bent','focusing','water'),skip(b.parts,'focusing','water'));
  const [u,v]=[a.parts,b.parts];
  assert.deepEqual(skip(u.water,'shadowApproximation'),skip(v.water,'shadowApproximation'));
  assert(u.bent.refractiveCaustics&&!u.water.shadowApproximation&&v.water.shadowApproximation);
  assert.deepEqual([u.focusing.mode,v.focusing.mode],['ripple','chord']);
  same(u.focusing,v.focusing,['harmonics','key','layout','skew','spectrum','stairs','baseShadow']);
  assert.equal(u.focusing.spectrum,'quiet');
  assert.equal(u.causeway.profile,'arc');
}
function sample(frame,indices){
  const rgb=[0,1,2].map(c=>stats(indices.map(i=>frame.codes[3*i+c])).mean);
  const fields={};
  for(const key of ['pixels','display','day','bulb','boat'])fields[key]=stats(indices.map(i=>frame[key][i]));
  return {...fields,rgb,bright:indices.filter(i=>frame.display[i]>=248).length};
}
function runs(indices,w=1024){
  const r=[];
  for(const i of indices){
    const l=r.at(-1),x=i%w,y=Math.floor(i/w);
    if(l&&l[1]===y&&l[0]+l[2]===x)l[2]++;
    else r.push([x,y,1]);
  }
  return r;
}
function region(rect){
  const [x0,y0,x1,y1]=rect,out=[];
  for(let y=y0;y<y1;y++)for(let x=x0;x<x1;x++)out.push(y*1024+x);
  return out;
}
const boxes={
  berth:[922,375,966,397],
  glints:[922,387,966,400],
  sail:[574,390,681,435],
  channel:[431,391,713,446],
  guard:[910,424,973,449],
  near:[930,311,960,329],
  dark:[172,476,271,527]
};
async function run(root,times){
  const dir=path.join(root,'model-13');
  for(const time of times){
    const ids=[time,time+'-chord'];
    const frames=[];
    for(const id of ids){
      const f=await load(dir,id);
      f.day=opens(dir,id,f.rec,'Natural');
      f.bulb=opens(dir,id,f.rec,'Buoys');
      f.boat=opens(dir,id,f.rec,'Cabin');
      frames.push(f);
    }
    const [a,b]=frames;
    match(a.rec,b.rec);
    const {rows}=masks(a.rec);
    assert.deepEqual(rows.slice(0,4).map(r=>r.indices.length),[946,2428,2532,3308]);
    const spots=Object.entries(boxes).map(([name,bounds])=>({name,indices:region(bounds)}));
    const groups=[...rows,...spots].map(({name,depth,indices})=>{
      const delta=indices.map(i=>b.display[i]-a.display[i]);
      const natural=indices.map(i=>b.day[i]-a.day[i]);
      return {name,depth,n:indices.length,ring:runs(indices),a:sample(a,indices),b:sample(b,indices),
        difference:stats(delta),mae:stats(delta.map(Math.abs)),natural:stats(natural)};
    });
    const data={ids,groups,time,boxes,sky:frames.map(f=>measure(f,1024)),
      receipts:ids.map(id=>digest(fs.readFileSync(path.join(dir,id+'.json'))))};
    const fmt=v=>Math.round(v*1000)/1000;
    for(const row of groups){
      const {name,a,b}=row;
      console.log(time,name,...[a.display.mean,b.display.mean,row.mae.mean,a.day.mean,b.day.mean,
        a.bulb.mean,b.bulb.mean,a.boat.mean,b.boat.mean].map(fmt));
    }
    fs.writeFileSync(path.join(dir,time+'-crossing.json'),JSON.stringify(data)+'\n');
  }
}
function compare(root,time){
  const folder='model-13',dir=path.join(root,folder);
  const proof=JSON.parse(fs.readFileSync(path.join(dir,time+'-crossing.json')));
  const rec=proof.ids.map((k,i)=>{
    const data=fs.readFileSync(path.join(dir,k+'.json'));
    assert.equal(digest(data),proof.receipts[i]);
    const q=JSON.parse(data);
    for(const f of [k+'.exr',k+'.png',k+'-Natural.exr',k+'-Buoys.exr',k+'-Cabin.exr']){
      assert.equal(digest(fs.readFileSync(path.join(dir,f))),q.files[f]);
    }
    return q;
  });
  assert.equal(rec[0].mood,time);
  match(...rec);
  const {groups:r}=proof;
  assert.deepEqual(proof.boxes,boxes);
  assert.deepEqual(r.slice(0,5).map(x=>x.depth),[.14,.35,.61,.93,null]);
  const lookup=n=>r.find(x=>x.name===n);
  const points=r.slice(0,4);
  const sites=[{key:'flight',label:'Stairs',name:'Four projected tread centres',
    shapes:points.map(p=>({runs:p.ring})),
    explain:'Identical masks in both views use the flat mean surface. The actual waves send the eye to slightly different locations.'},
    {key:'open',label:'Channel',name:'A patch beyond the steps',shapes:[{runs:r[4].ring}],
      explain:'An increase here also affects water beyond the projected treads. The focused light on the stone cannot explain the entire change.'},
    {key:'berth',label:'Berth',name:'Between the buoy and landing',shapes:[{rect:boxes.berth}],
      explain:'Moving the marker puts a visible strip of water between the blue hull and dry treads. The Buoys reading includes every emitter on this circuit.'}];
  const columns=['a','b'].map(id=>[...r.slice(0,5).map(p=>p[id].display.mean.toFixed(2)),
    ...r.slice(0,5).map(p=>p[id].day.mean.toFixed(4)),
    points.reduce((n,p)=>n+p[id].bright,0).toLocaleString('en-US'),
    lookup('berth')[id].bulb.mean.toFixed(5),lookup('dark')[id].display.mean.toFixed(3)]);
  const [hour,title,result]={
    dawn:['Dawn','Can a short path quiet the solar streak?',
      'The two methods leave the same 111 near-white samples on the flight. The shortcut adds five to seven levels across the four centres and almost five over open water. I prefer the darker inlet.'],
    day:['Day','When does the channel turn pale?',
      'The shortcut adds about 18 levels on the top course and 11 over a patch beyond the steps. Some of that extra light falls well outside the focus map. I prefer the richer blue in the first version.'],
    night:['Night','Do the two lamps look the same through the water?',
      'The amber return below the closest buoy survives in both prints. The shortcut lightens the top two courses by eight levels. The ledges look less distinct against the lighter water.']
  }[time];
  return {tag:time==='day'?'crossing':'crossing-'+time,study:'water',notes:'MANIFOLD.md',secondary:true,
    series:'Thirteenth harbour · '+hour,folder,controls:proof.ids,labels:['Refracting surface','Short shadow + focus'],
    title,short:hour+' shadows',matches:[['Water surface','0','1']],sites,result,
    caption:'Compare the original glass surface with a straight shadow path, shortened optical distance and a redistributed pattern of direct light on the stairs.',
    held:'Both use the same five swells and 21 fine waves over the landing, a second patch of rougher water out in the channel, the same lights, 40 samples and seed 1827.',
    look:'Check the pale water below the foil boat as well as the submerged steps. Then look for the small reflection in the new mooring gap.',
    limit:'Both paths are estimates. One includes the renderer’s glossy filter and indirect clamp. The other changes several parts of the shadow calculation at once. The sample masks predict a mean view through moving water.',
    next:'Check wave shelter and the brightness of reflected sky separately. Keep the two shadow treatments as controls.',
    readings:{title:'Four depths and an open patch',columns,
      rows:['14 cm','35 cm','61 cm','93 cm','Open water','14 cm · Natural','35 cm · Natural','61 cm · Natural',
        '93 cm · Natural','Open · Natural','Near-white on flight','Buoys · water gap','Locker · display'],
      note:'First five and last are 0–255 display means. Natural and Buoys use raw linear light. Near-white counts display lightness of at least 248 across 9,214 sampled centres.'}};
}
module.exports={match,run,runs,region,boxes,compare};
if(require.main===module)run(process.argv[2],process.argv.slice(3)).catch(e=>{console.error(e);process.exitCode=1;});
