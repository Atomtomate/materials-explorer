'use strict';
// A separate 54 × 36 border at the original 1024 px pitch. Raw blue only.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {join,resolve}=require('node:path');
const {digest,json,mean,diff,quantile}=require('../globe/frames.cjs');
const {read}=require('../../../trial/surfaces.cjs');
const names=['night-kite-on-1','night-prism-on-2','night-kite-on-2','night-balance-on-2',
             'night-prism-off-2','night-kite-off-2'];
const lock=require('./lock.json');
const border=[147,170,54,36];
const sites=['near','far'];
function delta(a,b) {
  const d=diff(a.combined,b.combined);
  return {change:mean(d),fromStar:mean(a.star),off:mean(b.combined),
      positive:d.filter(v=>v>0).length,p10:quantile(d,.1),p90:quantile(d,.9)};
}
function stats(book,study) {
  const fields={};
  for(const name of names) {
    const m=book[name],ref=study.frames[name.replace(/-2$/,'-1')];
    for(const k of ['worker','mode','gain']) assert.deepEqual(m[k],ref[k]);
    assert.equal(m.seed,name.endsWith('-1')?1827:7643);
    const on=name.includes('-on-');
    assert.equal(on,m.peakStar>0);
    for(const site of sites) {
      const row=m.samples[site],prior=ref.samples[site];
      for(const field of ['star','combined']) {
        assert(row[field].every(Number.isFinite));
        assert.equal(row[field].length,prior[field].length);
      }
    }
  }
  for(const site of sites) {
    const calibration=names[0];
    const old=study.frames[calibration].samples[site],bordered=book[calibration].samples[site];
    const residual={};
    for(const f of ['star','combined']) {
      const values=diff(bordered[f],old[f]);
      residual[f]={mean:mean(values),maximum:Math.max(...values.map(Math.abs))};
    }
    const pairs={};
    for(const cut of ['prism','kite','balance']) {
      const form=cut==='balance'?'kite':cut;
      const pair=(group,n)=>delta(group['night-'+cut+'-on-'+n].samples[site],
                                 group['night-'+form+'-off-'+n].samples[site]);
      const first=pair(study.frames,1),second=pair(book,2);
      pairs[cut]={first,second,meanIncrease:(first.change+second.change)/2,
          meanStar:(first.fromStar+second.fromStar)/2};
    }
    const shift={};
    for(const k of ['first','second']) {
      const a=pairs.prism[k],b=pairs.kite[k],c=pairs.balance[k];
      shift[k]={wider:b.fromStar-a.fromStar,reweighted:c.fromStar-b.fromStar,
          net:c.fromStar-a.fromStar,changeNet:c.change-a.change};
    }
    fields[site]={residual,pairs,shift};
  }
  return fields;
}
function run() {
  const root=resolve(process.argv.slice(2).find(v=>v!=='--archive')||
      'D:/Constellate-render-cache/TideGate/signal/globe-4');
  const dest=process.argv.includes('--archive')?__dirname:root;
  const study=json(join(dest,'readings.json'));
  const book={};
  for(const tag of names) {
    const folder=join(root,'marks');
    const file=join(folder,tag+'.json');
    const r=json(file);
    assert.equal(r.tag,tag);
    assert.equal(r.revision,study.held.revision);
    assert.deepEqual(r.border,border);
    for(const key of ['device','camera','sensor','fit','fittings','samples','objects','faces','exposure',
                      'clampIndirect','volumeBounces','lightgroups','version']) assert.deepEqual(r[key],study.held[key]);
    assert.deepEqual(r.natural,study.moods.night);
    for(const [k,h] of Object.entries(lock))
      if(k.startsWith('scenes/')) assert.equal(r.source[k.slice(17)],h,k);
    for(const [name,h] of Object.entries(r.files)) assert.equal(digest(join(folder,name)),h,name);
    const [x0,y0,w,h]=border;
    function plane(suffix) {
      const image=read(join(folder,tag+suffix+'.exr'),w,h);
      const channel=image['Linear.B'];
      assert(channel.every(Number.isFinite));
      return channel;
    }
    const raw=plane(''),star=plane('-Star');
    const samples={};
    for(const site of sites) {
      const indices=study.kite.view.marks[site].ids.map(([x,y])=>{
        assert(x>=x0&&y>=y0&&x<x0+w&&y<y0+h);
        return (y-y0)*w+x-x0;
      });
      samples[site]={combined:indices.map(i=>raw[i]),star:indices.map(i=>star[i])};
    }
    book[tag]={worker:r.worker,mode:r.lights,gain:r.gain,seed:r.seed,files:r.files,
        peakStar:Math.max(...star.map(Math.abs)),receipt:digest(file),samples};
  }
  const fields=stats(book,study);
  console.log('Same-seed crop check',fields.near.residual,fields.far.residual);
  for(const site of sites) console.log(site,fields[site].shift);
  fs.writeFileSync(join(dest,'repeat.json'),JSON.stringify({border,book,fields},null,2)+'\n');
}
if(require.main===module) run();
module.exports={stats,border};
