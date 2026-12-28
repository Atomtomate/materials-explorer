'use strict';
// Re-evaluate the angular survey and energy maps in their own physical units.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {digest}=require('./layers.cjs');
const {load,verify,convergence}=require('./direct.cjs');
const directions=[[22.5,8.2],[21,8.2],[22,6.35],[21.75,6.35],[21,6.8],[18.5,5.6]];
const sum=a=>a.reduce((s,n)=>s+n,0);
const snap=(root,job,k)=>fs.readFileSync(path.join(root,job,'code/scenes/tide_gate',k));
function checked(root,job,data) {
  const sources={};
  for(const [k,h] of Object.entries(data.source)){
    const sha=digest(snap(root,job,k));
    assert.equal(h,sha,k);
    sources[k]=sha;
  }
  for(const [name,h] of Object.entries(data.evidence||{})){
    assert.equal(digest(snap(root,job,'bench/'+name)),h,name);
  }
  return sources;
}
function audit(root){
  const read=(k)=>JSON.parse(fs.readFileSync(path.join(root,k+'.json')));
  const picks=read('sundial-3/picks'),gate=read('model-9/dawn');
  assert.equal(picks.samples,53);
  assert.deepEqual(picks.grid,[31,13]);
  checked(root,'sundial-3',picks);
  const review=[];
  function ingest(az,el,large=false) {
    const job=large&&az===21?'sunbed-3':'sunbed-2';
    const sub=large?4:2,seed=large?907:609;
    const label='dawn-quiet-'+[sub,seed,13,Math.round(100*az),Math.round(100*el)].join('-');
    const data=load(path.join(root,job),label);
    const rec=data.rec,source=checked(root,job,rec);
    for(const k of ['fit','fittings','craft']) {
      assert.deepEqual(picks[k],k==='fit'?Object.values(rec[k]):rec[k]);
      assert.deepEqual(gate[k],rec[k]);
    }
    for(const [k,h] of Object.entries(picks.source)) if(!k.startsWith('bench/'))assert.equal(source[k],h,k);
    for(const [k,h] of Object.entries(source)) if(!k.startsWith('bench/')&&k!=='air/wall.py')assert.equal(gate.source[k],h,k);
    // Air/wall is a volume. The later contour is absent from both opaque ray tests.
    const {natural}=rec;
    assert.equal(rec.sub,sub);assert.equal(rec.seed,seed);assert.equal(rec.hour,'dawn');
    assert.equal(rec.profile,'quiet');assert.equal(rec.offset,.013);
    assert.deepEqual([natural.azimuth,natural.elevation],[az,el]);
    for(const k of ['energy','colour','angle'])assert.deepEqual(natural[k],picks.natural[k]);
    const q=gate.parts.water;
    for(const k of Object.keys(rec.medium))if(!['seconds','mood'].includes(k))
      assert.deepEqual(q[k],rec.medium[k],k);
    const grid=verify(data,{...gate,source,natural});
    const y=natural.energy*Math.sin(el*Math.PI/180)*sum(natural.colour.map((v,i)=>v*[.2126,.7152,.0722][i]));
    assert(Math.abs(y-rec.verticalIrradianceY)<1e-10);
    const n=sum(grid.tests.map(t=>t.count));
    const avg=sum(grid.tests.map(t=>t.count*t.means[4]))/n;
    for(const [i,t] of grid.tests.entries())
      assert(Math.abs(t.means[4]*y-rec.levels[i].irradianceY)<2e-7);
    return {grid,results:{job,label,sha:data.raw,metadata:data.meta,area:n*rec.pitch**2,interior:n,sky:y,
      contribution:avg*y,ratio:avg,perLevel:grid.tests.map(t=>t.means[4]*y),
      crestFraction:rec.air.hidden/rec.air.rays}};
  }
  for(const [az,el] of directions) {
    const slot=picks.rows.find(p=>p.azimuth===az&&p.elevation===el);
    const {grid,results}=ingest(az,el);
    assert.equal(slot.locker.sum/picks.samples,slot.locker.equivalent);
    const {eye,glint,clouds,locker}=slot;
    const flat=slot.flight.map(t=>{
      assert.equal(t.clear/t.total,t.fraction);
      assert.equal(t.total-t.clear,sum(Object.values(t.blocked)));
      return t.fraction;
    });
    const row={az,el,eye,glint,clouds,locker,flat,flatMean:sum(flat)/4,first:results};
    if(az===21||az===18.5){
      const large=ingest(az,el,true);
      row.repeat=large.results;
      row.agreement=convergence(large.grid,grid);
    }
    review.push(row);
    const pct=t=>(t*100).toFixed(2);
    console.log(az,el,pct(eye),pct(glint),locker.equivalent.toFixed(2),JSON.stringify(clouds),
      pct(row.flatMean),pct(results.crestFraction),pct(results.ratio),results.contribution.toFixed(6),
      row.repeat?.contribution.toFixed(6)||'-',row.agreement?.map(t=>t.r.toFixed(4)).join(' ')||'-');
  }
  fs.writeFileSync(path.join(root,'sunbed-3','passages.json'),JSON.stringify({samples:picks.samples,review},null,2)+'\n');
  return review;
}
module.exports={audit};
if(require.main===module)audit(process.argv[2]);
