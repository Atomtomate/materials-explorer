'use strict';
// A fixed aperture on the boat and a projected material mask on the dock.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {digest}=require('./layers.cjs');
const {opens,fixed}=require('./landing.cjs');
const file=(dir,key)=>fs.readFileSync(path.join(dir,key));
const data=(dir,key)=>JSON.parse(file(dir,key+'.json').toString('utf8').replace(/^\uFEFF/,''));
const base={secondary:true,study:'signal',notes:'LANDING.md',sources:[
  {title:'Area lights · Physically Based Rendering',url:'https://www.pbr-book.org/4ed/Light_Sources/Area_Lights',
    use:'Why the area, orientation and radiance of each luminous surface matter when replacing a window or moving a lamp.'},
  {title:'A better path tracer · Physically Based Rendering',url:'https://www.pbr-book.org/4ed/Light_Transport_I_Surface_Reflection/A_Better_Path_Tracer',
    use:'How a renderer samples a bright source and a glossy response. Counting open sightlines alone cannot predict a reflection.'}
]};

function frame(dir,name){
  const rec=data(dir,name);
  assert.equal(digest(file(dir,name+'.png')),rec.files[name+'.png']);
  assert(rec.lights.Cabin&&rec.lights.Pilot);
  assert.equal(rec.mood,'night');
  return rec;
}
function held(a,b,switches,exceptions=[]){
  for(const k of fixed)assert.deepEqual(a[k],b[k],k);
  const items=t=>t.craft.filter(key=>!switches.includes(key));
  assert.deepEqual(items(a),items(b));
  const edits=Object.keys({...a.source,...b.source}).filter(k=>a.source[k]!==b.source[k]);
  assert.deepEqual(edits.sort(),[...exceptions].sort());
}
function launch(root){
  const controls=['compass-1/night-windows','compass-2/night-boarding','compass-1/night-ports'];
  const names=['windows','boarding','ports'];
  const appearances=data(root,'compass-2/paired');
  const boxes={windows:[576,339,655,348],blueHull:[581,354,646,367],
    channel:[590,397,633,440],wideChannel:[570,391,653,457],chine:[588,363,639,372]};
  let initial;
  const columns=controls.map((key,i)=>{
    const dir=path.join(root,path.dirname(key)),name=path.basename(key),rec=frame(dir,name);
    if(!initial)initial=rec;
    held(initial,rec,names,i===1?['boarding.py','expose.py','fitting.py']:[]);
    assert.deepEqual(rec.fullSize,[1536,864]);assert.deepEqual(rec.clip,[660,388,1088,778]);
    const q=rec.parts.ferry.cabin;
    assert.equal(q.state,names[i]);
    assert(q.lit&&q.circuit==='Cabin'&&q.lightObjects===0&&q.navigation==='unchanged');
    for(let k=0;k<3;k++)assert(Math.abs(q.totalAreaRGB[k]-initial.parts.ferry.cabin.totalAreaRGB[k])<3e-7);
    const test=appearances.find(t=>t.case===q.state);
    assert(test.seed===rec.seed&&test.samples===rec.samples&&rec.samples===80&&rec.seed===1827);
    const c=opens(dir,name,rec,'Cabin'),n=opens(dir,name,rec,'Natural'),[w,h]=rec.size;
    for(const [label,[a,b,d,e]] of Object.entries(boxes)){
      const [x0,y0]=rec.clip;
      let total=0,sum=0,sky=0,bright=0,longest=0;
      for(let y=Math.floor(b*1.5)-y0;y<Math.ceil(e*1.5)-y0;y++){
        let run=0;
        for(let x=Math.floor(a*1.5)-x0;x<Math.ceil(d*1.5)-x0;x++){
          assert(x>=0&&y>=0&&x<w&&y<h);
          const j=x+w*y;
          total++;sum+=c[j];sky+=n[j];
          if(c[j]>.2){bright++;run++;longest=Math.max(longest,run)}else run=0;
        }
      }
      const reported=test.witnesses[label];
      assert(Math.abs(reported.meanY-sum/total)<1e-6&&Math.abs(reported.naturalY-sky/total)<1e-6);
      if(label==='chine'){
        const r=test.chineRuns;
        assert.deepEqual([total,bright,longest],[r.totalPixels,r.brightPixels,r.longestRowPx]);
      }
    }
    const a=test.witnesses;
    return [q.totalAreaY.toFixed(5),a.windows.meanY.toFixed(4),a.channel.meanY.toFixed(5),
      a.wideChannel.meanY.toFixed(5),a.chine.meanY.toFixed(6),test.chineRuns.brightPixels+' / 1,078',
      test.chineRuns.longestRowPx+' px'];
  });
  assert.deepEqual(columns.map(a=>a.at(-1)),['0 px','0 px','13 px']);
  return {...base,tag:'launch',folder:'.',controls,labels:['Windows alone','Recessed ovals','Four slats'],
    matches:[['Accepted lights','0','1'],['Reflection fault','2','1'],['First attempt','0','2']],
    title:'What lights the water under the ferry?',short:'Ferry lights',
    series:'Cabin · Night',
    caption:'Move one third of the cabin light from behind the seats into the fittings under the hull.',
    held:'Three 80-sample views at seed 1827. Same wake, metal, cabin, navigation lamps and camera. Each has the same emitting area times radiance, summed over windows and outlets.',
    look:'Check the warm streak between the two rear foils. Then switch to Four slats. Look just under the gold edge of the hull and follow its reflection into the channel.',
    result:'With three recessed ovals, the small water patch receives 65% more light from the ferry than it does with windows alone. The broader patch gains 30%. The four slats give an even brighter streak but show four bright bars under the boat.',
    limit:'One phase of the waves. The lamps behind the slats are hidden from the camera. The metal below them reflects the light back into view. A direct visibility check missed that route.',
    next:'Change the camera height or advance the wave before treating the relative gain as typical.',
    readings:{title:'Light from the Cabin circuit alone',
      rows:['Source area × Y','At windows','Channel','Wider channel','Lower hull','Bright pixels','Longest bright run'],
      columns,note:'Means use the unfiltered linear light group. Bright means above 0.20 in that group. The run is a contiguous horizontal stretch at 1,536 frame width. Source area times radiance compares the bare sources before the metal or glass.'}};
}

