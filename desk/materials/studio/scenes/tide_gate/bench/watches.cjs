'use strict';
// Pair fixed parts of a full view before recording a preference. Re-read all
// sample buffers when making a meter. Re-check hashes when making an edition.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const {digest}=require('./layers.cjs');
const {load,stats,masks}=require('./mosaic.cjs');
const {runs,region}=require('./crossing.cjs');
const {opens}=require('./landing.cjs');
const skyRects={west:[108,91,157,141],east:[296,102,346,146],socket:[328,152,377,211],centre:[176,136,281,240],
  scale:[158,130,183,238],deck:[494,532,637,572],locker:[172,476,271,527],spring:[401,223,493,317],water:[431,391,713,446],
  ochre:[311,470,356,521],horizon:[805,247,863,281],blue:[795,18,1002,75]};
const lampRects={water:[439,375,557,411],leaf:[614,432,673,462],slot:[682,451,777,507],oak:[524,543,683,576],
  stripe:[795,385,908,545],staff:[978,383,1015,487]};
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const skip=(a,...keys)=>Object.fromEntries(Object.entries(a).filter(([k])=>!keys.includes(k)));
const same=(a,b,keys)=>{for(const k of keys)assert.deepEqual(a[k],b[k],k);};
const difference=(a,b)=>Array.from(new Set([...Object.keys(a),...Object.keys(b)])).filter(k=>JSON.stringify(a[k])!==JSON.stringify(b[k]));
const fileHash=p=>digest(fs.readFileSync(p));

