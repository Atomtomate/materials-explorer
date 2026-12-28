'use strict';
// A separate reading test with no supplied level in the search. The
// recogniser sees only the print, lens, eye and barrel dimensions.
const assert=require('node:assert/strict');
const path=require('node:path');
const {lab}=require('./host-meter.cjs');

const geometry={Oil:[247,-290,32,1278,1491],Aqua:[161,-287,21,1278,1459]};

function project(rec){
  const [width,height]=rec.gate;
  const [l,b]=rec.origin;
  const fl=rec.lens*width/36;
  const heading=Math.atan2(980,3150);
  function rotate(p,i,t){
    const j=(i+1)%3,k=(i+2)%3,c=Math.cos(t),s=Math.sin(t);
    const q=p.slice();
    q[j]=c*p[j]-s*p[k];
    q[k]=s*p[j]+c*p[k];
    return q;
  }
  return (u,v,z,R=0)=>{
    let p=rotate([u,v,z],2,heading);
    p=p.map((q,i)=>q-1000*rec.eye[i]-[980,250,0][i]);
    for(let i=2;i>=0;i--)p=rotate(p,i,-rec.rotation[i]);
    return [width/2-l-fl*p[0]/p[2],rec.size[1]+b-height/2+fl*p[1]/p[2],fl*R/Math.hypot(...p)];
  };
}

function find(display,projectPoint,[u,v,R,lo,hi]){
  const difference=(a,b)=>Math.hypot(...a.map((value,i)=>value-b[i]));
  function sample(z){
    const [x,y,r]=projectPoint(u,v,z,R);
    const h=(projectPoint(u,v,z-2.2)[1]-projectPoint(u,v,z+2.2)[1])/2;
    return [-.40,0,.40].map(s=>lab(display(x+s*r,y,.18*r,h)));
  }
  const scores=[];
  for(let z=lo+20;z<=hi-20;z+=.5){
    const above=sample(z+5),below=sample(z-5);
    const three=above.map((p,i)=>difference(p,below[i])).sort((a,b)=>a-b);
    scores.push({z,dE:three[1]});
  }
  scores.sort((a,b)=>b.dE-a.dE);
  const primary=scores[0];
  const runner=scores.find(s=>Math.abs(primary.z-s.z)>=12);
  return {z_mm:primary.z,dE:primary.dE,next_mm:runner.z,nextDE:runner.dE,
          margin:primary.dE-runner.dE};
}

function locate(rec,display){
  const lens=project(rec),results={};
  for(const [name,shape] of Object.entries(geometry))results[name]=find(display,lens,shape);
  // Only here, after the unrestricted search, compare with the known fills.
  for(const [name,z] of [['Oil',1421],['Aqua',1358]]){
    const [u,v]=geometry[name];
    const [x,y]=lens(u,v,z),target=rec.roi[name].centre;
    const err=Math.hypot(x-target[0],y-target[1]);
    assert(err<.005,err);
    results[name].registration_px=err;
    results[name].error_mm=results[name].z_mm-z;
  }
  return results;
}

module.exports={locate};
if(require.main===module){
  const {load}=require('./vessel-meter.cjs');
  const [root,dir,variant,...shots]=process.argv.slice(2);
  (async()=>{
    for(const shot of shots){
      const f=await load(path.join(root,dir),shot+'-'+variant);
      const scores=locate(f.rec,f.display);
      const brief=s=>[s.z_mm,s.error_mm,s.dE,s.next_mm,s.nextDE,s.margin].map(v=>v.toFixed(2)).join('/');
      console.log(shot,variant,brief(scores.Oil),brief(scores.Aqua));
    }
  })().catch(e=>{console.error(e);process.exitCode=1;});
}