function petals(root){
  const folder='model-9',dir=path.join(root,folder);
  const proof=data(dir,'lamp'),masks=data(dir,'dock-mask');
  assert.equal(proof.mask,digest(file(dir,'dock-mask.bin')));
  const labels=['No outlets','Downward slots','Slots and side facets'];
  const variants=['solid','slits','side'];
  const controls=variants.map(t=>'night-'+t);
  const baseCase=frame(dir,controls[0]);
  const columns=variants.map((key,i)=>{
    const t=proof.frames[key],r=frame(dir,controls[i]);
    held(baseCase,r,['footlight','shaded','petals','blindpetals']);
    assert.deepEqual(t.files,r.files);
    assert.equal(digest(file(dir,t.name+'-Pilot.exr')),r.files[t.name+'-Pilot.exr']);
    assert.equal(r.samples,72);assert.equal(r.seed,1827);
    assert.equal(t.receiver.bloom.pilot.n,masks.counts.bloom);
    const d=t.receiver;
    return [t.petals.total.toFixed(5),...[d.bloom,d.leaves,d.rope,d.deck,d.inside].map(x=>x.pilot.mean.toFixed(6)),
       d.bloom.display.mean.toFixed(1),d.rope.display.mean.toFixed(1)];
  });
  assert.deepEqual(columns.map(a=>a[6]),['86.9','87.3','97.5']);
  return {...base,tag:'petals',folder,controls,labels,
    matches:[['Side facets','1','2'],['Downward light','0','1'],['Combined change','0','2']],
    title:'Can the work lamp reach the daisies?',short:'The lamp and the flowers',
    series:'Pilot · Night',
    caption:'Keep the light budget. Send some of the light under the shade, then a smaller part across the flower heads.',
    held:'Exactly the same 1,536-wide framing, seed 1827, material positions and 72 samples. Three slots take 24% of the original source. Six side facets receive a further 8.5%.',
    look:'Look just left of the post. Both white flowers under the lamp catch a warm edge. The slots alone colour the rope and stems but miss most of the petals.',
    result:'The original 2,622 flower pixels average 86.9 display levels. The downward slots alone give 87.3. The added side openings lift that to 97.5. Light on the rope barely changes between the last two.',
    limit:'The warm edge belongs to a few flowers. Most of the floor stays dark. The direct rays do not pass through the locker. Bounces still reach the interior.',
    next:'Test the reflected light of the opal clock and the departure board opposite the signal.',
    readings:{title:'Light reaching the landing',rows:['Source area × strength','Flower heads','Leaves','Rope','Planks','Locker interior','Flowers on screen','Rope on screen'],
      columns,note:'Five linear Y measurements use only Pilot. The last two are mean display levels out of 255 with all eight circuits. A fixed camera ray identifies the first material at each pixel centre. The interior has a separate fixed rectangle.'}};
}

