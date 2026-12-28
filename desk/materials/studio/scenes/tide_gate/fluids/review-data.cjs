'use strict';
// A compact, offline index for review.html. The full raw figures, checksums
// and scene receipts are kept in vessel.json and on the local evidence drive.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const host=require('./host-measurements.json');

function sampling(roi,small){
  const boxes=[];
  for(const name of ['Oil','Aqua']){
    const {centre:[x,y],halfWidth,axis}=roi[name];
    const dy=(y-axis[1])/10;
    for(const t of [-10,10])boxes.push([x,y+t*dy,.42*halfWidth,2.2*dy,0]);
  }
  for(const i of [7,9,10,13,15,16]){
    for(const [j,[x,y]] of roi[i].entries()){
      const code=j===1?1:2;
      boxes.push(small?[Math.floor(x)+.5,Math.floor(y)+.5,.5,.5,code]:[x,y,1.48,.5,code]);
    }
  }
  return boxes;
}

function record(data){
  const frames={},marks={};
  function add(id,row,type){
    const small=type==='native',close=type==='close';
    const width=small?row.gate[0]:close?40960:5120;
    const size=small||close?row.size:data.size;
    const shot=row.arc.replace(/-arc$/,'');
    const variant=id.replace(/^native-\d+-/,'').slice(shot.length+1).replace(/-close$/,'');
    const name=type==='close'?'macro':small?'native'+width:'detail';
    const r=frames[name+'-'+shot+'-'+variant]={src:row.plate.file,size,width,shot,
      variant,samples:row.samples??data.samples};
    if(close){
      r.pocket=['centre','shoulder','dark','outside','surround'].map(k=>row.pocket[k].L);
    }else{
      r.gridKey=width+'-'+shot.split('-')[1];
      const sample=sampling(small?row.roi:host.frames[row.arc].roi,small);
      if(marks[r.gridKey]){
        // Hardware controls cannot move the eye. The sampling
        // coordinates therefore match across an entire group of pictures.
        assert.deepEqual(marks[r.gridKey],sample);
      }else marks[r.gridKey]=sample;
      const m=small?row:row.meter;
      r.ticks=small?[row.ticks.passed]:[m.detail.passed,m.gate1600.passed,m.gate1024.passed];
      r.level=['Oil','Aqua'].map(k=>[m[k].dE,m.location[k].error_mm,m[k].colourFraction*100,
        (small?row.shape[k]:m[k]).heelPeakOverBody]);
      if(small)r.inward=row.inward.passed;
      if(row.phase)r.grid=row.phase[0].total;
    }
  }
  for(const [id,row] of Object.entries(data.frames))add(id,row,'detail');
  for(const [id,row] of Object.entries(data.spots))add(id,row,'close');
  for(const [id,row] of Object.entries(data.nativeFrames))add(id,row,'native');
  return {version:data.version,seed:data.seed,device:data.device.device,revision:data.revision,frames,marks};
}

function index(data){
  const tiny=(k,v)=>typeof v==='number'?Number(v.toFixed(3)):v;
  return 'window.T6='+JSON.stringify(record(data),tiny)+';\n';
}
module.exports={record,index};
if(require.main===module){
  const file=path.join(__dirname,'review-data.js');
  const actual=index(require('./vessel.json'));
  assert(['--write','--check'].includes(process.argv[2]));
  if(process.argv[2]==='--write')fs.writeFileSync(file,actual);
  assert.equal(fs.readFileSync(file,'utf8'),actual);
  console.log('Offline comparison data match the vessel archive.');
}
