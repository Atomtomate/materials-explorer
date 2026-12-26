/* World-space preview for nocturne.station@1. Build on GaugePreview's exact
 * joints and cached piece arrays. Only instance matrices move to the sockets. */
(function(root,factory){
  if(typeof module==='object'&&module.exports){
    module.exports=factory(require('./engine.js'),require('../mechanism/preview.js'),
      ()=>({station:require('./panel-mesh.js'),lamp:require('./lamp-mesh.js')}));
  }else root.StationView=factory(root.Station,root.GaugePreview,()=>root.InstrumentHosts);
})(globalThis,(S,P,packs)=>{
  'use strict';
  const stock=new Map(S.catalog.materials.map(m=>[m.id,m]));
  const host=S.catalog.hosts.find(h=>h.id==='station');
  function add(a,b){return a.map((v,i)=>v+b[i])}
  function translated(origin,source){
    const model=source?new Float32Array(source):new Float32Array([
      1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1
    ]);
    for(let i=0;i<3;i++)model[12+i]+=origin[i];
    return model;
  }
  function batch(instance,pack){
    if(pack?.component!==instance.component||pack.units!=='mm'){
      throw new Error('Load the matching '+instance.id+' mesh before drawing the signal panel.');
    }
    const originMm=instance.transform.translationMm;
    const pieces=pack.pieces.filter(p=>p.slot!=='ground');
    pieces.push(...pack.pieces.filter(p=>p.slot==='ground'));
    return {id:instance.id,originMm,model:translated(originMm),pieces};
  }
  function bind(scene,gauge){
    const v=scene.values,w=v['materials.wear'];
    const dye=stock.get(v['materials.leather']),rough=v['materials.leatherRoughness'];
    const finish={
      hardware:[v['materials.roughness'],1,w],
      lampHousing:[v['lamp.roughness'],1,v['lamp.wear']],
      petrol:[stock.get('petrol').roughness,0,w],
      leather:[rough,0,w],leatherEdge:[Math.min(.98,rough+.21),0,w],
      wood:[.56,0,.32],ground:[.87,0,0]
    };
    const materials={...gauge.materials};
    for(const instance of scene.instances){
      for(const [slot,ref] of Object.entries(instance.bindings)){
        if(materials[slot])continue;
        const m=stock.get(ref.id);
        const [roughness,metallic,wear]=finish[slot]??[m.roughness,0,0];
        const linearRGB=m.linearRGB??(slot==='leatherEdge'?dye.linearRGB:[.137,.047,.013]);
        materials[slot]={id:m.id,version:m.version,type:m.type,name:m.name,
          linearRGB,roughness,metallic,wear};
        if(slot==='leather'||slot==='leatherEdge')materials[slot].napRGB=dye.napRGB;
      }
    }
    return materials;
  }
  function state(spec){
    const scene=S.resolve(spec),[panel,instrument,lamp]=scene.instances;
    const meshes=packs();
    const gauge=P.state(S.projectGauge(spec),{...scene.camera,aspect:2});
    const origin=instrument.transform.translationMm;
    const parts=gauge.parts.map(part=>({...part,
      originMm:add(part.originMm,origin),model:translated(origin,part.model)}));
    parts.push(batch(lamp,meshes?.lamp),batch(panel,meshes?.station));
    const materials=bind(scene,gauge);
    const core=stock.get(materials.lampCore.id),lens=stock.get(materials.lampLens.id);
    const signal={
      originMm:lamp.transform.translationMm,power:scene.values['lamp.power'],
      transmittedRGB:lens.transmittedRGB,emissionRGB:core.emissionRGB,
      spillRadiusMm:core.spillRadiusMm,spillHeightMm:core.spillHeightMm,spillWatts:core.spillWatts
    };
    gauge.projection[10]=-2/1999;
    gauge.projection[14]=-2001/1999;
    return {...gauge,parts,materials,values:scene.values,stage:{id:host.id,...host.full,signal}};
  }
  return Object.freeze({state});
});
