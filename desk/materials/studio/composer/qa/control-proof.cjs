'use strict';
// Pixel evidence complements the visual review. Only sample inside the dial,
// so a bright flywheel cannot win the search for the direction of the hand.
const path=require('node:path');
const assert=require('node:assert/strict');
const sharp=require('sharp');
const I=require('../../library/scenes/engine.js');
const S=require('../../library/runtime.js');
const R=require('../scene-renderer.cjs');
const {work,write,sha}=require('../store.cjs');

const mean=values=>values.reduce((sum,n)=>sum+n,0)/values.length;
function measure(buf){
  function light(a,r){
    const t=a*Math.PI/180;
    const x=Math.floor(48+Math.sin(t)*r*96/94),y=Math.floor(24-Math.cos(t)*r*96/94);
    return buf[x+y*96];
  }
  const beam=a=>mean([4,5,6,7,8,9,10,11,12].map(r=>light(a,r)));
  const directions=Array.from({length:360},(_,i)=>i-180);
  const brightest=directions.reduce((a,b)=>beam(a)>beam(b)?a:b);
  const stops=[-135,135].map(a=>Math.max(...[13,13.66,14].map(r=>light(a,r))));
  const field=mean(directions.map(beam));
  return {brightest,hand:Math.round(beam(40.5)),stops,field:Math.round(field)};
}
async function run(){
  const cases=I.matrix(),controller=new AbortController(),rows=[],tiles=[];
  const settings=S.settings({width:96});
  for(const [i,spec] of cases.entries()){
    const id=I.matrixId(spec);
    assert.ok(S.bundled(spec),id+' is absent from the bundled gallery');
    const {receipt,data}=await R.frame(spec,settings,controller.signal);
    assert.equal(receipt.cached,true);
    assert.equal(receipt.sha256,sha(data));
    const {data:buf,info}=await sharp(data).greyscale().raw().toBuffer({resolveWithObject:true});
    assert.deepEqual([info.width,info.height],[96,48]);
    const reading=measure(buf);
    rows.push({id,...reading,sha256:receipt.sha256});
    tiles.push({input:data,left:8+104*(i%4),top:8+56*Math.floor(i/4)});
  }
  const sheet=await sharp({create:{width:424,height:288,channels:3,background:'#25342e'}})
    .composite(tiles).png().toBuffer();
  write(path.join(work,'control-proof.png'),sheet);
  write(path.join(work,'control-proof.json'),JSON.stringify(rows,null,2)+'\n');
  console.table(rows.map(({sha256,...row})=>row));
  assert.equal(rows.length,20);
  assert.equal(new Set(rows.map(r=>r.sha256)).size,20);
  for(const row of rows){
    assert.ok(Math.abs(row.brightest-40.5)<6,row.id+' hand direction');
    assert.ok(row.hand>row.field+50,row.id+' hand contrast');
    assert.ok(Math.min(...row.stops)>row.field+45,row.id+' stops contrast');
  }
  console.log('20 control images reviewed at 96 × 48. Readings are clockwise from twelve.');
}
run().catch(error=>{console.error(error);process.exitCode=1});
