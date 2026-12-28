/* Interactive estimate for a placement without a finished frame. The existing
 * instrument meshes keep their joints, slots and scale. The room and lighting
 * use simpler geometry and the live renderer's four softboxes. */
(() => {
  'use strict';
  const identity=new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]);
  const stock=(linearRGB,roughness=.6,metallic=0)=>({linearRGB,roughness,metallic,wear:.2});
  const supports=new Map();

  // World axes follow library/trial/window.py and railway.py (millimetres).
  // Only the two supports and their immediate surroundings need proxy geometry.
  function support(id) {
    if(supports.has(id))return supports.get(id);
    const groups=new Map();
    function quad(slot,corners,normals) {
      if(!groups.has(slot))groups.set(slot,{slot,positions:[],normals:[],indices:[]});
      const g=groups.get(slot),i=g.positions.length/3;
      g.positions.push(...corners.flat());
      g.normals.push(...normals.flat());
      g.indices.push(i,i+1,i+2,i,i+2,i+3);
    }
    function box(slot,center,size) {
      for(let d=0;d<3;d++)for(const sign of [-1,1]) {
        const u=(d+1)%3,v=(d+2)%3;
        const normal=[0,0,0];normal[d]=sign;
        const corners=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([x,y])=>{
          const p=[...center];
          p[d]+=sign*size[d]/2;p[u]+=x*size[u]/2;p[v]+=sign*y*size[v]/2;
          return p;
        });
        quad(slot,corners,Array(4).fill(normal));
      }
    }
    function shaft(slot,axis,center,length,radius,sides=36) {
      const rim=i=>{
        const angle=i*2*Math.PI/sides,n=[0,0,0];
        n[(axis+1)%3]=Math.cos(angle);n[(axis+2)%3]=Math.sin(angle);
        return n;
      };
      const end=(sign,n=[0,0,0])=>center.map((x,d)=>x+(d===axis?sign*length/2:radius*n[d]));
      for(let i=0;i<sides;i++){
        const a=rim(i),b=rim(i+1);
        quad(slot,[end(-1,a),end(-1,b),end(1,b),end(1,a)],[a,b,b,a]);
        for(const sign of [-1,1]){
          const n=[0,0,0];n[axis]=sign;
          const face=[end(sign),end(sign,a),end(sign,b),end(sign)];
          quad(slot,sign>0?face:face.reverse(),Array(4).fill(n));
        }
      }
    }
    if(id==='bench') {
      box('wood',[0,-58,28],[570,46,472]);
      box('plaster',[90,60,-213],[445,270,10]);
      box('sash',[51,-31,-204.5],[338,8,7]);
      // The window's parent moves the sash 18 mm to the left.
      box('sash',[-129,-29,-15],[30,12,390]);
      box('sash',[-115.3,-25.6,-15],[5,5,390]);
      box('sash',[-129,80,-196],[22,210,24]);
      box('day',[-154,80,0],[1,240,490]);
      for(let z=-175;z<181;z+=62)box('sash',[-132.6,70,z],[5,168,3.8]);
      for(let y=24;y<155;y+=44)box('sash',[-132.6,y,-10],[4.92,3.85,370]);
    }else{
      shaft('iron',0,[0,-53,-13.6],470,9.5);
      for(let x=-126;x<=126;x+=63) {
        shaft('iron',1,[x,-118,-13.6],124,4.85);
        for(const [y,h,r] of [[-65,6,7.8],[-71,6,5.5],[-77.6,4,6.7]])shaft('iron',1,[x,y,-13.6],h,r);
      }
      for(const x of [-48,48]) {
        box('iron',[x,-26,-12.1],[14,26,4.2]);
        box('iron',[x,-36.98,-10],[14.8,3.96,13.8]);
        shaft('iron',0,[x,-53,-13.6],13.5,11.6);
        for(const d of [-6.5,6.5])shaft('edge',0,[x+d,-53,-13.6],1.4,12.06);
        box('iron',[x,-44,-3.82],[13.4,16.8,5.56]);
        shaft('stud',2,[x,-44.28,-.48],2.65,3.35,6);
      }
      box('day',[0,0,-410],[1100,680,4]);
      for(let x=-384;x<400;x+=128) {
        box('sash',[x,0,-305],[8,520,8]);
        box('sash',[x,92,-305],[14,13,14]);
      }
      for(const y of [-128,-120,92,102,171])box('sash',[0,y,-305],[800,5,8]);
      box('plaster',[0,-164,-300],[890,78,8]);
    }
    const pieces=Array.from(groups.values(),g=>({slot:g.slot,positions:new Float32Array(g.positions),
      normals:new Float32Array(g.normals),indices:new Uint16Array(g.indices)}));
    const part={id,model:identity,pieces};
    supports.set(id,part);
    return part;
  }
  function frame(plan) {
    const {targetMm,yawDeg,elevationDeg,distanceMm,spanAtTargetMm}=plan;
    const {view}=GaugePreview.camera({yawDeg,tiltDeg:elevationDeg,rollDeg:0,
      centerMm:targetMm,spanMm:spanAtTargetMm,aspect:1.5});
    // GaugePreview's camera is orthographic. Keep its basis, move the eye to
    // the actual scene distance and use the perspective span at the target.
    view[14]=-distanceMm-view[2]*targetMm[0]-view[6]*targetMm[1]-view[10]*targetMm[2];
    const f=2*distanceMm/spanAtTargetMm,near=120,far=1400;
    const projection=new Float32Array([f,0,0,0,0,1.5*f,0,0,0,0,-(far+near)/(far-near),-1,0,0,-2*far*near/(far-near),0]);
    return {view,projection};
  }
  function state(scene) {
    const cuff=scene.host==='cuff';
    const assembly=(cuff?HostView:StationView).state(scene.spec.design);
    const [x,y,z]=scene.transform.translationMm;
    const angle=scene.transform.rotationDeg[0]*Math.PI/180,c=Math.cos(angle),s=Math.sin(angle);
    const parts=assembly.parts.map(part=>{
      const m=new Float32Array(part.model);
      for(let i=0;i<16;i+=4) {
        const a=m[i+1],b=m[i+2];
        m[i+1]=c*a-s*b;m[i+2]=s*a+c*b;
      }
      m[12]+=x;m[13]+=y;m[14]+=z;
      return {...part,model:m,pieces:part.pieces.filter(piece=>piece.slot!=='ground')};
    });
    parts.push(support(scene.support));
    const stage={...assembly.stage,centerMm:[0,y,0]};
    if(stage.signal)stage.signal={...stage.signal,originMm:stage.signal.originMm.map((v,i)=>v+scene.transform.translationMm[i])};
    const values={...assembly.values,...scene.lightingValues};
    if(cuff) {
      // Project the matched key direction into the live viewer's spherical axes.
      const {positionMm,targetMm,sizeMm,kelvin,gain}=scene.lightingPlan;
      const [a,b,d]=positionMm.map((v,i)=>v-targetMm[i]);
      Object.assign(values,{'environment.id':'bench','light.azimuthDeg':Math.atan2(b,a)*180/Math.PI,
        'light.elevationDeg':Math.atan2(d,Math.hypot(a,b))*180/Math.PI,'light.kelvin':kelvin,
        'light.sizeMm':sizeMm[0],'light.power':1.32*gain,'light.fill':.56,'medium.density':0});
    }
    const materials={wood:stock([.18,.065,.022]),...assembly.materials,
      iron:stock([.085,.095,.102],.39,.73),edge:stock([.15,.122,.091],.38,.83),
      stud:stock([.42,.23,.086],.33,.84),plaster:stock([.22,.252,.214],.85),
      sash:stock([.068,.121,.113],.52,.23),
      day:stock(values['environment.id']==='platform'?[3.5,1.55,.65]:[1.65,2.4,2.55],1)};
    return {...assembly,...frame(scene.cameraPlan),stage,parts,materials,values};
  }

  function diagram(scene) {
    const x=scene.lateralMm,rail=scene.support==='rail',cuff=scene.host==='cuff';
    const holder=document.createElement('div');
    holder.className='scene-diagram';
    // The fallback is a front elevation, independent of the scene camera.
    const support=rail?'<rect x="-145" y="46" width="290" height="14" rx="4"/><path d="M-48 35V53M48 35V53" stroke-width="8"/>':
      '<rect x="-145" y="35" width="290" height="14"/>';
    function socket(id,radius){
      const [cx,cy]=scene.spec.design.instances.find(part=>part.id===id).transform.translationMm;
      return '<circle cx="'+cx+'" cy="'+(-cy)+'" r="'+radius+'"/>';
    }
    const part=cuff?'<path d="M-90 35H-70L-51 9H54L79 35H116V31H80L55 5H-53L-72 31H-90Z"/><rect x="-21" y="-7" width="42" height="12" rx="3"/>':
      '<rect x="-73" y="-35" width="146" height="70" rx="5"/>'+socket('gauge',20)+socket('lamp',13);
    holder.innerHTML='<svg viewBox="-145 -95 290 190" aria-hidden="true"><g fill="#283b36" stroke="#718f80">'+support+
      '</g><path stroke="#aac4af" stroke-dasharray="2 3" d="M0 -59V66"/><g stroke="#edcd93" fill="#534631" transform="translate('+x+' 0)">'+part+
      '</g></svg><span>Front elevation · '+x+' mm</span>';
    return holder;
  }
  function create(target,status) {
    const canvas=document.createElement('canvas');
    canvas.setAttribute('role','img');
    let renderer,requested,frameId,unavailable=false;
    const observer=new ResizeObserver(()=>schedule());
    function hide() {
      requested=null;
      cancelAnimationFrame(frameId);
      observer.disconnect();
      canvas.remove();
    }
    function close() {hide();renderer?.dispose();renderer=null;}
    function fallback() {
      if(!requested)return;
      target.replaceChildren(diagram(requested.scene));
      status('diagram');
    }
    canvas.addEventListener('webglcontextlost',event=>{
      event.preventDefault();
      renderer=null;unavailable=true;
      fallback();
    });
    canvas.addEventListener('webglcontextrestored',()=>{
      unavailable=false;schedule();
    });
    async function draw() {
      const item=requested;
      if(!item||!target.isConnected)return;
      if(unavailable)return fallback();
      try{
        await InstrumentLive.prepare(item.scene.host);
        if(requested!==item)return;
        renderer??=MechanismView.create(canvas);
        const width=Math.min(1536,2*Math.round(target.clientWidth*(devicePixelRatio||1)/2));
        if(!width)return;
        if(canvas.width!==width){canvas.width=width;canvas.height=Math.round(width*2/3);}
        const model=state(item.scene);
        renderer.draw(model);
        canvas.setAttribute('aria-label','Live estimate · '+item.description+(model.labelPresent?'':' · Caption omitted'));
        if(!canvas.isConnected)target.replaceChildren(canvas);
        status('live');
      }catch(error){
        if(requested!==item)return;
        unavailable=true;
        console.warn('Using the placement diagram.',error.message);
        fallback();
      }
    }
    function schedule() {
      cancelAnimationFrame(frameId);
      if(requested)frameId=requestAnimationFrame(draw);
    }
    function show(scene,description) {
      requested={scene,description};
      if(!canvas.isConnected){
        target.replaceChildren();
        status('loading');
      }
      observer.observe(target);
      schedule();
    }
    return {show,hide,close};
  }
  window.PlacementPreview=Object.freeze({create});
})();
