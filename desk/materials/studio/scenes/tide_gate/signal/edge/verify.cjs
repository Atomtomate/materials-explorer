'use strict';
// node scenes/tide_gate/signal/edge/verify.cjs [--work scratch]
const assert=require('node:assert/strict');
const {join,resolve}=require('node:path');
const {json,digest}=require('../globe/frames.cjs');
const {appearance,pixels}=require('./measure.cjs');
const lock=require('./lock.json');
const work=process.argv[2]==='--work';
const root=work?resolve(process.argv[3]||'D:/Constellate-render-cache/TideGate/signal/globe-9'):__dirname;
const r=json(join(root,'readings.json'));
const {held,mask,frames}=r;
const sha=s=>require('crypto').createHash('sha256').update(s).digest('hex');
const vectorHash=ids=>sha('['+ids.map(i=>'['+(i%1024)+', '+Math.floor(i/1024)+']').join(', ')+']');
function check(a,b,t=.000001) {
  assert(Math.abs(a-b)<t,JSON.stringify([a,b,t]));
}
function hash(p,want) {assert.equal(digest(join(__dirname,p)),want,p);}
function raw() {
  const {oklab,distance}=require('./colour.cjs');
  for(const [p,wanted] of [[[0,0,0],[0,0,0]],[[255,255,255],[1,0,0]],[[255,0,0],[.6279554,.2248631,.1258463]]])
    oklab(p).forEach((v,i)=>check(v,wanted[i]));
  check(distance([0,0,0],[255,255,255]).delta,1);
  const prior=require('../globe/sites.json').targets;
  const stamp=k=>sha('['+prior[k].pixels.map(q=>'['+q.join(', ')+']').join(', ')+']');
  assert.equal(held.samples,40);
  assert.equal(held.exposure,0);
  assert.equal(held.objects,287);
  assert.equal(held.faces,1050277);
  assert.deepEqual(held.clip,[128,108,320,270]);
  assert.equal(mask.stone.length,2068);
  assert.equal(mask.girdle.length,296);
  const a=frames['day-base'];
  assert.equal(a.view.stone,vectorHash(mask.stone));
  assert.equal(a.view.girdle,vectorHash(mask.girdle));
  assert.equal(mask.near.length,32);
  assert.equal(mask.far.length,38);
  for(const name of ['near','far']) assert.equal(stamp(name),a.view.marks[name]);
  for(const [tag,f] of Object.entries(frames)) {
    const parts=tag.split('-');
    const mood=parts[0],tone=parts.at(-1).replace(/2$/,'');
    assert.equal(lock[mood],r.moods[mood].receipt);
    assert.deepEqual(f.view,a.view);
    assert.deepEqual(f.worker,a.worker);
    const ref=frames[mood+(parts.includes('off')?'-off':'')+'-base'];
    assert.equal(f.seed,tag.endsWith('2')?7643:1827);
    assert.deepEqual(f.shader.invariant,a.shader.invariant);
    assert.deepEqual(f.shader.gains,ref.shader.gains);
    assert.deepEqual(f.lights,ref.lights);
    assert.equal(f.lights.Star,mood!=='day'&&!parts.includes('off'));
    for(const k of held.lightgroups.slice(2)) assert.equal(f.lights[k],mood!=='day');
    if(!f.lights.Star) {
      assert(!Object.values(f.shader.gains).some(Boolean));
      assert(f.zero.includes('Star'));
    }
    if(mood==='day') assert.deepEqual(f.zero,held.lightgroups.slice(1));
    for (const k of ['near','far']) {
      assert.equal(f.starBlue[k].length,mask[k].length);
      check(f.starBlue[k].reduce((s,n)=>s+n,0)/mask[k].length,f.groups.Star[k][2]);
    }
    const expect={base:[.42,.84,1],pale:[.95,.988,1],cobalt:[.001,.014,.21]}[tone];
    f.shader.colour.forEach((v,i)=>check(v,expect[i]));
    for(const site of ['near','far']) for(let i=0;i<3;i++) {
      const sum=held.lightgroups.reduce((b,k)=>b+f.groups[k][site][i],0);
      check(sum,f.groups.Combined[site][i],.00001);
    }
    if(tag===mood+'-base') {
      assert(f.fullCheck);
      for(const row of Object.values(f.fullCheck.Star)) assert(Number.isFinite(row.max));
    }
    assert.equal(f.display[1024].edge.n,490);
    assert.equal(f.display[512].edge.n,236);
    assert.equal(f.display[256].edge.n,104);
    assert.equal(f.display.girdle.n,423);
    assert.equal(f.display.insideCentres,354);
    assert.equal(f.display[1024].tips.n,246);
    for (const n of [1024,512,256]) {
      const {median,p10,lightness,chromatic}=f.display[n].edge.oklab;
      assert(median>=p10&&median>=lightness&&median>=chromatic);
    }
  }
  for(const [name,want] of Object.entries(a.worker)) {
    const local=['module.py','kite.py','prism.py'].includes(name)?'../':
                ['trace.py','rig.py'].includes(name)?'../globe/':'';
    hash(local+name,want);
  }
}
async function archive() {
  const proof=r.builders;
  assert.deepEqual(proof.device,held.device);
  for(const [name,want] of Object.entries(proof.worker)) hash('../'+name,want);
  assert.equal(proof.cases.length,15);
  for(const c of proof.cases) {
    const active=c.switch&&c.state==='field'&&c.mood!=='day';
    assert.equal(c.active,active);
    const ref=frames[(active?c.mood:'day')+'-'+c.tone];
    assert.deepEqual(c.shader,ref.shader);
  }
  assert.equal(r.cases.length,6);
  for(const c of r.cases) {
    assert.equal(c.active,c.switch&&c.state==='field'&&c.mood!=='day');
    assert.equal(c.active,Object.values(c.gains).some(Boolean));
    assert.deepEqual(c.colour,frames['day-cobalt'].shader.colour);
    if(!c.balance||!c.active) assert.deepEqual(c.invariant,frames['day-base'].shader.invariant);
  }
  assert.equal(Object.keys(r.plates).length,Object.keys(frames).length);
  for(const [tag,f] of Object.entries(frames)) {
    const path='plates/'+tag+'.webp';
    hash(path,r.plates[path]);
    const rgb=await pixels(join(root,path));
    assert.equal(rgb.length,192*162*3);
    assert.deepEqual(appearance(rgb,r.mask,tag.startsWith('day-')),f.display);
    if(tag.startsWith('day-')) for(const size of [512,256]) {
      const {origins,edge}=f.display[size];
      assert.equal(origins.length,(1024/size)**2);
      assert.equal(origins[0].rgb,edge.median);
      assert.equal(origins[0].ok,edge.oklab.median);
    }
  }
  for(const tone of ['base','pale','cobalt']) for(const tag of ['day-'+tone,'day-'+tone+'2','dawn-'+tone,'night-'+tone])
    assert(frames[tag],tag);
  for(const k of ['near','far']) assert.deepEqual(require('../size/readings.json').kite.view.marks[k].ids,mask[k]);
  for(const [name,want] of Object.entries(json(join(root,'manifest.json')))) hash(name,want);
}
async function run() {
  raw();
  if(!work) await archive();
  console.log('Verified',Object.keys(frames).length,'bevel controls and native plus reduced edge measurements.');
}
run().catch(e=>{console.error(e);process.exitCode=1;});
