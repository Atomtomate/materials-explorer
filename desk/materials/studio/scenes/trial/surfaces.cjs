'use strict';
// A single frame's uncompressed Cycles normal and depth passes, world space,
// one float per component. Used only while making the physical room prints.
const fs=require('node:fs');
const assert=require('node:assert/strict');

function read(file,w,h){
  const buf=fs.readFileSync(file);
  const u32=t=>buf.readUInt32LE(t);
  const i32=t=>buf.readInt32LE(t);
  const f32=t=>buf.readFloatLE(t);
  let p=8;
  function word(){
    const to=buf.indexOf(0,p);
    assert(to>=p&&to-p<257);
    const s=buf.toString('ascii',p,to);p=to+1;
    return s;
  }
  assert.equal(u32(0),20000630);
  assert.equal(u32(4)&0xff,2);
  const multipart=(u32(4)&0x1000)!==0;
  const parts=[];
  do{
  const channels=[];
  let bounds=false,raw=false;
  while(p<buf.length){
    const name=word();if(!name)break;
    const type=word();
    const length=u32(p);
    p+=4;
    const end=p+length;
    assert(end<=buf.length);
    if(type==='chlist'&&name==='channels'){
      while(p<end){
        const label=word();if(!label)break;
        assert.equal(i32(p),2);
        assert.equal(i32(p+8),1);assert.equal(i32(p+12),1);
        p+=16;
        channels.push(label);
      }
    }
    if(name==='compression')raw=buf[p]===0;
    if(name==='dataWindow'){
      assert.deepEqual([i32(p),i32(p+4),i32(p+8),i32(p+12)],[0,0,w-1,h-1]);
      bounds=true;
    }
    p=end;
  }
  assert(raw&&bounds&&channels.length>0&&channels.length<=4,'Expected raw channels');
  parts.push(channels);
  }while(multipart&&buf[p]!==0);
  if(multipart)p++;
  assert.equal(parts.flat().length,4);
  const channels=parts.flat();
  const planes={};
  for(let name of channels)planes[name]=new Float32Array(w*h);
  const seen=new Set();
  for(let j=0;j<h*parts.length;++j){
    let pos=Number(buf.readBigUInt64LE(p+j*8));
    const part=multipart?u32(pos):0;
    if(multipart)pos+=4;
    assert(part<parts.length);
    const channels=parts[part];
    const y=i32(pos);
    assert(y>=0&&y<h&&!seen.has(part*h+y));
    seen.add(part*h+y);
    assert.equal(u32(pos+4),w*4*channels.length);
    pos+=8;
    for(const name of channels){
      const data=planes[name],to=y*w;
      for(let x=0;x<w;x++,pos+=4)data[to+x]=f32(pos);
    }
  }
  return planes;
}
module.exports={read};
