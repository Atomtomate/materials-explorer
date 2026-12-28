'use strict';
// A single argument inspects scratch. --archive writes only the second series.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {source,hash,json,frame,compare,windows,sharp}=require('./measure.cjs');
const {survey,fixtures,reference,check,held}=require('./lock.cjs');
const {evidence}=require('./paths.cjs');
const acceptance=require('./accept.cjs');
const {gate,mean,transmission}=require('./inspect.cjs');
const {tags,pairs,selected,seeds,tag}=require('./sets.cjs');
const scripts=['module.py','cumulus.py','spire.py','fixture.py','render.py','crests.py','receiver.py',
               'cone.py','optics.py','opacity.py','visibility.py','admitted.py','disc.py','contract.py',
               'sets.cjs','lock.cjs','inspect.cjs','measure.cjs','paths.cjs','archive.cjs','verify.cjs',
               'compare.html','host.cjs','diagram.py','tight.py','boundary.py','cost.py','relay.py',
               'next_host.py','watch.py','accept.cjs','spacing.py','transfer.py','fringe.py','viewer.cjs','atlas.py',
               'faces.py','slot.py','reflect.cjs'];
const rounded=(k,v)=>typeof v==='number'?Number(v.toPrecision(9)):v;
function receipt(src,mask){
  const r=src.rec;
  const out={mood:r.mood,seed:r.seed,spp:r.samples,bounces:r.volumeBounces,
             volumes:r.field.volumes,seconds:r.renderSeconds,delay:r.startDelay,
             buildMs:r.buildMs,files:r.files,Y:{}};
  if(r.field.plug)out.intervention=r.field;
  for(const [p,values] of Object.entries(src.readings)){
    out.Y[p]=Object.fromEntries(Object.entries(values).map(([k,v])=>[k,v.Y]));
  }
  if(r.panel==='watch'){
    out.stripe=acceptance.result(src);
    out.stripe.columns=acceptance.continuity(src);
  }
  if(r.panel==='harbour'){
    out.gate=gate(src,mask);
    out.crestDeficit=acceptance.result(src).deficit;
    out.rimOverUnderside=out.Y.combined.rim/out.Y.combined.underside;
    out.rgb=Object.fromEntries(['highCore','lowerCore','rim','underside','aperture','gap','clearRing'].map(k=>
      [k,src.readings.combined[k].rgb]));
  }
  return out;
}

function depths(frames){
  const out={};
  for(const [bank,area] of [['base','baseCore'],[selected,'highCore']]){
    out[bank]={area,paired:{}};
    for(const n of [4,5,8]){
      const group=seeds.map(seed=>frames[tag('depth',bank,'dawn',n,seed)]);
      const d=key=>group.map(f=>f.Y.combined[key]);
      const core=d(area);
      out[bank][n]={core:mean(core),aperture:mean(d('aperture')),wing:mean(d('gap')),
                    code:mean(group.map(f=>f.printCode[area])),
                    spread:Math.max(...core)-Math.min(...core),seconds:mean(group.map(f=>f.seconds))};
    }
    for(const [lo,hi] of [[4,5],[5,8],[4,8]]){
      const interval={};
      for(const key of [area,'lowerCore','rim','underside','aperture','gap','seconds']){
        const changes=seeds.map(seed=>{
          const value=n=>{
            const f=frames[tag('depth',bank,'dawn',n,seed)];
            return key==='seconds'?f.seconds:f.Y.combined[key];
          };
          return value(hi)/value(lo)-1;
        });
        interval[key]={changes,mean:mean(changes),range:Math.max(...changes)-Math.min(...changes)};
      }
      out[bank].paired[lo+'-'+hi]=interval;
    }
  }
  return out;
}

function ripples(ledger){
  const output={};
  for(const [a,b] of [['clear','base'],['base',selected],['base','plug']]){
    const key=a+'-'+b, set=output[key]={};
    const rows=seeds.map(seed=>ledger.pairs.find(p=>p.from===tag('ripple',a,'dawn',5,seed)
                                     &&p.to===tag('ripple',b,'dawn',5,seed)).readings);
    for(const pass of ['combined','glossy']){
      const summary=set[pass]={};
      for(const area of ['channel','glint','streak','band']){
        const matched=rows.map(r=>r[pass][area]);
        const changes=matched.map(r=>r.ratio-1);
        const scaled=matched.map(r=>r.medianTileDelta);
        summary[area]={changes,mean:mean(changes),medianTileDelta:scaled,
          positiveFraction:matched.map(r=>r.positiveTiles/r.tiles)};
      }
    }
  }
  return output;
}

function meter(frames,predicted){
  const r=bank=>frames['meter-'+bank].Y.combined;
  const clearReference=6.35*Math.sin(8.2*Math.PI/180)*(.2126+.7152*.68+.0722*.385)/Math.PI;
  const ratios={};
  for(const name in r('clear')){
    const control=r('clear')[name];
    assert(Math.abs(control/clearReference-1)<.05,'Check receiver calibration at '+name);
    ratios[name]={clearY:control,base:r('base')[name]/control,[selected]:r(selected)[name]/control,
                  plug:r('plug')[name]/control,prediction:predicted[name].mean};
  }
  return {clearReference,ratios};
}

