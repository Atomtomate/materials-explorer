'use strict';
// A display-referred measurement. It deliberately samples the encoded WebP in
// the study, after the compositor, highlight roll-off, denoising and compression.
const assert=require('node:assert/strict');
const sharp=require('node:module').createRequire(require.resolve('../../composer/package.json'))('sharp');
function meter(width=1664){
  const height=width*9/16;
  const scale=v=>Math.round(v*width/1664);
  const patches=[
    ['Window',1496,34],
    ['Star glass',325,177],
    ['Brass',278,546],
    ['Walnut',690,652],
    ['Atlas',1248,680]
  ].map(([name,x,y])=>({name,x:scale(x),y:scale(y),w:scale(96),h:scale(48)}));
  const linear=Array.from({length:256},(_,x)=>{
    const u=x/255;
    return u<=.04045?u/12.92:((u+.055)/1.055)**2.4;
  });
  async function sample(bytes){
    const {data,info}=await sharp(bytes).removeAlpha().toColourspace('srgb').raw().toBuffer({resolveWithObject:true});
    assert.equal(info.width,width);
    assert.equal(info.height,height);
    assert.equal(info.channels,3);
    return patches.map(({x,y,w,h})=>{
      assert(x>=0&&y>=0&&x+w<=width&&y+h<=height);
      let sum=0;
      for(let v=y;v<y+h;v++) for(let u=x;u<x+w;u++){
        const i=3*(v*width+u);
        sum+=.2126*linear[data[i]]+.7152*linear[data[i+1]]+.0722*linear[data[i+2]];
      }
      return Number((100*sum/(w*h)).toFixed(4));
    });
  }
  async function script(encoded){
    const values={};
    for(const [name,bytes] of encoded) values[name]=await sample(bytes);
    const object=JSON.stringify({width,height,patches,values},null,2);
    return '// Generated with the display frames by node scenes/cli.cjs pack.\n'+
      '(function(data){\n  if(typeof module==="object"&&module.exports) module.exports=data;\n'+
      '  else globalThis.StarGlassSamples=data;\n})('+object+');\n';
  }
  return {sample,script};
}
module.exports={meter,...meter()};