function validate(ids,list,sourceKeys,check) {
  const [a,...rest]=list;
  assert.equal(ids.length,list.length);
  assert.deepEqual([a.size,a.view,a.samples,a.seed,a.parts.focusing.spectrum],[[1024,576],'inlet',40,1827,'quiet']);
  assert(a.parts.bent.refractiveCaustics&&!a.parts.water.shadowApproximation);
  for(const b of rest){
    same(a,b,['mood','size','camera','view','seed','samples','lights','device','version','volumeBounces','exposure','clampIndirect','lightgroups']);
    const diff=difference(a.source,b.source);
    assert(diff.every(key=>sourceKeys.includes(key)),'unreviewed files '+diff);
  }
  for(const [i,b] of list.entries()){
    if(b.mood==='day')assert(Object.values(b.lights).every(v=>!v));
    check(a,b,i);
  }
}
function lamp(a,b,i) {
  const key=['inspectionoff','inspectionlow','inspection'][i];
  const lamp=b.parts.inspection;
  same(a,b,['natural','objects','faces','vertices','fit','fittings','materials']);
  assert.deepEqual(skip(a.parts,'inspection'),skip(b.parts,'inspection'));
  assert.deepEqual(b.craft.map(x=>x===key?'inspectionoff':x),a.craft);
  assert.deepEqual(skip(a.parts.inspection,'strength','budget','lit','state'),skip(lamp,'strength','budget','lit','state'));
  assert.equal(lamp.state,i?'field':'control');
  assert.deepEqual([lamp.lightgroup,lamp.budget,lamp.lit],['Buoys',[0,8.5,68][i],!!i]);
  assert.deepEqual([b.natural.azimuth,b.natural.elevation],[21,8.2]);
}
function sky(a,b,i){
  same(a,b,['objects','faces','vertices','materials','fit','fittings','parts']);
  assert.deepEqual(skip(b.natural,'cloudLight'),a.natural);
  assert.deepEqual(b.craft,i?a.craft.concat('cloudlight'):a.craft);
  assert.equal(b.natural.cloudLight??0,i);
}
function spec(time){
  const origin='model-13/';
  const key=time==='lamp';
  if(!key)assert(['dawn','day','night'].includes(time));
  const folder=key?'model-13':'lobe-1';
  return {folder,receipt:folder+'/'+time+'-eyes.json',boxes:key?lampRects:skyRects,
    ids:key?['dawn-inspectionoff','dawn-inspectionlow','dawn'].map(x=>origin+x):[origin+time,'lobe-1/'+time],
    sources:key?[]:['expose.py','fitting.py','high_air.py','vault.py','cloudlight.py'],check:key?lamp:sky,passes:key?['Natural','Buoys']:['Natural','Star']};
}
async function open(root,id,passes){
  const base=path.resolve(root,id),folder=path.dirname(base),name=path.basename(base);
  const a=await load(folder,name);
  for(const key of passes)a[key]=opens(folder,name,a.rec,key);
  const data=await sharp(base+'.png').removeAlpha().toColourspace('rgb16').raw({depth:'ushort'}).toBuffer();
  const u=new Uint16Array(data.buffer,data.byteOffset,data.length/2);
  assert.equal(u.length,a.display.length*3);
  const hits=[];
  for(let i=0;i<a.display.length;i++)if(u[3*i]===65535||u[3*i+1]===65535||u[3*i+2]===65535)hits.push(i);
  a.hits=hits;
  return a;
}
function sample(a,idx,passes) {
  const result={};
  for(const k of ['display','pixels',...passes])result[k]=stats(idx.map(i=>a[k][i]));
  result.rgb=[0,1,2].map(c=>stats(idx.map(i=>a.codes[3*i+c])).mean);
  result.white=idx.filter(i=>a.display[i]>=248).length;
  return result;
}
async function meter(root,sp) {
  const {ids,check,sources,passes,receipt,boxes}=sp;
  const frames=[];
  for(const id of ids)frames.push(await open(root,id,passes));
  validate(ids,frames.map(f=>f.rec),sources,check);
  const a=frames[0],{rows}=masks(a.rec);
  const bands=rows.slice(0,4);
  const names={...Object.fromEntries(bands.map((p,i)=>['t'+(1+i),p.indices])),flight:bands.flatMap(p=>p.indices),
    ...Object.fromEntries(Object.entries(boxes).map(([k,b])=>[k,region(b)]))};
  assert.equal(names.flight.length,9214);
  const groups={};
  for(const [key,idx] of Object.entries(names)){
    const values=frames.map(f=>sample(f,idx,passes));
    groups[key]={n:idx.length,values,deltas:frames.slice(1).map(f=>stats(idx.map(i=>f.display[i]-a.display[i]))),
      movement:frames.slice(1).map(f=>stats(idx.map(i=>Math.abs(f.display[i]-a.display[i]))))};
    const fmt=v=>Math.round(v*10000)/10000;
    console.log(key,values.map(v=>[v.display.mean,v.Natural.mean,v[passes[1]].mean,v.white].map(fmt).join('/')).join('   '));
  }
  const known=new Set(a.hits),steps=new Set(names.flight);
  const ceiling=frames.map(f=>{
    const added=f.hits.filter(i=>!known.has(i));
    return {hits:f.hits.length,steps:f.hits.filter(i=>steps.has(i)).length,added:added.length,
      locations:added.map(i=>[i%1024,Math.floor(i/1024)])};
  });
  const result={ids,passes,boxes,ceiling,flight:bands.map(x=>runs(x.indices)),groups,hashes:ids.map(k=>fileHash(path.resolve(root,k+'.json')))};
  fs.writeFileSync(path.resolve(root,receipt),JSON.stringify(result)+'\n');
  console.log(receipt,ceiling.map(({hits,steps,added})=>[hits,steps,added]));
  return result;
}
function verify(root,sp){
  const {ids,check,sources,passes,receipt,boxes}=sp;
  const data=read(path.resolve(root,receipt));
  for(const k of ['ids','passes','boxes'])assert.deepEqual(data[k],sp[k]);
  const list=ids.map((k,i)=>{
    const base=path.resolve(root,k);
    assert.equal(fileHash(base+'.json'),data.hashes[i]);
    const rec=read(base+'.json');
    for(const suffix of ['.png','.exr',...passes.map(p=>'-'+p+'.exr')])assert.equal(fileHash(base+suffix),rec.files[path.basename(base)+suffix]);
    return rec;
  });
  validate(ids,list,sources,check);
  assert.deepEqual(data.flight,masks(list[0]).rows.slice(0,4).map(x=>runs(x.indices)));
  return data;
}
const rect=(key,label,name,explain,boxes)=>({key,label,name,shapes:[{rect:boxes[key]}],explain});
function compare(root,time){
  const cfg=spec(time);
  const data=verify(root,cfg),{boxes,groups,ceiling,flight,ids}=data;
  const panel={secondary:true,folder:'.',controls:ids,notes:'OPENINGS.md'};
  const mark=(key,label,name,explain)=>rect(key,label,name,explain,boxes);
  if(time==='lamp'){
    const columns=ids.map((_,i)=>{
      const get=k=>groups[k].values[i];
      return ['t1','t2','t3','t4','flight','water','oak'].map(k=>get(k).display.mean.toFixed(2)).concat(
        [get('flight').Buoys.mean.toFixed(5),String(get('flight').white),String(ceiling[i].hits),String(ceiling[i].steps)]);
    });
    return {...panel,tag:'lamp-return',study:'water',series:'Thirteenth harbour · Dawn',
      title:'Power at the new sun angle',short:'Lamp at 21°',labels:['Grille off','One eighth','Full'],
      matches:[['Full light','0','2'],['Standby','0','1'],['Turn down','2','1']],
      sites:[{key:'flight',label:'Stair',name:'Four projected steps',shapes:flight.map(runs=>({runs})),
          explain:'The centre strips cover 9,214 pixels. The projection uses a flat surface. The actual waves bend the view.'},
        mark('slot','Colour','Blue between the two bright streaks','Look for the change in the turquoise just outside the white solar reflection.'),
        mark('stripe','Sun','Solar reflection','The count of near-white samples uses only the four projected strips. This box shows the full reflection.'),
        mark('oak','Oak','Wet plank near the observer','The display mean in this patch of wet oak moves by less than 0.04. It provides a control away from the beam.')],
      caption:'The sight in the brass gate admits the sun at 21°. The inspection lamp remains part of the buoy circuit. It can light the landing without changing the level of any of the three floats.',
      held:'Same camera, dawn sky, refracting water, fixed waves, hood and grille. The other lights stay on in all three views. The small opal runs at zero, one eighth and full strength.',
      look:'Watch the turquoise below the brightest band. Compare the lower two courses, then check whether the dry part of the landing or the wet dock has changed.',
      result:'I prefer full power. The deepest strip rises from 116 to 129 with a clear blue-green return. There is almost no gain on the first strip. The count of near-white samples rises from 109 to 111.',
      limit:'This does not make all four courses traceable from the dock. Small areas of the solar reflection already reach the print ceiling. The brightest pixels shift slightly with sampling and denoising.',
      next:'View the stair from above. Keep the lamp on for dawn and night, with all eight circuits dark by day.',
      readings:{title:'What the observer sees',columns,
        rows:['14 cm','35 cm','61 cm','93 cm','Stair','Open water','Wet oak','Buoys · stair','Near-white · stair','Ceiling · frame','Ceiling · stair'],
        note:'First seven rows are mean display levels, 0 to 255. Buoys is raw linear light. Near-white requires display lightness of at least 248. Ceiling counts pixels with any channel at the maximum in the 16-bit print.'}};
  }
  const survey=read(path.join(root,'lobe-1/solid-angle.json'));
  assert(survey.repeated<1e-6);
  const proof=survey.records.at(-1);
  assert(proof.every(r=>r.error<2e-10&&r.n===1048576));
  const columns=ids.map((_,i)=>{
    const get=k=>groups[k].values[i];
    return ['west','east','centre','scale','water','deck'].map(k=>get(k).display.mean.toFixed(2)).concat(
      ['west','east','centre'].map(k=>get(k).Natural.mean.toFixed(5)),['deck','front','east'].map(k=>proof[i?2:0].ratios[k][1].toFixed(3)));
  });
  const hour={day:'Day',dawn:'Dawn',night:'Night'}[time];
  const [title,result]={
    day:['Can the same sky give sharper glints?',
      'The upper shoulders gain three display levels apiece. The upper right retains its tiny solar glint. The centre of the star changes by less than one hundredth of a level.'],
    dawn:['Where does the pink of dawn go?',
      'The left shoulder gains 3.8 levels and the right gains 3.7. The water gains 1.3. The little brass reflection on the right pivot is still easy to find.'],
    night:['Can the glass catch the night sky?',
      'The left shoulder gains 3.7 levels. The right gains about one. The star changes by less than a tenth of a level. The change reads as a cool rim above the ivory.']
  }[time];
  return {...panel,tag:time==='day'?'sky-light':'sky-light-'+time,study:'sky',series:'Broken skylight · '+hour,
    title,short:hour+' skylight',labels:['Broad opening','Ten openings'],matches:[['Move the light','0','1']],result,
    sites:[mark('west','Left','The upper left shoulder','A cool patch of sky appears high on the curved glass. Watch the metal rail as well as the blue.'),
      mark('east','Right','The upper right shoulder','The square includes a tiny point of direct sun in daylight. A few bright samples dominate linear light here.'),
      mark('centre','Star','The jewel and its immediate surround','Compare the shape of the blue points and the shadowed background. The same power goes into the jewel.'),
      mark('water','Water','The central channel','Compare the colour under the ferry. The new openings apply to all rays, including reflections in the sea.')],
    caption:'Divide one broad patch of sky into ten patches of different widths and colours. Keep its total red, green and blue light integrated over the sphere.',
    held:'A single analytic component changes. The solar or lunar disc, physical cloud banks, waves, eight circuits, camera and 40 samples stay fixed.',
    look:'Check the two upper shoulders of the glass, then the darker water below the boat. The windows are far enough around the horizon to be outside the camera.',
    limit:'Equal totals over the sphere do not imply equal light on a surface. The three open-plane readings apply to this component of the sky alone. They exclude the harbour, cloud volumes and occlusion.',
    next:'Follow the reflected directions through the real fittings to see which openings are visible on the metal and glass.',
    readings:{title:'Curved glass and open planes',columns,
      rows:['Left shoulder','Right shoulder','Jewel','Ivory','Channel','Deck','Left · Natural','Right · Natural','Jewel · Natural','Plane · up','Plane · front','Plane · east'],
      note:'First six rows are mean display levels, 0 to 255. Natural is raw scene-linear light. The last three give the green irradiance ratio at open horizontal and vertical planes. The east face begins with very little light from this component.'}};
}
module.exports={compare,open,verify,meter,spec,validate,read,same,skip,rect,sample};
if(require.main===module)(async()=>{
  for(const time of process.argv.slice(3))await meter(process.argv[2],spec(time));
})().catch(e=>{console.error(e);process.exitCode=1;});
