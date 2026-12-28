'use strict';
// See receiver.py. The factor of two on Z is the encoding of the test swatch.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {read}=require('../../trial/surfaces.cjs');
const {stats}=require('./mosaic.cjs');

function test(dir){
  const w=384,h=216,p=read(path.join(dir,'receiver.exr'),w,h);
  const errors=Array.from({length:3},()=>[]);
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
    const expected=[1+(x+.5-w/2)*2/w,1+(h/2-y-.5)*2/w,(1-.431)*.5];
    for(const [ch,c] of [...'RGB'].entries()){
      const code=p['Linear.'+c][y*w+x];
      const delta=Math.abs(code-expected[ch])*(ch===2?2:1);
      errors[ch].push(delta);
    }
  }
  const axes=Object.fromEntries(['x','y','z'].map((name,i)=>[name,stats(errors[i])]));
  assert(axes.x.max<.003 && axes.y.max<.003 && axes.z.max<.00002);
  const meta=path.join(dir,'receiver.json');
  const result={size:[w,h],device:fs.existsSync(meta)?JSON.parse(fs.readFileSync(meta)).device:null,
    measurement:'Absolute difference in metres from the centre of each pixel',axes};
  fs.writeFileSync(path.join(dir,'receiver-check.json'),JSON.stringify(result,null,2)+'\n');
  console.log(axes.x.n,'pixels, peak error in millimetres',
    Object.values(axes).map(v=>(v.max*1000).toFixed(4)));
}
if(require.main===module)test(process.argv[2]);
module.exports={test};
