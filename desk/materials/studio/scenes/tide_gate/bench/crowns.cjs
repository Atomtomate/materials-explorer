'use strict';
// Four glass recipes. The labels change from one shuffled sitting to the next.
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const {digest}=require('./layers.cjs');

function filtered(png){
  const keep=[],idat=[];
  assert.equal(png.subarray(0,8).toString('hex'),'89504e470d0a1a0a');
  let i=8;
  while(i<png.length){
    const len=png.readUInt32BE(i),name=png.toString('ascii',i+4,i+8);
    if(name==='IDAT')idat.push(png.subarray(i+8,i+8+len));
    else if(['IHDR','sRGB','gAMA','cHRM'].includes(name))keep.push(png.subarray(i,i+12+len));
    i+=12+len;
  }
  assert.equal(i,png.length);
  const bytes=require('node:zlib').inflateSync(Buffer.concat(idat));
  assert.equal(bytes.length,432*(1+6*448));
  return digest(Buffer.concat([...keep,bytes]));
}

const words={
  day:['Day','The points against pale stone',
    'Look between the northern arms and above the left end of the horizontal rail. Compare the small pale tick marks on the arc.',
    'The cool back darkens the gaps by almost 17 levels and the core by less than one. The edge goes from a six-level change to a twenty-one-level change. I find the points easier to count. The two cool treatments nearly tie here.'],
  dawn:['Dawn','A catch of sunlight',
    'Look for a reflection beneath the bar at the right pivot. Switch between the two cool recipes. The back stays the same while one bevel per octant turns.',
    'Nine of the eleven marked pixels pass 220 with the return. Without it none do. At the revised 21° dawn the return still lights nine pixels in a separate close view with the new brass arc.'],
  night:['Night','Two reflections beside the ivory',
    'Check the base of the crescent, the spaces between the arms and the edge of the star. Watch for a faint echo beneath the white tips.',
    'The cool back lowers the gaps by ten levels. The core stays within one tenth of a level. The return adds a point at the foot of the crescent. Other reviewers preferred the quieter edge without it. I would keep the same glass through all three hours.']
};

function compare(root,time){
  const source=path.resolve(root,'../glass'),folder='../glass/lock9/frames';
  const file=key=>fs.readFileSync(path.join(source,key));
  const read=key=>JSON.parse(file(key+'.json'));
  const key=read('blind/key').hours[time],m=read('lock9/metrics');
  const sites=read('lock9/sites'),{rows}=sites;
  assert.equal(digest(file('lock9/sites.json')),m.validation.sitesSha256);
  const versions=['clear','paired','cool','octant'];
  const labels=['Clear','Cool + return','Cool back','Clear + return'];
  const controls=versions.map(t=>t+'/'+time),blind={};
  let reference;
  const columns=versions.map((kind,i)=>{
    const entries=Object.entries(key).filter(([,v])=>v.treatment===kind);
    assert.equal(entries.length,1);
    const [[letter,seal]]=entries,dir='lock9/frames/'+kind+'/';
    blind[letter]=String(i);
    const stem=dir+time,r=read(stem),x=m.hours[time][kind];
    assert.equal(x.receipt,seal.receiptSha256);
    assert.equal(digest(file(stem+'.json')),seal.receiptSha256);
    // The shuffled PNGs omit identifying text and use uniform compression.
    assert.equal(filtered(file(stem+'.png')),filtered(file('blind/'+time+'/'+letter+'.png')));
    assert.equal(digest(file('blind/'+time+'/'+letter+'.png')),seal.pngSha256);
    for(const [name,sha] of Object.entries(r.files))assert.equal(digest(file(dir+name)),sha,name);
    assert.deepEqual([r.seed,r.samples,r.size,r.clip,r.mood],[1827,64,[448,432],[60,0,508,432],time]);
    reference=reference||r;
    for(const k of ['camera','natural','lights','device','version','fittings','craft','exposure','volumeBounces','clampIndirect']){
      assert.deepEqual(r[k],reference[k],k);
    }
    const {core,gaps,blueBeyond}=x.display,patch=x.reflection.eastReturn;
    assert.deepEqual([core.count,gaps.count,blueBeyond.count,patch.count],[135,1416,955,11]);
    return [core.meanY,gaps.meanY,x.edge.riseY,x.edge.rgbDistance,blueBeyond.meanBR,
      x.reflection.left.p99,x.reflection.right.p99,patch.peak].map(n=>n.toFixed(1)).concat(String(patch.above220));
  });
  assert.deepEqual(Object.keys(blind).sort(),['A','B','C','D']);
  if(time==='dawn'){
    assert.deepEqual(columns.map(c=>c[8]),['0','9','0','9']);
    const edge=read('lock12/edge/dawn'),probe=read('lock12/proof').crop;
    assert.equal(digest(file('lock12/edge/dawn.json')),probe.receipt);
    assert.equal(digest(file('lock12/edge/dawn.png')),edge.files['dawn.png']);
    assert.equal(edge.natural.azimuth,21);
    assert.equal(probe.returnFace.count,11);
  }
  const [hour,title,look,result]=words[time];
  const mark=(key,label,name,explain)=>{
    const runs=rows[key].map(([y,l,r])=>[l,y,r-l]);
    const n=runs.reduce((a,r)=>a+r[2],0);
    for(const [x,y,w] of runs)assert(x>=0&&x+w<=448&&y>=0&&y<432&&w>0);
    return {key:key.toLowerCase(),label,name:name+' · '+n.toLocaleString('en-US')+' pixels',
      shapes:[{runs}],explain};
  };
  return {tag:time==='day'?'globe':'globe-'+time,study:'glass',secondary:true,folder,controls,labels,blind,
    title,short:hour+' glass',series:'Four crowns · '+hour,notes:'glass/blind9/README.md',
    matches:[['Both changes','0','1'],['Rear surface','0','2'],['One bevel','2','1'],['Bevel alone','0','3']],
    sites:[mark('gaps','Gaps','Spaces between rays','The gap is the view through clear space between the eight points. Watch what happens to the distant cliff.'),
      mark('core','Centre','Centre of the star','Use the same 135 pixel centres across all four recipes.'),
      mark('eastReturn','Bevel','By the pivot','One narrow face returns an image of the sun at dawn. The mask stays fixed for the three hours.'),
      mark('blueBeyond','Points','Just beyond the tips','The colour reading here subtracts red from blue.')],
    caption:'Hold the 55° shoulders and front window fixed. Try the pale blue back and the narrow return cut separately, then together.',
    held:'A 16 mm hollow crown carries 15 fixed droplets. All four versions use the same hour, armature, kite, projection, 64 samples and seed 1827. The crop is 448 × 432 pixels.',
    look,result,
    limit:'These four prints share the earlier brass arc and camera position. Their dawn uses a 22.5° bearing. There is one random seed. The back treatment changes a surface and does not model absorption in the full 16 mm thickness.',
    next:'Inspect the same pair at another hour. In the complete harbour look for any second reflection on the fine divisions.',
    readings:{title:'What changed inside the crown',columns,rows:['Core','Gaps','Edge contrast','Edge colour distance',
      'Blue − red at tips','Left · 99th pct.','Right · 99th pct.','Bevel peak','Bevel above 220'],
      note:'Display lightness uses a 0–255 scale. Edge contrast measures the change from just outside to just inside a point. Colour distance measures the separation of the two mean RGB values. The last line counts pixels on the eleven-pixel return.'}};
}
module.exports={compare};
