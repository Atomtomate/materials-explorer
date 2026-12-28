'use strict';
// Observational follow-through. No relighting or change to the original frames.
const fs=require('node:fs');
const {join,resolve}=require('node:path');
const assert=require('node:assert/strict');
const {digest,json,mean,circle,luma,quantile,sharp}=require('../globe/frames.cjs');
const {read}=require('../../../trial/surfaces.cjs');
const args=process.argv.slice(2).filter(v=>v!=='--archive');
const root=resolve(args[0]||'D:/Constellate-render-cache/TideGate/signal/globe-4');
const archive=process.argv.includes('--archive');
const out=archive?__dirname:root;
const joint=resolve(args[1]||'D:/Constellate-render-cache/TideGate/joint');
const flat=([x,y])=>1024*y+x;
const plane=(ids,row)=>mean(ids.map(t=>row[flat(t)]));
function gaps(masks) {
  // A fixed screen region between the right-hand points. The guards omit two
  // pixels around the stone and foreground fittings. Background surfaces may vary.
  const excluded=new Set();
  for(const name of ['stone','hoop','rim','witness','attachments']) {
    for(const [x,y] of masks[name]) {
      for(let u=-2;u<=2;u++) for(let v=-2;v<=2;v++) excluded.add(flat([x+u,y+v]));
    }
  }
  return circle(457.55/2,375.86/2,40).filter(([x,y])=>x>=236
        &&Math.hypot(x+.5-457.55/2,y+.5-375.86/2)>=20
        &&!excluded.has(flat([x,y])));
}
function display(buf,ids) {
  const values=ids.map(t=>buf.slice(flat(t)*3,flat(t)*3+3));
  const y=values.map(luma),m=mean(y);
  return {n:y.length,meanY:m,sdY:Math.sqrt(mean(y.map(v=>(v-m)**2))),
    ySpan:quantile(y,.9)-quantile(y,.1),blueMinusRed:mean(values.map(c=>c[2]-c[0]))};
}
async function survey(dir,mood,mask,study) {
  const receipt=join(dir,mood+'.json'),rec=json(receipt);
  assert.equal(rec.fit.signal,'kite');
  assert.equal(rec.fit.glass,'clear');
  assert.equal(rec.seed,1827);
  assert.equal(rec.parts.signal.active,mood!=='day');
  assert(!rec.parts.signal.tableHalves);
  assert.deepEqual(rec.parts.signal.radianceScale,study.kite.report.radianceScale);
  assert.equal(rec.parts.glass.startPolarDeg,55);
  assert.deepEqual(rec.size,[1024,576]);
  for(const k of ['camera','samples','version','device','lightgroups','volumeBounces','clampIndirect','exposure'])
    assert.deepEqual(rec[k],study.held[k],k);
  for(const [k,h] of Object.entries(rec.source)) assert.equal(digest(join(dir,'code','scenes','tide_gate',k)),h,k);
  for(const [p,h] of Object.entries(rec.files)) assert.equal(digest(join(dir,p)),h,p);
  const local={};
  for(const key of ['glass/option.py','glass/shoulder.py','glass/window.py','glass/module.py','inventory/armillary.py',
       'retainers.py','signal/module.py','signal/prism.py','signal/kite.py']) {
    assert(rec.source[key]);local[key]=rec.source[key];
  }
  const rgb=await sharp(join(dir,mood+'.png')).removeAlpha().toColourspace('srgb').raw().toBuffer();
  const sites={};
  for(const [k,ids] of Object.entries(mask)) sites[k]={print:display(rgb,ids),groups:{}};
  for(const group of ['Combined',...rec.lightgroups]) {
    const file=mood+(group==='Combined'?'':'-'+group)+'.exr';
    const raw=read(join(dir,file),1024,576);
    const channels=['R','G','B'].map(c=>raw['Linear.'+c]);
    if(mood==='day'&&!['Combined','Natural'].includes(group))
      for(const row of channels) assert(row.every(v=>v===0));
    for(const k of ['near','far']) sites[k].groups[group]=channels.map(row=>plane(mask[k],row));
  }
  for(const k of ['near','far']) {
    const {groups}=sites[k];
    for(let i=0;i<3;i++) {
      const sum=rec.lightgroups.reduce((a,g)=>a+groups[g][i],0);
      assert(Math.abs(sum-groups.Combined[i])<1e-5);
    }
  }
  for(const k of ['core','gaps']) delete sites[k].groups;
  return {receipt:digest(receipt),files:rec.files,seed:rec.seed,device:rec.device,
      settings:rec.natural,craft:rec.craft,local,sites};
}
async function main() {
  const study=json(join(out,'readings.json'));
  const {masks,marks}=json(join(root,'geometry','kite.json')).view;
  const mask={near:marks.near.ids,far:marks.far.ids,core:circle(457.55/2,375.86/2,5.25),gaps:gaps(masks)};
  const result={mask,frames:{}};
  for(const name of ['model-7c','model-8']) {
    const group=result.frames[name]={};
    for(const m of ['day','dawn','night']) {
      const sample=group[m]=await survey(join(joint,name),m,mask,study);
      assert.deepEqual(sample.local,result.frames['model-7c'].day.local);
      const {near,far,core,gaps}=sample.sites;
      console.log(name,m,'core and gap spread',core.print.sdY,gaps.print.sdY);
      for(const key of [near,far]) console.log('blue Combined Natural Star Pilot',
          ...['Combined','Natural','Star','Pilot'].map(k=>key.groups[k][2]));
    }
  }
  fs.writeFileSync(join(out,'harbour.json'),JSON.stringify(result,null,2)+'\n');
}
main().catch(e=>{console.error(e);process.exitCode=1;});
