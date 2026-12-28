'use strict';
// node banks.cjs /path/to/air/reach
// Compare peak displacement to change in relative height above the clear image.
const {load,at}=require('../air/reach/meter.cjs');
const window=require('../air/reach/windows.json').wallProfiles.right;
const path=require('node:path');
const assert=require('node:assert/strict');
const {round,digest}=require('./groups.cjs');
const sum=v=>v.reduce((a,b)=>a+b,0);

function movement(a,b) {
  function row(items,weights){
    const total=sum(weights.map(v=>v.height));
    assert(total>0);
    return sum(items.map((v,i)=>v.y*weights[i].height))/total;
  }
  const ca=row(a,a),db=row(b,b);
  const oldWeights=row(b,a)-ca,newWeights=db-row(a,b);
  const position=(oldWeights+newWeights)/2;
  const change=db-ca;
  return {before:ca,after:db,change,oldWeights,newWeights,position,weight:change-position};
}

function inspect(root){
  const read=(sub,tag)=>{
    const dir=path.join(root,sub),frame=load(dir,tag);
    const receipt=digest(path.join(dir,tag+'.json'));
    const record=JSON.parse(require('node:fs').readFileSync(path.join(dir,tag+'.json'),'utf8'));
    return {...frame,receipt,record};
  };
  const clear=read('final','day-open-inlet-off-1827-24');
  const name='day-wind-inlet-off-1827-24';
  const [a,b]=['C','D'].map(k=>read('attempts/'+k+'/frames',name));
  const guard=({record:m})=>{
    const {parts:{air,...parts},variantHash,secondsAfterQueue,wallIncludingQueue,files,...held}=m;
    return {parts,...held};
  };
  assert.deepEqual(guard(a),guard(b));
  assert.notEqual(a.record.variantHash,b.record.variantHash);
  for(const k of ['camera','rect','device','seed','samples','natural','lights','source','hostLock','driver'])
    assert.deepEqual(a.record[k],clear.record[k],k);
  const [,top,,bottom]=window;
  const sample=(frame,left)=>{
    const values=[];
    for(let x=left;x<left+48;x+=8){
      let peak={height:0,y:null,x:x+4};
      for(let y=top;y<bottom;y+=6){
        const box=[x,y,x+8,y+6];
        const height=at(frame,box).blocks-at(clear,box).blocks;
        if(height>peak.height)peak={height,y:y+3,x:x+4};
      }
      assert(peak.height>0);
      values.push(peak);
    }
    return values;
  };
  const result={receipts:[clear.receipt,a.receipt,b.receipt],variants:[a.record.variantHash,b.record.variantHash]};
  for(const [flank,x] of [['inner',1336],['outer',1432]]){
    const C=sample(a,x),D=sample(b,x);
    result[flank]={C,D,...movement(C,D)};
  }
  return JSON.parse(JSON.stringify(result,(_,v)=>typeof v==='number'?round(v):v));
}
if(require.main===module)console.log(JSON.stringify(inspect(process.argv[2]),null,2));
module.exports={movement,inspect};
