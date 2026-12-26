/* The inspection camera, exploded spacing and selected part never enter a
   design. Geometry, finish identities and joint angles come from the scene. */
(function(root,factory){
  if(typeof module==='object'&&module.exports)module.exports=factory(require('../scenes/engine.js'),require('./mesh.js'));
  else root.GaugePreview=factory(root.Instrument,root.InstrumentMesh);
})(globalThis,(I,mesh)=>{
  'use strict';
  const radians=deg=>deg*Math.PI/180;
  const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
  const add=(a,b,t=1)=>a.map((v,i)=>v+b[i]*t);
  const decoded=new WeakMap();
  const stock=new Map(I.catalog.materials.map(r=>[r.id,r]));
  const layers={
    case:-10,plates:-7,'plates.engraving':-7,'plates.caps':-4,
    // The bridge includes the wells behind the wheels. Keep that carriage
    // together so a bearing never passes through its wheel during inspection.
    'movement.balance':-2,'movement.driver':0,'movement.pinion':0,'movement.bridge':0,
    dial:0,'scale.stops':0,'scale.numbers':0,'scale.graduations':0,'scale.label':0,
    engraving:0,hand:6,bezel:12,'bezel.hardware':12,crystal:20
  };
  const names={
    case:'Case',bezel:'Bezel',dial:'Enamel face','scale.stops':'End stops','scale.label':'Caption',
    hand:'Hand',crystal:'Crystal',engraving:'Chasing','scale.graduations':'Graduations',
    'scale.numbers':'Scale numbers','bezel.hardware':'Bezel screws',plates:'Side plates',
    'plates.caps':'Plate caps','plates.engraving':'Plate engraving','movement.driver':'Drive wheel',
    'movement.pinion':'Pinion','movement.balance':'Balance','movement.bridge':'Bridge'
  };
  function piece(p){
    if(!decoded.has(p))decoded.set(p,{slot:p.slot,...mesh.decode(p)});
    return decoded.get(p);
  }
  function materials(resolved){
    const v=resolved.values;
    const finish={
      housing:[v['gauge.roughness'],1,v['gauge.wear']],
      movement:[.305,1,v['gauge.wear']],steel:[.181,1,.24],pointer:[.28,.09,0],
      ivory:[.37,.04,0],jewel:[.15,.22,0],face:[.47,.09,0],cover:[.078,0,0],shadow:[.7,0,0]
    };
    return Object.fromEntries(Object.entries(resolved.instances[1].bindings).map(([slot,ref])=>{
      const {id,version,type,name,linearRGB=[.88,.96,1]}=stock.get(ref.id);
      const [roughness,metallic,wear]=finish[slot];
      return [slot,{id,version,type,name,linearRGB,roughness,metallic,wear}];
    }));
  }
  function camera({yawDeg,tiltDeg,rollDeg,spanMm,centerMm,aspect}){
    if(!(Number.isFinite(aspect)&&aspect>0&&Number.isFinite(spanMm)&&spanMm>0)||
        ![yawDeg,tiltDeg,rollDeg,...centerMm].every(Number.isFinite)||centerMm.length!==3)
      throw new RangeError('Use a positive span, aspect ratio and finite camera coordinates.');
    const y=radians(yawDeg),t=radians(tiltDeg),r=radians(rollDeg);
    const ex=[Math.cos(y),0,-Math.sin(y)];
    const ey=[-Math.sin(y)*Math.sin(t),Math.cos(t),-Math.cos(y)*Math.sin(t)];
    const normal=[Math.sin(y)*Math.cos(t),Math.sin(t),Math.cos(y)*Math.cos(t)];
    const right=ex.map((v,i)=>v*Math.cos(r)+ey[i]*Math.sin(r));
    const up=ey.map((v,i)=>v*Math.cos(r)-ex[i]*Math.sin(r));
    const eye=add(centerMm,normal,580);
    const view=new Float32Array([
      right[0],up[0],normal[0],0,
      right[1],up[1],normal[1],0,
      right[2],up[2],normal[2],0,
      -dot(right,eye),-dot(up,eye),-dot(normal,eye),1
    ]);
    const near=1,far=1200;
    const projection=new Float32Array([
      2/spanMm,0,0,0,
      0,2*aspect/spanMm,0,0,
      0,0,-2/(far-near),0,
      0,0,-(far+near)/(far-near),1
    ]);
    return {view,projection,cameraPosition:eye,right,up,spanMm,centerMm,aspect};
  }
  function state(spec,opt={}){
    const resolved=I.resolve(spec);
    const v=resolved.values,level=v['gauge.construction'];
    const requested=v['gauge.label'];
    const geometry=mesh.getParts(level,v['gauge.ornament'],requested);
    const explode=opt.explode??0;
    if(!Number.isFinite(explode)||explode<0||explode>1)throw new RangeError('Use spacing between 0 and 1.');
    const parts=geometry.map(part=>{
      const {id,jointId}=part;
      const rotationDeg=jointId?resolved.mechanism.rotationDeg[jointId]:0;
      const a=radians(rotationDeg),c=Math.cos(a),s=Math.sin(a);
      const originMm=add(part.originMm,[0,0,layers[id]??0],explode);
      const model=new Float32Array([c,s,0,0, -s,c,0,0, 0,0,1,0, ...originMm,1]);
      return {id,name:names[id]??id,originMm,jointId,rotationDeg,model,pieces:part.pieces.map(piece)};
    });
    const aspect=opt.aspect??2;
    const pose=camera({
      yawDeg:opt.yawDeg??resolved.camera.yawDeg,tiltDeg:opt.tiltDeg??resolved.camera.tiltDeg,
      rollDeg:opt.rollDeg??0,spanMm:opt.spanMm??Math.max(level>=4?81:48,50*aspect),
      centerMm:opt.centerMm??[0,0,6+explode*5],aspect
    });
    return {...pose,parts,materials:materials(resolved),values:v,selected:opt.selected??null,
      mechanism:resolved.mechanism,labelPresent:parts.some(p=>p.id==='scale.label'&&p.pieces.length>0)};
  }
  // The chasing is a single functional part with separate inlays on the
  // dial and rim. Split it only for drawing a separated stack. Part lists,
  // the GLB and the authored scene keep the original part and pivot.
  function drawState(s){
    const bezel=s.parts.find(part=>part.id==='bezel');
    if(!bezel?.originMm[2])return s;
    const parts=s.parts.flatMap(part=>{
      if(part.id!=='engraving')return [part];
      return [
        {...part,pieces:part.pieces.filter(piece=>piece.slot==='housing')},
        {...part,model:bezel.model,originMm:bezel.originMm,pieces:part.pieces.filter(piece=>piece.slot!=='housing')}
      ];
    });
    return {...s,parts};
  }
  // Coordinates use the entire viewport, normalised from top left. The hand
  // rotates in a plane. Invert the projected 2×2 basis even at oblique angles.
  function project(p,scene){
    const d=p.map((v,i)=>v-scene.centerMm[i]);
    return [.5+dot(d,scene.right)/scene.spanMm,.5-dot(d,scene.up)*scene.aspect/scene.spanMm];
  }
  function readingAt(u,v,scene){
    const pivot=scene.parts.find(p=>p.jointId==='reading').originMm;
    const [cx,cy]=project(pivot,scene);
    const [a,b]=scene.right,[c,d]=scene.up,det=a*d-b*c;
    if(Math.abs(det)<.01)return null;
    const x=(u-cx)*scene.spanMm,y=(cy-v)*scene.spanMm/scene.aspect;
    const dx=(d*x-b*y)/det,dy=(a*y-c*x)/det;
    if(Math.hypot(dx,dy)<1.9)return null;
    const angle=Math.atan2(dx,dy)*180/Math.PI;
    const [lo,hi]=I.catalog.component.joints.find(j=>j.id==='reading').limitsDeg;
    return Math.max(0,Math.min(100,Math.round((angle-lo)*100/(hi-lo))));
  }
  return Object.freeze({state,drawState,project,readingAt,camera,names});
});