function departure(root){
  const folder='berth-2',dir=path.join(root,folder);
  const proof=data(dir,'lamp');
  assert.equal(proof.mask,digest(file(path.join(root,'model-9'),'dock-mask.bin')));
  const labels=['Dark board','Lit board'];
  const variants=['boardoff','departure'];
  const controls=variants.map(t=>'night-'+t);
  const first=frame(dir,controls[0]);
  const columns=variants.map((key,i)=>{
    const t=proof.frames[key],r=frame(dir,controls[i]);
    held(first,r,['boardoff','departure']);
    assert.deepEqual(t.files,r.files);
    assert.deepEqual(t.departure,r.parts.departure);
    assert.equal(t.departure.lit,!!i);
    for(const light of ['Pilot','Natural']){
      const name=t.name+'-'+light+'.exr';
      assert.equal(digest(file(dir,name)),r.files[name]);
    }
    assert.equal(r.samples,72);assert.equal(r.seed,1827);
    const d=t.receiver;
    assert.equal(d.bloom.pilot.n,2622);assert.equal(d.inside.pilot.n,5720);
    return [t.departure.bareAreaStrength.toFixed(5),...[d.bloom,d.leaves,d.rope,d.deck,d.enamel,d.inside].map(x=>x.pilot.mean.toFixed(6)),
       d.bloom.display.mean.toFixed(1),d.rope.display.mean.toFixed(1),d.inside.display.mean.toFixed(2)];
  });
  assert.deepEqual(columns.map(a=>a[7]),['96.3','106.2']);
  return {...base,tag:'departure',folder,controls,labels,
    matches:[['Opal glass','0','1']],
    title:'What does the departure board light?',short:'The clock behind you',
    series:'Pilot · Night',
    caption:'Light the opal clock and the ferry board behind the observer. Look for their reflection on the blue signal and the barrel at the left.',
    held:'Both housings stay in the same place. Each frame uses 72 samples from seed 1827. The work lamp keeps its downward slots and the six outlets facing the flowers.',
    look:'Watch the little brass cap above the oil glass and the lip of the barrel. Follow the red edge down the timber beside the work lamp. Check the spool inside the locker.',
    result:'With the clock and board on, the Pilot contribution rises by 63% on the daisies and 61% along the rope. The average print level of the flowers rises from 96 to 106. The box interior changes by less than a tenth of a display level.',
    limit:'Both faces consume additional power. Even with this extra light the wet planks remain dark. A small change in the average inside the locker can hide a brighter edge.',
    next:'Try a weak light under the mooring cleat and check whether it reflects from the wet wood.',
    readings:{title:'What changed on the landing',rows:['Board area × strength','Flower heads','Leaves','Rope','Planks','Enamel','Locker interior','Flowers on screen','Rope on screen','Interior on screen'],
      columns,note:'Six scene-linear Y readings isolate the Pilot circuit. The final three rows measure all sources on the 0–255 display scale. The flowers cover 2,622 fixed pixels. A rectangle inside the locker covers 5,720 pixels.'}};
}
module.exports={launch,petals,departure,held,frame};