async function archive(root,dest){
  const folder=path.join(root,'frames'),manifest=reference();
  const {result:paths,gateMask}=evidence(root,manifest);
  const local=Object.fromEntries(scripts.map(f=>[f,hash(source(f))]));
  const meta=tag=>json(path.join(folder,tag+'.json'));
  const ref=meta(tags[0]),device=ref.device;
  const ledger={survey,manifest,local,selected,device,version:ref.version,
    settings:{fixtures,exposure:ref.exposure,clampIndirect:ref.clampIndirect,biased:ref.biased,
              camera:ref.camera,size:ref.size,seeds},moods:{},windows,paths,frames:{},pairs:[],prints:{}};
  const items={};
  ledger.model5={...acceptance.signature,control:{dawn:acceptance.parent('dawn'),
                                               night:acceptance.parent('night')}};
  ledger.model5.transfer=acceptance.transfer(path.join(root,'transfer'));
  assert.deepEqual(ledger.model5.transfer.configured,device);
  assert.equal(ledger.model5.transfer.grid361.physical,paths.sameDirections.fine.physical);
  assert.equal(ledger.model5.transfer.grid181.physical,paths.sameDirections.coarse.physical);
  for(const name of tags){
    const src=items[name]=frame(folder,name);
    const r=src.rec;
    check(r,manifest,device);
    assert.equal(r.version,ref.version);
    const {width,height}=await sharp(src.png).metadata();
    assert.deepEqual([width,height],[src.w,src.h]);
    if(r.panel==='harbour')ledger.moods[r.mood]={natural:r.natural,lights:r.lights};
    ledger.frames[name]=receipt(src,gateMask);
    if(['harbour','depth','west'].includes(r.panel))ledger.frames[name].printCode=await require('./measure.cjs').display(src);
    if(r.panel==='harbour')ledger.frames[name].gate.printEdges=await require('./inspect.cjs').printEdges(src,gateMask);
    if(r.panel==='ripple')ledger.frames[name].distribution=await require('./reflect.cjs').distribution(src);
    if(['watch','harbour'].includes(r.panel))ledger.frames[name].notch=await acceptance.notch(src);
    ledger.frames[name].record=hash(path.join(folder,name+'.json'));
  }
  for(const {label,from,to,change} of pairs){
    const a=items[from],b=items[to];
    held(a.rec,b.rec,[change]);
    assert.notDeepEqual(a.rec[change],b.rec[change]);
    const entry={label,from,to,change};
    if(a.rec.panel==='ripple')entry.readings=compare(a,b,label).results;
    ledger.pairs.push(entry);
  }
  ledger.depth=depths(ledger.frames);
  const day=bank=>ledger.frames[tag('harbour',bank,'day')];
  const boundary=day('tight'),raised=day(selected);
  ledger.dayComparison={
    shellSecondsSaved:day('spire').seconds-boundary.seconds,
    secondsAddedToOriginal:raised.seconds-day('base').seconds,
    placementSeconds:raised.seconds-boundary.seconds,
    placementChange:Object.fromEntries(['rim','underside','highCore','lowerCore','armTip','finial','gap','clearRing']
      .map(k=>[k,raised.Y.combined[k]/boundary.Y.combined[k]-1]))};
  ledger.ripples=ripples(ledger);
  ledger.fullFrameChecks=require('./reflect.cjs').reference(root);
  ledger.model5.starTest=acceptance.starTest(items);
  ledger.meter=meter(ledger.frames,paths.transmission.receiverPrediction);
  ledger.seam=transmission(path.join(root,'analysis'),items['chord-spire-day-0-1827'],
                           items['chord-tight-day-0-1827']);
  console.log(ledger.depth,ledger.meter);
  if(dest){
    fs.mkdirSync(path.join(dest,'plates'),{recursive:true});
    for(const [name,src] of Object.entries(items)){
      const rel='plates/'+name+'.webp',file=path.join(dest,rel);
      await sharp(src.png).webp({lossless:true,effort:5}).toFile(file);
      ledger.prints[rel]=hash(file);
    }
    fs.writeFileSync(path.join(dest,'measurements.json'),JSON.stringify(ledger,rounded,2)+'\n');
  }
  console.log('PASS',tags.length,'cropped frames,',pairs.length,'held pairs,',device.device);
  return ledger;
}

module.exports={archive};
if(require.main===module){
  const [root,flag,...extra]=process.argv.slice(2);
  if(!root || (flag&&flag!=='--archive') || extra.length)
    throw Error('Usage: node archive.cjs ROOT [--archive]');
  archive(root,flag?__dirname:null).catch(e=>{console.error(e);process.exitCode=1;});
}
