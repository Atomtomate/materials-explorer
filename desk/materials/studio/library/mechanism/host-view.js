/* Live approximation of a resolved host. The instrument, the three host packs
 * and the Cycles worker all use the same millimetre axes and mount.back frame.
 * The host pack loads independently so visiting a control needs no joinery. */
(function(root,factory){
  if(typeof module==='object'&&module.exports){
    module.exports=factory(require('../scenes/engine.js'),require('./preview.js'),
      id=>require('./host-mesh-'+id+'.js'));
  }else root.HostView=factory(root.Instrument,root.GaugePreview,id=>root.InstrumentHosts?.[id]);
})(globalThis,(I,P,getPack)=>{
  'use strict';
  const stock=new Map(I.catalog.materials.map(m=>[m.id,m]));
  const hosts=new Map(I.catalog.hosts.map(h=>[h.id,h]));
  const identity=new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]);
  const batches=new WeakMap();

  // A quarter of a gold-tooled panel. Use a single mirrored mask at the
  // physical scale of the saddle recipe. It never tiles across the straps.
  function tooling(){
    const width=768,height=320,xScale=width/91,yScale=height/38.6;
    const pixels=new Uint8Array(width*height);
    function line(x0,y0,x1,y1,w=.18,strength=1){
      const dx=x1-x0,dy=y1-y0,d2=dx*dx+dy*dy||1,r=w*.5,margin=r+.1;
      const left=Math.max(0,Math.floor((Math.min(x0,x1)-margin)*xScale));
      const right=Math.min(width,Math.ceil((Math.max(x0,x1)+margin)*xScale));
      const bottom=Math.max(0,Math.floor((Math.min(y0,y1)-margin)*yScale));
      const top=Math.min(height,Math.ceil((Math.max(y0,y1)+margin)*yScale));
      for(let j=bottom;j<top;j++)for(let i=left;i<right;i++){
        const x=(i+.5)/xScale-x0,y=(j+.5)/yScale-y0;
        const t=Math.max(0,Math.min(1,(x*dx+y*dy)/d2));
        const coverage=Math.min(1,.5+(r-Math.hypot(x-dx*t,y-dy*t))*xScale);
        const k=j*width+i;
        pixels[k]=Math.max(pixels[k],255*strength*coverage);
      }
    }
    function curve(at,steps,w,strength){
      let last=at(0);
      for(let i=1;i<=steps;i++){
        const next=at(i/steps);
        line(...last,...next,w,strength);
        last=next;
      }
    }
    function spiral(cx,cy,angle,rx,ry,turn,w){
      curve(t=>{
        const a=angle+t*turn*Math.PI*2,k=1-.93*t;
        return [cx+rx*k*Math.cos(a),cy+ry*k*Math.sin(a)];
      },50,w);
    }
    function leaf(x,y,angle,r){
      const c=Math.cos(angle),s=Math.sin(angle);
      for(const sign of [-1,1])curve(t=>{
        const u=r*t,v=sign*r*.2*Math.sin(Math.PI*t);
        return [x+u*c-v*s,y+u*s+v*c];
      },12,.14);
    }
    function star(x,y,r){
      for(let i=0;i<8;i++){
        const a=i*Math.PI/4,d=r*(i%2?.55:1);
        line(x,y,x+d*Math.cos(a),y+d*Math.sin(a),.18);
      }
      line(x,y,x,y,.51);
    }
    for(const [w,r,d] of [[.28,5.2,0],[.15,4.68,.52],[.10,4.37,.83]]){
      const x=86.9-d,y=34.1-d;
      line(0,y,x-r,y,w);
      line(x,0,x,y-r,w);
      curve(t=>[x-r+r*Math.cos(t*Math.PI/2),y-r+r*Math.sin(t*Math.PI/2)],28,w);
    }
    for(let i=0;i<82;i+=.92)line(i,34.67,i+.36,34.67,.22,.85);
    for(let i=0;i<29;i+=.92)line(87.49,i,87.49,i+.36,.22,.85);
    for(const side of [-1,1]){
      curve(t=>[t*82,35.22+side*.24*Math.sin(t*82*Math.PI/2)],490,.11,.73);
      curve(t=>[88+side*.24*Math.sin(t*29*Math.PI/2),t*29],180,.11,.73);
    }
    // Sheltered scrolls and small compass roses either side of the mount.
    for(const d of [0,.49]){
      curve(t=>[43.2-(11.5-d)*Math.sin(t*Math.PI),32.7-d-13.8*t*t],72,.16);
      curve(t=>[37.6+6.6*t+d*Math.sin(t*Math.PI),26.2-15.1*t],36,.12,.87);
    }
    spiral(40.9,19.1,0,2.4,2.3,-1.47,.18);
    spiral(81.67,30.38,1.57,2.2,2.4,1.38,.21);
    spiral(84.1,27.28,0,1.95,2.2,-1.42,.19);
    for(const offset of [0,.6]){
      leaf(35+offset,28.96,2.75,.95);
      leaf(44.12+offset,16.3,-1.05,1.21);
      leaf(82.65+offset,28.09,2.19,1.55);
    }
    star(38.4,29.3,1.22);star(40.35,27.86,.75);star(42.4,15.77,.71);
    star(83.8,30.82,1.04);star(79.4,31.7,.64);
    return {width,height,pixels};
  }
  let panel;

  function hostPart(pack){
    if(!batches.has(pack)){
      // Submit the large ground last. The opaque depth test rejects fragments
      // already covered by the straps, hardware and dial before shading them.
      const pieces=pack.pieces.filter(p=>p.slot!=='ground');
      pieces.push(...pack.pieces.filter(p=>p.slot==='ground'));
      batches.set(pack,{id:'host',model:identity,pieces});
    }
    return batches.get(pack);
  }
  function materials(resolved,pack){
    const v=resolved.values,wear=v['materials.wear'];
    const dye=stock.get(v['materials.leather']),rough=v['materials.leatherRoughness'];
    const finish={
      hardware:[v['materials.roughness'],1,wear],
      leather:[rough,0,wear],leatherEdge:[Math.min(.98,rough+.21),0,wear],
      thread:[.65,0,0],wood:[.56,0,.32],ground:[.87,0,0],
      // Shared hardware stays burnished under either wear override.
      steel:[.181,1,.24],shadow:[.7,0,0]
    };
    const result={...pack.decorations};
    for(const [slot,ref] of Object.entries(resolved.instances[0].bindings)){
      const m=stock.get(ref.id),[roughness,metallic,wear]=finish[slot];
      const linearRGB=m.linearRGB??(slot==='leatherEdge'?dye.linearRGB:[.137,.047,.013]);
      result[slot]={id:m.id,version:m.version,type:m.type,name:m.name,
        linearRGB,roughness,metallic,wear};
      if(slot==='leather'||slot==='leatherEdge')result[slot].napRGB=dye.napRGB;
    }
    return result;
  }
  function state(spec){
    const resolved=I.resolve(spec);
    const id=resolved.values['scene.host'],host=hosts.get(id),pack=getPack(id);
    if(!pack||pack.id!==id||pack.component!==host.component||pack.units!=='mm'){
      throw new Error('Load the matching '+id+' geometry before drawing the live preview.');
    }
    // GaugePreview uses the same orthographic body axes as worker.frame,
    // including the host roll. Match the worker's 1 to 2000 mm clip range.
    const gauge=P.state(spec,{...resolved.camera,aspect:2});
    gauge.projection[10]=-2/1999;
    gauge.projection[14]=-2001/1999;
    const stage={id,...host.full};
    if(id==='cabinet')stage.tooling=panel??=tooling();
    return {...gauge,stage,parts:[...gauge.parts,hostPart(pack)],
      materials:{...materials(resolved,pack),...gauge.materials}};
  }
  return Object.freeze({state});
});
