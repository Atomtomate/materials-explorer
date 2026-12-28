'use strict';
// Optional comparison with T0's full-frame preview. Never substitute it for
// a pair member. Grouped passes and object insertion order can change samples.
const assert=require('node:assert/strict');
const path=require('node:path');
const {read}=require('../../../trial/surfaces.cjs');
const {frame,hash,json}=require('./measure.cjs');

function crosscheck(dir,model,mood){
  const scene=path.join(model,mood);
  const rec=json(scene+'.json');
  const box=frame(path.join(dir,'frames'),'harbour-base-'+mood+'-5-1827');
  assert.equal(hash(scene+'.exr'),rec.files[mood+'.exr']);
  for(const key of ['mood','size','camera','device','seed','samples','volumeBounces','lights',
                    'natural','version','clampIndirect','exposure'])
    assert.deepEqual(box.rec[key],rec[key],key);
  assert.deepEqual({...box.rec.source,'sky/module.py':box.rec.studySource['module.py']},rec.source);
  const rgb=read(scene+'.exr',...rec.size);
  const [l,t]=box.rec.crop;
  let crop=0,full=0,diff=0;
  const n=box.w*box.h;
  for(let y=0;y<box.h;y++)for(let x=0;x<box.w;x++){
    const i=x+y*box.w, j=x+l+(y+t)*rec.size[0];
    let a=0,b=0;
    for(const [k,w] of [.2126,.7152,.0722].entries()){
      a+=w*box.passes.combined[k][i];
      b+=w*rgb['Linear.'+'RGB'[k]][j];
    }
    crop+=a;full+=b;diff+=Math.abs(a-b);
  }
  return {cropY:crop/n,modelY:full/n,relativeChange:crop/full-1,meanAbsoluteDelta:diff/n,
          fullEXR:rec.files[mood+'.exr']};
}
module.exports={crosscheck};
if(require.main===module){
  const [dir,model,...moods]=process.argv.slice(2);
  if(!dir||!model)throw Error('Pass scratch root and model-3 directory, optionally moods.');
  for(const m of moods.length?moods:['day','dawn','night'])console.log(m,crosscheck(dir,model,m));
}
