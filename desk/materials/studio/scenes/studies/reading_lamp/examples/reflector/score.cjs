'use strict';
// A single observed handling mark. Measure its local sharpness along the
// predicted direction first, before fitting slopes anywhere in an image.
const {image,resolve}=require('./brass.cjs');
const {hash}=require('./source.cjs');
const fs=require('node:fs');
const assert=require('node:assert/strict');
const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;
const gray=([r,g,b])=>.2126*r+.7152*g+.0722*b;
const fix=x=>+x.toFixed(3);
function strength(im,x,y,slope=-.14,L=17){
  const values=[];
  for(let i=0;i<L;i++){
    const u=x+i*slope;
    const Y=j=>gray(im.sample(u+j,y+i));
    values.push(Y(0)-.5*(Y(-3)+Y(3)));
  }
  return mean(values);
}

function scan(im){
  // The range covers the same two windows and a patch of crown on all
  // convex blanks. Limit slopes and length before looking for a mark.
  const peaks=[];
  for(let y=670;y<783;y+=2)for(let x=704;x<893;x++){
    if(y>=757&&x<750)continue;
    let best=-1e9,q=0;
    for(const k of [-.22,-.14,-.06,.02,.1]){
      const v=strength(im,x+.5,y+.5,k);
      if(v>best){best=v;q=k;}
    }
    peaks.push([fix(best),x,y,q]);
  }
  peaks.sort((a,b)=>b[0]-a[0]);
  return {fixed:fix(strength(im,801.0,736.5)),p95:peaks[Math.floor(.05*peaks.length)][0],peak:peaks[0]};
}
async function main(){
  const raw=!process.argv.includes('--saved');
  const names=process.argv.slice(2).filter(s=>!s.startsWith('--'));
  for(const name of names){
    assert(/^[a-z0-9-]+-part-[a-z]+$/.test(name));
    const file=resolve(name,!raw);
    if(raw){
      const m=JSON.parse(fs.readFileSync(file.slice(0,-4)+'.json','utf8'));
      assert.deepEqual(m.rect,[1336,266,268,190]);
      assert.equal(m.pngSHA256,hash(fs.readFileSync(file)));
    }
    console.log(name,scan(await image(file)));
  }
}
module.exports={strength,scan};
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1;});
