'use strict';
// A second numerical layer. Historical ray traces keep their original bytes.
// Ordinary use reads only compact files and never launches a renderer.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const evidence=path.join(__dirname,'evidence');
const disk=path.join(evidence,'sweep.js');
const folder=path.resolve(__dirname,'../../../../../.work/study-reading_lamp/reflector/paths');
require('./evidence/returns.js');
const first=globalThis.bentLight;
const [mode,...keys]=process.argv.slice(2);
assert([undefined,'--inspect','--publish'].includes(mode));
function record(name){
  assert(/^[a-z]+$/.test(name));
  const {name:light,candidates,direct,rows}=JSON.parse(fs.readFileSync(path.join(folder,'bend-'+name+'.json'),'utf8'));
  assert.equal(light,'Rim.001');
  const flat=rows.map(([z,data])=>{
    assert.equal(data.length,1);
    const [[a,b,count]]=data;
    return [z,...a,...b,count];
  });
  return {candidates,direct,rows:flat};
}
function sweep(key,m){
  assert.equal(m.direct,m.rows.reduce((a,p)=>a+p[5],0));
  assert(m.candidates>=m.direct&&m.rows.length>=12);
  for(const [z,x,y,X,Y,count] of m.rows){
    assert(z>4&&z<32);
    assert(x>700&&X<994&&X>=x);
    assert(y>623&&Y<889);
    assert(count>=1);
  }
  const path=m.rows.map(([z,x,y,X,Y])=>[(x+X)/2,(y+Y)/2,z]);
  const peak=path.reduce((a,b)=>a[0]>b[0]?a:b);
  const mid=(p,q)=>Math.hypot(p[0]-q[0],p[1]-q[1]);
  const t=path[0],v=path.at(-1),chord=mid(t,v);
  const length=path.slice(1).reduce((a,p,i)=>a+mid(p,path[i]),0);
  const width=Math.max(...path.map(([x,y])=>Math.abs((y-t[1])*(v[0]-t[0])-(x-t[0])*(v[1]-t[1]))/chord));
  const p=arr=>arr.map(x=>+x.toFixed(3));
  console.log(key,m.direct,'paths on',m.rows.length,'rings, peak height',peak[2],
              'start/end',p([...t,...v]),'length/chord, largest offset in px, return in x',
              p([length/chord,width,peak[0]-t[0]]));
  return {length,chord,width,peak:peak[2],backtrack:peak[0]-t[0]};
}
let next={};
if(mode)for(const key of keys)next[key]=record(key);
else{
  require(disk);next=globalThis.sweepLight;
}
for(const [key,shape] of Object.entries({...first,...next}))sweep(key,shape);
if(mode==='--publish'){
  assert(Object.keys(next).length);
  for(const key of keys)assert(fs.existsSync(path.join(evidence,'dawn-part-'+key+'.webp')),key);
  const content="'use strict';\nglobalThis.sweepLight="+JSON.stringify(next)+";\n";
  if(fs.existsSync(disk))assert.equal(fs.readFileSync(disk,'utf8'),content);
  else fs.writeFileSync(disk,content,{flag:'wx'});
}
