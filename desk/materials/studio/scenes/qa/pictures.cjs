'use strict';
// A review board can use either a partially rendered day on an explicitly
// named stage, or one complete installed edition. Do not mix the two.
const assert=require('node:assert/strict');
const path=require('node:path');
const fs=require('node:fs');
const S=require('../trial/stage.cjs');
const root=path.resolve(__dirname,'..');
const base=path.resolve(process.env.STAR_GLASS_CACHE||path.join(root,'../.work/star-glass'));
function review(label){
  const stage=label===undefined?null:S.get(label);
  const screens=path.join(stage?.dir||base,'screens');
  let common;
  function locate(set,id){
    assert(/^\d{4}-(on|off)$/.test(id));
    if(stage&&['physical','print','atelier'].includes(set)){
      const stem=path.join(stage.dir,'final',id);
      const record=S.json(stem+'.json');
      const {plan,pass,guideSHA256,ink}=record;
      assert.equal(plan.stageSHA256,stage.record.stageSHA256);
      assert.equal(plan.frame,id);
      assert.equal(plan.profile,'final');
      assert.deepEqual(pass.fixed,stage.record.fixed);
      const style={guideSHA256,ink,device:pass.device,renderer:pass.renderer,samples:plan.samples};
      common??=style;
      assert.deepEqual(style,common,'Different rendering settings on the same board');
      if(set==='physical')return [stem+'.png',record.pngSHA256];
      if(set==='print')return [stem+'-paint.png',record.printSHA256];
      return [stem+'.webp',record.webpSHA256];
    }
    assert(['paintings','frames','atelier'].includes(set));
    const file=path.join(root,set,id+'.webp');
    const data=require('../'+set+'/index.json');
    return [file,(data.frames||data.pictures)[id].webpSHA256];
  }
  function picture(set,id){
    const [filename,digest]=locate(set,id);
    const bytes=fs.readFileSync(filename);
    assert.equal(S.hash(bytes),digest,'Picture differs from its manifest: '+filename);
    return {filename,bytes};
  }
  return {screens,picture};
}
module.exports={review};
