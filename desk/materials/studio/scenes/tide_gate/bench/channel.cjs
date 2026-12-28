'use strict';
// A single foam reference per hour. This independent implementation uses
// the same masks and three horizontal taps as breakers/measure.cjs.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {digest}=require('./layers.cjs');
const {load}=require('./mosaic.cjs');
const {fixed}=require('./landing.cjs');
const read=(root,name)=>JSON.parse(fs.readFileSync(path.join(root,name+'.json')));
const boxes={lip:[412,214,482,235],fold:[430,251,481,284],join:[433,310,492,334],
  foot:[431,325,494,349],bank:[390,318,430,355],floor:[430,353,495,364],
  wake:[365,386,495,412],shaded:[390,261,405,295],gate:[670,177,708,205]};
function sample(p,[a,b,c,d]){
  const values=[];
  for(let y=b;y<d;y++)for(let x=a;x<c;x++)values.push(p[1024*y+x]);
  values.sort((a,b)=>a-b);
  return values[Math.floor((values.length-1)/2)];
}
function continuous(luma,min){
  let row=new Int16Array(1028),best=0;
  for(let y=214;y<320;y++){
    const prev=row;
    row=new Int16Array(1028);
    for(let i=y*1024+407;i<y*1024+500;i++){
      const x=i%1024;
      if((luma[i-1]+2*luma[i]+luma[i+1])<4*min)continue;
      row[x]=1+Math.max(prev[x+1],prev[x],prev[x-1],prev[x-2]);
      if(row[x]>best)best=row[x];
    }
  }
  return best;
}
function spray(p,r,den){
  let weight=0,Y=0,pixel=0;
  for(const [x,y,t] of r.samples){
    const i=1024*y+x;
    assert(t>0&&t<=den);
    weight+=t;Y+=p.pixels[i]*t;pixel+=p.display[i]*t;
  }
  assert.equal(weight,r.area*den);
  return {Y:Y/weight,pixel:pixel/weight,weight};
}
function signedArea(after,before,r){
  const trials=r.samples.map(([x,y,w])=>[after.display[y*1024+x]-before.display[y*1024+x],w]);
  const sum=fn=>trials.reduce((n,[v,w])=>n+w*fn(v),0);
  return {positive:sum(x=>x>=3)/sum(()=>1),negative:sum(x=>x<=-3)/sum(()=>1),mae:sum(Math.abs)/sum(()=>1)};
}
function verify(frames,masks,mood){
  const [base,old,trial]=frames.map(p=>p.rec);
  assert.deepEqual(old.craft.filter(k=>!base.craft.includes(k)),['tracery','torrent','loggia']);
  assert.deepEqual(trial.craft,[...old.craft,'breakers','foils']);
  const edits=Object.keys(trial.source).filter(k=>trial.source[k]!==old.source[k]);
  assert.deepEqual(edits,['breakers.py','expose.py','fitting.py','foils.py','vault.py']);
  assert(!trial.craft.includes('limb'));
  assert.equal(trial.parts.ferry.foils.beads,22);
  for(const r of [base,old,trial]){
    assert.equal(r.mood,mood);
    assert.deepEqual(r.size,[1024,576]);
    for(const k of fixed)assert.deepEqual(r[k],old[k],k);
    assert.deepEqual(r.parts.water,trial.parts.water);
    for(const key of ['water/module.py','ferry.py','boarding.py','turnwake.py'])
      assert.equal(r.source[key],masks.source[key]);
  }
  for(const k of Object.keys(old.parts))if(!['ferry','cascade'].includes(k))
    assert.deepEqual(old.parts[k],trial.parts[k],k);
  for(const k of ['tracery.py','foils.py'])assert.equal(trial.source[k],masks.source[k]);
}
const ids=['aftNear','aftFar','bowNear','bowFar'];
async function row(root,mood,masks){
  const labels=['model-10/'+mood+'-coast','model-10/'+mood,'coast-11/'+mood];
  const frames=[];
  for(const name of labels){
    const p=await load(path.join(root,path.dirname(name)),path.basename(name));
    p.name=name;frames.push(p);
  }
  verify(frames,masks,mood);
  const reference=sample(frames[0].pixels,boxes.floor);
  const receipts=frames.map(p=>{
    const tabs=Object.fromEntries(Object.entries(boxes).map(([k,b])=>[k,sample(p.pixels,b)]));
    const streak=[.7,.8,.9].map(v=>continuous(p.pixels,reference*v));
    const fans=masks.rows.map(r=>spray(p,r,masks.count**2));
    const pooled=key=>fans.reduce((n,t)=>n+t[key]*t.weight,0)/fans.reduce((n,t)=>n+t.weight,0);
    const stem=path.basename(p.name);
    const meta=digest(fs.readFileSync(path.join(root,p.name+'.json')));
    const raw=p.rec.files[stem+'.exr'],png=p.rec.files[stem+'.png'];
    console.log(p.name,streak.join('/'),...[tabs.lip,tabs.fold,tabs.foot,tabs.bank].map(v=>v.toFixed(5)),
      ...fans.map(t=>t.pixel.toFixed(2)),pooled('pixel').toFixed(2));
    return {name:p.name,meta,png,raw,streak,tabs,fans,weightedY:pooled('Y'),weightedCode:pooled('pixel')};
  });
  const test=masks.rows.map(r=>signedArea(frames[2],frames[1],r));
  return {mood,reference,receipts,test};
}
async function run(root,times){
  const origin='coast-11/fans-16';
  const masks=read(root,origin);
  assert.equal(masks.count,16);
  assert.equal(masks.record,digest(fs.readFileSync(path.join(root,'coast-11/dawn.json'))));
  assert.deepEqual(masks.rows.map(t=>[t.front,t.side]),[[false,-1],[false,1],[true,-1],[true,1]]);
  const review={ids,boxes,bounds:masks.rows.map(p=>p.extent),results:{}};
  for(const mood of times)review.results[mood]=await row(root,mood,masks);
  if(['day','dawn','night'].every(t=>times.includes(t)))
    fs.writeFileSync(path.join(root,'coast-11/channel.json'),JSON.stringify(review,null,2)+'\n');
  return review;
}
function compare(root,mood='day'){
  const info=read(root,'coast-11/channel');
  const hit=info.results[mood],list=[1,2,0].map(k=>hit.receipts[k]);
  assert.deepEqual(list.map(t=>t.name),['model-10/'+mood,'coast-11/'+mood,'model-10/'+mood+'-coast']);
  const check=(stem,ext,hash)=>assert.equal(digest(fs.readFileSync(path.join(root,stem+ext))),hash);
  for(const p of list){
    check(p.name,'.json',p.meta);
    check(p.name,'.exr',p.raw);
    check(p.name,'.png',p.png);
  }
  const [a,b]=list;
  assert.deepEqual(info.boxes,boxes);
  assert(a.streak[1]>=105&&b.streak[1]<55);
  assert(Math.abs(a.tabs.lip/b.tabs.lip-1)<.01&&b.tabs.foot>a.tabs.foot);
  const title={day:'Day',night:'Night',dawn:'Dawn'}[mood];
  const pct=(x,y)=>(100*(y/x-1)).toFixed(1)+'%';
  const low=p=>p.toFixed(5);
  const delta=(x,y)=>(y-x).toFixed(2);
  const rows=['Longest run · 70%','Longest run · 80%','Longest run · 90%',
    'Lip · Y','Foot · Y','Left bank · Y','Four contacts','Stern · near','Stern · far','Bow · near','Bow · far'];
  const columns=list.map(t=>[...t.streak.map(n=>n+' rows'),...[t.tabs.lip,t.tabs.foot,t.tabs.bank].map(low),
    t.weightedCode.toFixed(2),...t.fans.map(q=>q.pixel.toFixed(2))]);
  return {tag:mood==='day'?'coast':'coast-'+mood,folder:'.',controls:list.map(t=>t.name),
    study:'water',series:'Water in motion · '+title,secondary:true,notes:'BREAKWATER.md',
    title:{day:'Where does the falling water break?',night:'A silver edge under the launch',dawn:'A glint at each of four feet'}[mood],
    short:{day:'White water by day',night:'Wake by moonlight',dawn:'Spray at dawn'}[mood],
    labels:['Long ribbons','Breaking spray','Earlier fitting'],
    matches:[['Break the curtain','0','1'],['Change the wake','2','0'],['First and last','2','1']],
    caption:'Compare the bend over the lip and the water hitting the stones. Follow the fine spray where the runners of the ferry meet the sea.',
    held:'1,024 × 576, seed 1827, 40 samples. Long ribbons and Breaking spray share the same boat, sky, lamps, waves, mist and view. The earlier fitting also changes the wake, foam and a terrace above the fall.',
    look:'Use the magnifier on the cascade, then on the four contacts. Turn off the measuring marks to see the surfaces underneath. The aft runners leave separate flicks of water.',
    result:'With the same threshold, the longest connected line shortens from '+a.streak[1]+' rows to '+b.streak[1]+'. The lip changes by less than 1%. At the foot, median light rises by '+pct(a.tabs.foot,b.tabs.foot)+'. The four contacts gain '+delta(a.weightedCode,b.weightedCode)+' display levels on average.',
    limit:'One instant of a posed flow. The run can cross from one bright strand to a neighbour. The four tiny masks measure a change in the mixed pixels around the runners. Neither measure establishes speed, discharge or droplet density.',
    next:'Follow a single impact over time. Give the shed droplets and the passing foam separate lifetimes, then inspect gaps at more than one wave phase.',
    sites:[
      {key:'fall',label:'Cascade',name:'Bright ribbons · 106 rows',shapes:[{rect:[407,214,500,320]}],
       explain:'The central reading uses 80% of the earlier foam median at this hour. The other two thresholds check that the result survives a change in the definition of bright.'},
      {key:'lower',label:'Lip and foot',name:'Three fixed rectangles',shapes:[boxes.lip,boxes.foot,boxes.bank].map(rect=>({rect})),
       explain:'Top to bottom, the rectangles cover the lip, the foot and the bank on the left. The table gives median scene-linear brightness in each.'},
      {key:'runners',label:'Four contacts',name:'Four projected fans · '+(a.fans.reduce((s,f)=>s+f.weight,0)/256).toFixed(2)+' pixel equivalents',shapes:info.bounds.map(rect=>({rect})),
       explain:'The boxes enclose the four sprays. The reading gives each pixel the weight of the visible sheet or drop within it, sampled on a 16 × 16 grid.'},
      {key:'wake',label:'Wake',name:'Stern trail',shapes:[{rect:[321,366,537,446]}],
       explain:'Compare the earlier broken islands with the two lines curving back towards the quay. The last two fittings share the same wake.'}],
    readings:{title:'Falling water and the four runners',rows,columns,
      note:'Y uses the raw, linear render. Contact brightness uses the original 0–255 print, weighted by area. Thresholds use the same reference within each hour. The first and last views include several changes at once.'},
    sources:[
      {title:'Waterfall simulation with spray cloud',url:'https://www.jstage.jst.go.jp/article/artsci/15/3/15_111/_article',
       use:'Separating the falling stream, large drops and fine airborne spray gives each a different response to the air.'},
      {title:'Guided bubbles and wet foam',url:'https://alexey.stomakhin.com/research/siggraph2022_whitewater.pdf',
       use:'A route to a more complete model with bubbles transported below the surface and foam on top. The current pose stops at the impact.'}]};
}
module.exports={run,row,boxes,continuous,compare};
if(require.main===module)run(process.argv[2],process.argv.slice(3).length?process.argv.slice(3):['day','dawn','night'])
  .catch(e=>{console.error(e);process.exitCode=1;});
