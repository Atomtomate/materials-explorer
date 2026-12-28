'use strict';
// Independently check the path bands and save only the data the viewer needs.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const out=path.join(__dirname,'evidence/windows.js');
const raw=path.resolve(__dirname,'../../../../../.work/study-reading_lamp/reflector/paths');
const names=['opal','dense','smooth','plain','reed'];
const lights=['Desk sky','Rim.001'];

function extract(name){
  const records=JSON.parse(fs.readFileSync(path.join(raw,name+'.json'),'utf8'));
  return records.map(r=>{
    assert.equal(r.xy.length,r.n);
    assert(r.xy.flat().every(Number.isFinite));
    const {height,n,runs,counts,xy}=r;
    assert.equal(runs[0][0],0);
    assert.equal(runs.at(-1)[1],n);
    const paths=lights.map(light=>runs.filter(q=>q[2]===light).map(([a,b])=>{
      // Interpolate half a vertex interval on each side of the run.
      assert(a>0&&b<n);
      const mid=i=>xy[i].map((x,k)=>Math.round((x+xy[i-1][k])*50)/100);
      return [mid(a),...xy.slice(a,b).filter((_,j)=>!(j%5)),mid(b)];
    }));
    const guide=xy.filter((_,k)=>!(k%6)).map(([x,y])=>[+x.toFixed(2),+y.toFixed(2)]);
    guide.push(xy.at(-1));
    return {height,n,runs,counts,guide,paths};
  });
}

function check(rows){
  for(const name of names){
    const records=rows[name];
    assert.deepEqual(records.map(r=>r.height),[7.5,11,15,19,22.5]);
    for(const record of records){
      const {height,n,counts,runs,guide,paths}=record;
      assert.equal(n,['smooth','opal'].includes(name)?192:576);
      assert.equal(Object.values(counts).reduce((a,b)=>a+b),n);
      let index=0;
      const seen={};
      for(const [a,b,key] of runs){
        assert.equal(a,index);
        assert(a<b);
        seen[key]=(seen[key]||0)+(b-a);
        index=b;
      }
      assert.equal(index,n);
      assert.deepEqual(counts,seen);
      assert([...guide.flat(),...paths.flat(3)].every(Number.isFinite));
      if(height===19){
        const groups=paths.map(line=>line.length);
        const expected={opal:[2,3],dense:[2,3],smooth:[1,1],plain:[1,1],reed:[1,2]};
        assert.deepEqual(groups,expected[name]);
        console.log(name,n,'rays. Desk sky',groups[0],'runs. Rim.001',groups[1],'runs.');
      }
    }
  }
}

if(process.argv[2]==='--publish'){
  const data=Object.fromEntries(names.map(name=>[name,extract(name)]));
  check(data);
  const bytes="'use strict';\nglobalThis.lampWindows="+JSON.stringify(data)+";\n";
  if(fs.existsSync(out))assert.equal(fs.readFileSync(out,'utf8'),bytes);
  else fs.writeFileSync(out,bytes,{flag:'wx'});
}else{
  assert.equal(process.argv.length,2);
  require(out);
  check(globalThis.lampWindows);
}
