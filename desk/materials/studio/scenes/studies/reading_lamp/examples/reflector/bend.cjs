'use strict';
// A focused plot from the evaluated lamp. Run w/o flags to read evidence.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const data=path.join(__dirname,'evidence','returns.js');
const folder=path.resolve(__dirname,'../../../../../.work/study-reading_lamp/reflector/paths');
const names=['cut','faircovehand','arcguard'];
const publish=process.argv.includes('--publish');
let set;
if(publish){
  set={};
  for(const name of names){
    const text=fs.readFileSync(path.join(folder,'bend-'+name+'.json'),'utf8');
    const {name:light,candidates,direct,rows}=JSON.parse(text);
    assert.equal(light,'Rim.001');
    set[name]={candidates,direct,rows:rows.map(([z,data])=>{
      assert.equal(data.length,1);
      const [[a,b,count]]=data;
      return [z,...a,...b,count];
    })};
  }
}else{
  require(data);
  set=globalThis.bentLight;
}
assert.deepEqual(Object.keys(set),names);
for(const [id,m] of Object.entries(set)){
  assert.equal(m.direct,m.rows.reduce((a,p)=>a+p[5],0));
  assert(m.candidates>=m.direct);
  for(const [z,x,y,X,Y,count] of m.rows){
    assert(z>4&&z<32);
    assert(x>700&&X<994&&X>=x);
    assert(y>623&&Y<889);
    assert(count>=1);
  }
  const peak=m.rows.reduce((a,b)=>a[1]+a[3]>b[1]+b[3]?a:b);
  assert.equal(peak[0],{cut:13,faircovehand:12.95724,arcguard:7.89681}[id]);
  console.log(id,m.direct,'paths on',m.rows.length,'rings, rightmost centre at',peak[0],'mm');
}
if(publish){
  const js="'use strict';\nglobalThis.bentLight="+JSON.stringify(set)+";\n";
  if(fs.existsSync(data))assert.equal(fs.readFileSync(data,'utf8'),js);
  else fs.writeFileSync(data,js,{flag:'wx'});
}
