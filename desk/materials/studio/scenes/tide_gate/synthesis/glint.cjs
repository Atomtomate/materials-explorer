'use strict';
// node glint.cjs path/to/model-4/dawn.json path/to/model-5/dawn.json
// Compare physical group energy and its spatial concentration. No exposure edits.
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict');
const {digest,sourceSet,weights,planes,round}=require('./groups.cjs');
// Post hoc rectangles in the 1024 x 576 draft, upper left inclusive.
const boxes={inner:[864,345,911,496],main:[840,330,928,512],wide:[800,315,944,576]};

function inspect(file) {
  const d=JSON.parse(fs.readFileSync(file,'utf8'));
  assert.equal(d.mood,'dawn');
  assert.deepEqual(d.camera,[[0,-3.4,1.64],[0,15,1.8608],32]);
  const [w,h]=d.size,N=w*h;
  assert.equal(w*9,h*16);
  const a=planes(file,d,path.basename(file,'.json')+'-Natural');
  const [sx,sy,sz]=d.natural.direction,norm=Math.hypot(sx,sy,sz);
  const focal=w*32/36,pitch=(d.camera[1][2]-d.camera[0][2])/(d.camera[1][1]-d.camera[0][1]);
  const c=1/Math.hypot(1,pitch),s=c*pitch;
  const disc=Math.cos(d.natural.angle*Math.PI/360);
  const regions=Object.fromEntries([...Object.keys(boxes),'disc'].map(n=>[n,{count:0,sum:0}]));
  const values=new Float64Array(N);
  let total=0;
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
    const t=y*w+x;
    const value=weights[0]*a[0][t]+weights[1]*a[1][t]+weights[2]*a[2][t];
    assert(Number.isFinite(value));
    values[t]=value;total+=value;
    const px=x+.5,py=y+.5,u=(px-w/2)/focal,v=(h/2-py)/focal;
    const cos=(sx*u+sy*(c-v*s)+sz*(s+v*c))/(Math.sqrt(1+u*u+v*v)*norm);
    if(cos>=disc) {regions.disc.count++;regions.disc.sum+=value;}
    for(const key of Object.keys(boxes)) {
      const [x0,y0,x1,y1]=boxes[key];
      const i=px*1024/w,j=py*576/h;
      if(i>=x0&&j>=y0&&i<x1&&j<y1) {regions[key].count++;regions[key].sum+=value;}
    }
  }
  values.sort();
  for(const key of Object.keys(regions)) {
    const {count,sum}=regions[key];
    regions[key]={pixels:count,share:round(sum/total),contribution:round(sum/N),
      meanElsewhere:round((total-sum)/(N-count))};
  }
  const brightest=values.slice(-Math.ceil(N/1000));
  return {run:path.basename(path.dirname(file)),receipt:digest(file),sourceSet:sourceSet(d.source),
    size:d.size,seed:d.seed,samples:d.samples,exposure:d.exposure,volumeBounces:d.volumeBounces,
    environment:d.natural.environment,sun:[d.natural.azimuth,d.natural.elevation,d.natural.energy,d.natural.angle],
    mean:round(total/N),median:round((values[Math.floor((N-1)/2)]+values[Math.floor(N/2)])/2),
    topPixels:brightest.length,topShare:round(brightest.reduce((a,b)=>a+b,0)/total),regions};
}
if(require.main===module) {
  const files=process.argv.slice(2);
  assert(files.length,'Supply at least one full dawn receipt');
  console.log(JSON.stringify({boxes,results:files.map(inspect)},null,2));
}
module.exports={inspect,boxes};
