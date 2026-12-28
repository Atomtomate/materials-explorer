'use strict';
// node scenes/tide_gate/synthesis/openings.cjs CACHE_ROOT [CAUSEWAY_REPEAT WETFOOT_REPEAT]
// Validate the selected geometry probes, from two different frozen harbour revisions.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {digest}=require('./groups.cjs');
function inspect(root,causeway,wetfoot){
  const files={};
  function replay(folder,name,repeated){
    const tag=folder+'/'+name+'.json';
    const file=path.join(root,tag);
    const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
    const record=read(file);
    files[tag]=digest(file);
    if(repeated){
      const other=read(path.join(repeated,name+'.json'));
      // The first arc surveys preceded the additional shell profile.
      if(folder==='causeway'&&['screen','trial','verified'].includes(name)){
        for(const [k,v] of Object.entries(record)){
          if(k==='source'||k==='seconds')continue;
          if(k==='install'){
            assert.equal(other.install.profile,'arc');
            for(const [field,item] of Object.entries(v))assert.deepEqual(other.install[field],item);
          }else assert.deepEqual(other[k],v);
        }
      }else{
        const {seconds,build_s,...a}=record,{seconds:timer,build_s:clock,...b}=other;
        assert.deepEqual(a,b);
      }
    }
    return record;
  }
  const [screen,trial,first,next,pair,screening,buoy]=
    ['screen','trial','verified','open','register','gaps','mooring'].map(k=>replay('causeway',k,causeway));
  const [notes,tail,end]=['notes','tail','end'].map(k=>replay('wetfoot',k,wetfoot));
  assert(path.win32.basename(pair.host)==='eyepiece-1'&&path.win32.basename(buoy.host)==='model-12');
  assert.equal(first.host,pair.host);assert.equal(next.host,pair.host);
  assert.equal(trial.source,first.source);assert.equal(next.source,pair.source);
  assert.equal(screening.length,53);
  const versions={};
  for(const [name,report] of [['arc',first],['shell',next]]){
    const v=report.variants[name],s=pair.versions[name];
    assert.deepEqual(s.size,v.size);
    const lost=v.incidentLost;
    versions[name]={projected:pair.direct[name],slope:s.sun.bound,
      clear:[report.incident[0].gateStraightVisible,report.incident[0].gateSnellVisible],
      hiddenSecond:lost[1].gateStraight||0,
      firstLost:[lost[0].gateStraightVisible||0,lost[0].gateSnellVisible||0],
      power:v.powerLost.gate};
  }
  const lamps={};
  for(const [k,v] of [['before',buoy.control],['after',buoy.field]]){
    const a=v.lamps;
    assert(a.every(s=>s.blocked===0));
    assert.deepEqual(a.slice(1),buoy.control.lamps.slice(1));
    lamps[k]={apparent:a[0].apparentPx,weighted:a[0].effectivePx,centre:a[0].centrePx,
      transmission:a[0].meanTransmission,gap:v.gap,reflection:v.reflected.count,flatSun:v.key};
  }
  lamps.loss=1-lamps.after.weighted/lamps.before.weighted;
  const lint={};
  for(const k of ['21.0','22.5']){
    const v=end.routes[k];
    assert.deepEqual(notes.routes[k],v);
    assert.deepEqual(tail.routes[k],v);
    assert.equal(v.centres,234);assert.equal(v.shutterLeaks,0);assert.equal(v.discRays,234*197);
    lint[k]=v;
  }
  return {files,versions,lamps,lint};
}
module.exports={inspect};
if(require.main===module)console.log(JSON.stringify(inspect(...process.argv.slice(2)),null,2));
