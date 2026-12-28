'use strict';
// Publish small numerical traces as scripts for offline file URLs.
// With no arguments this reads only the checked-in evidence.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const out=path.join(__dirname,'evidence');
const raw=path.resolve(__dirname,'../../../../../.work/study-reading_lamp/reflector/sections');
const load=id=>JSON.parse(fs.readFileSync(path.join(raw,id+'.json'),'utf8'));
const [flag,version]=process.argv.slice(2);
assert([undefined,'--rays','--sections'].includes(flag));

function immutable(slot,property,data){
  const filename=path.join(out,slot+'.js');
  const js="'use strict';\nglobalThis."+property+"="+JSON.stringify(data)+";\n";
  if(fs.existsSync(filename))assert.equal(fs.readFileSync(filename,'utf8'),js);
  else fs.writeFileSync(filename,js,{flag:'wx'});
}

function checkRays(rows){
  const {draw}=require('./plot.js');
  const names=['opal','dense','plain','reed'];
  assert.deepEqual(Object.keys(rows),names);
  for(const name of names){
    assert.deepEqual(rows[name].map(r=>r.height),[7.5,11,15,19,22.5,25.5]);
    for(const r of rows[name]){
      assert.equal(r.samples,r.azimuthDeg.length);
      assert(Math.abs(r.stepDeg*r.samples-120)<r.samples*.00000051);
      assert(r.azimuthDeg.every(Number.isFinite));
    }
  }
  for(const name of names.slice(1)){
    for(const h of [7.5,11,15,19,22.5]){
      const {svg,samples,counts}=draw(rows,name,h);
      assert.deepEqual(samples,[192,576]);
      assert(!/NaN|undefined/.test(svg));
      if(h===19)assert.deepEqual(counts,[16,({dense:16,plain:0,reed:32})[name]]);
    }
  }
  console.log('Checked 24 measured rings in 4 blanks.');
}

// The narrow shadow under the returned edge belongs to two separate
// sheets. Measure the radial space on the saved plane through both axes.
// This is a station check, not a 3D minimum over the whole curved shell.
function checkMouth(section){
  for(const sign of [1,-1]){
    const side=loops=>loops.filter(c=>Math.sign(c[0][0])===sign)
      .map(line=>line.map(([r,h])=>[Math.abs(r),h]));
    const [brass]=side(section.shade);
    const [inner]=side(section['shade.liner']);
    const radial=([radius,height])=>{
      const hits=[];
      for(let i=0;i<brass.length;i++){
        const [r,h]=brass[i],[s,k]=brass[(i+1)%brass.length];
        if(height<Math.min(h,k)||height>=Math.max(h,k))continue;
        hits.push(r+(height-h)*(s-r)/(k-h));
      }
      assert(hits.length>=2);
      return Math.min(...hits)-radius;
    };
    const lip=inner.filter(([,h])=>h< -3.45);
    const wide=lip.reduce((a,b)=>a[0]>b[0]?a:b);
    const gap=Math.min(...lip.map(radial));
    assert(gap>2.28&&gap<2.31);
    console.log('Return',sign,'widest station',wide,'radial gap',radial(wide).toFixed(4),
      'smallest sampled gap',gap.toFixed(4),'mm');
  }
}

function checkCuts(cuts){
  const {render,views}=require('./drawing.js');
  for(const [name,d] of Object.entries(cuts)){
    assert.equal(d.version,name==='fitting'?'fitting':cuts.new.version);
    assert.deepEqual(d.offsetMm,[-6.4761,1.0297]);
    if(name==='new'&&d.version==='dressed')checkMouth(d.section);
    for(const key of ['shade','bulb','globe.neck','socket','socket.nut'])
      assert(d.section[key],key);
    for(const curves of Object.values(d.section)){
      for(const line of curves)assert(line.length>=3&&line.flat().every(Number.isFinite));
    }
    for(const focus of Object.keys(views)){
      const svg=render(d,focus);
      assert(!/NaN|undefined/.test(svg),focus);
    }
    console.log(d.version,Object.keys(d.section).length,'evaluated parts');
  }
}

if(flag==='--rays'){
  const rays=load('rays');
  checkRays(rays);
  immutable('rays','lampRays',rays);
}else if(flag==='--sections'){
  assert(/^[a-z]+$/.test(version||''));
  const sections={fitting:load('fitting'),new:load(version)};
  checkCuts(sections);
  immutable('section','lampCuts',sections);
}else{
  require('./evidence/rays.js');
  require('./evidence/section.js');
  checkRays(globalThis.lampRays);
  checkCuts(globalThis.lampCuts);
}
