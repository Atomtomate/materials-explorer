/* A self-contained, gauge-only glTF 2.0 binary from the same evaluated parts
   as the inspection view. Script order and export options are in GLB.md. */
(function(root,factory){
  if(typeof module==='object'&&module.exports)
    module.exports=factory(require('../scenes/engine.js'),require('./preview.js'));
  else root.GaugeGLB=factory(root.Instrument,root.GaugePreview);
})(globalThis,(I,preview)=>{
  'use strict';
  const FLOAT=5126, UNSIGNED_SHORT=5123, UNSIGNED_INT=5125;
  const VERTICES=34962, ELEMENTS=34963;
  const counts={SCALAR:1,VEC3:3,VEC4:4};
  const littleEndian=new Uint8Array(new Uint16Array([1]).buffer)[0]===1;
  const aligned=n=>Math.ceil(n/4)*4;
  const metres=x=>x/1000;
  const gauge=I.catalog.component;
  const joints=new Map(gauge.joints.map(j=>[j.id,j]));
  const attachments=new Map(gauge.parts.map(part=>[part.id,part.attachment]));

  function quaternion(angleDeg){
    const half=angleDeg*Math.PI/360;
    return [0,0,Math.sin(half),Math.cos(half)];
  }
  function asBytes(data){
    const bytes=new Uint8Array(data.buffer,data.byteOffset,data.byteLength);
    if(littleEndian)return bytes;
    const swapped=new Uint8Array(bytes.length),width=data.BYTES_PER_ELEMENT;
    for(let i=0;i<bytes.length;i+=width)
      for(let j=0;j<width;j++)swapped[i+j]=bytes[i+width-1-j];
    return swapped;
  }
  function bounds(data,size){
    const min=Array(size).fill(Infinity),max=Array(size).fill(-Infinity);
    for(let i=0;i<data.length;i++){
      const n=i%size;
      min[n]=Math.min(min[n],data[i]);
      max[n]=Math.max(max[n],data[i]);
    }
    return {min,max};
  }
  // Each accessor owns one tightly packed view. Align both the JSON and
  // binary chunks, including the gaps after odd-length index arrays.
  function binary(doc){
    let size=0;
    const chunks=[];
    function accessor(data,type,componentType,target,includeBounds=false){
      const sizeOfElement=counts[type];
      const index=doc.bufferViews.length;
      const view={buffer:0,byteOffset:size,byteLength:data.byteLength};
      if(target)view.target=target;
      doc.bufferViews.push(view);
      chunks.push(asBytes(data));
      size=aligned(size+data.byteLength);
      const access={bufferView:index,componentType,count:data.length/sizeOfElement,type};
      if(includeBounds)Object.assign(access,bounds(data,sizeOfElement));
      return doc.accessors.push(access)-1;
    }
    function finish(){
      doc.buffers=[{byteLength:size}];
      const text=new TextEncoder().encode(JSON.stringify(doc));
      const length=aligned(text.length),header=20+length;
      const bytes=new Uint8Array(header+8+size);
      const words=new DataView(bytes.buffer);
      const write=(offset,n)=>words.setUint32(offset,n,true);
      write(0,0x46546c67); // glTF
      write(4,2);
      write(8,bytes.length);
      write(12,length);
      write(16,0x4e4f534a); // JSON
      bytes.set(text,20);
      bytes.fill(0x20,20+text.length,header);
      write(header,size);
      write(header+4,0x004e4942); // BIN
      chunks.forEach((chunk,i)=>bytes.set(chunk,header+8+doc.bufferViews[i].byteOffset));
      return bytes;
    }
    return {accessor,finish};
  }

  function material(slot,source){
    const {id,version,type,name,linearRGB,roughness,metallic,wear}=source;
    const glass=slot==='cover';
    return {
      name:slot+' · '+name,
      pbrMetallicRoughness:{
        baseColorFactor:[...linearRGB,glass ? .11 : 1],
        roughnessFactor:roughness,metallicFactor:metallic
      },
      ...(glass?{alphaMode:'BLEND'}:{}),
      extras:{slot,id,version,type,name,wear}
    };
  }
  function primitive(piece,accessor,materialId){
    const {slot,positions,normals,indices}=piece;
    if(!positions.length||positions.length%3||normals.length!==positions.length||
       !indices.length||indices.length%3)throw new Error('Invalid triangle data on '+slot+'.');
    const vertices=new Float32Array(positions.length),directions=new Float32Array(normals.length);
    for(let i=0;i<positions.length;i+=3){
      const length=Math.hypot(normals[i],normals[i+1],normals[i+2]);
      if(!Number.isFinite(length)||length===0)throw new Error('Invalid normal on '+slot+'.');
      for(let k=i;k<i+3;k++){
        if(!Number.isFinite(positions[k]))throw new Error('Invalid position on '+slot+'.');
        vertices[k]=metres(positions[k]);
        directions[k]=normals[k]/length;
      }
    }
    // A glTF index cannot be the all-ones value of its component type.
    let wide=false;
    for(const index of indices){
      if(index>=vertices.length/3)throw new Error('Index outside '+slot+' vertices.');
      if(index>=65535)wide=true;
    }
    return {
      attributes:{
        POSITION:accessor(vertices,'VEC3',FLOAT,VERTICES,true),
        NORMAL:accessor(directions,'VEC3',FLOAT,VERTICES)
      },
      indices:accessor(wide?new Uint32Array(indices):new Uint16Array(indices),
        'SCALAR',wide?UNSIGNED_INT:UNSIGNED_SHORT,ELEMENTS),
      material:materialId,mode:4,extras:{slot}
    };
  }

  const duration=8;
  const rate=200/duration;
  function readingAtTime(reading,seconds){
    if(!Number.isFinite(reading)||reading<0||reading>100||!Number.isFinite(seconds))
      throw new RangeError('Expected a reading from 0 to 100 and a finite time in seconds.');
    const step=Math.max(0,Math.min(seconds,duration))*rate-reading;
    return step<0?-step:step<=100?step:200-step;
  }
  function sweep(spec,targets,accessor){
    const reading=spec.values['gauge.reading'];
    // Read every one-percent pose from the scene solver. Adjacent rotations
    // are always under 5°, even for the pinion's unwrapped 405° traverse.
    const poses=Array.from({length:101},(_,value)=>
      I.resolve(I.patch(spec,{'gauge.reading':value})).mechanism.rotationDeg);
    const times=Float32Array.from({length:201},(_,i)=>i/rate);
    const input=accessor(times,'SCALAR',FLOAT,null,true);
    const samplers=[],channels=[];
    for(const {node,jointId} of targets){
      const samples=new Float32Array(4*times.length);
      for(let i=0;i<times.length;i++){
        const point=Math.round(readingAtTime(reading,i/rate));
        samples.set(quaternion(poses[point][jointId]),i*4);
      }
      const output=accessor(samples,'VEC4',FLOAT);
      const sampler=samplers.push({input,output,interpolation:'LINEAR'})-1;
      channels.push({sampler,target:{node,path:'rotation'}});
    }
    return {
      name:'Reading sweep',channels,samplers,
      extras:{autoplay:false,startPercent:reading,durationSeconds:duration,percentPerSecond:rate}
    };
  }
  function encode(input,options={}){
    if(!options||typeof options!=='object'||Array.isArray(options)||
      Object.keys(options).some(k=>k!=='animation')||
      (options.animation!==undefined&&typeof options.animation!=='boolean'))
      throw new TypeError('Expected options with an optional animation boolean.');
    const spec=I.canonical(input);
    const {parts,materials,values,labelPresent}=preview.state(spec);
    const readingLocked=spec.locks.includes('gauge.reading');
    const root={
      name:gauge.id,children:[],
      extras:{
        component:gauge.id,instanceId:'gauge',mount:'mount.back',
        reading:values['gauge.reading'],readingLocked,
        construction:values['gauge.construction'],ornament:values['gauge.ornament'],
        label:values['gauge.label'],labelPresent,style:values['presentation.style']
      }
    };
    const doc={
      asset:{version:'2.0',generator:'Nocturne Materials Explorer',extras:{model:spec.model,component:gauge.id}},
      scene:0,scenes:[{name:'Gauge',nodes:[0]}],
      nodes:[root],meshes:[],materials:[],accessors:[],bufferViews:[]
    };
    const {accessor,finish}=binary(doc);
    const bound=new Map(),targets=[];
    function bind(slot){
      if(!bound.has(slot)){
        if(!Object.hasOwn(materials,slot))throw new Error('Unbound material slot '+slot+'.');
        bound.set(slot,doc.materials.push(material(slot,materials[slot]))-1);
      }
      return bound.get(slot);
    }
    for(const part of parts){
      const {id,name,jointId,originMm,rotationDeg,pieces}=part;
      const node={
        name:id,translation:originMm.map(metres),rotation:quaternion(rotationDeg),
        extras:{partId:id,name,originMm,rotationDeg}
      };
      if(attachments.get(id))node.extras.attachment=attachments.get(id);
      if(pieces.length){
        const primitives=pieces.map(p=>primitive(p,accessor,bind(p.slot)));
        node.mesh=doc.meshes.push({name,primitives})-1;
      }
      const index=doc.nodes.push(node)-1;
      root.children.push(index);
      if(jointId){
        const joint=joints.get(jointId);
        if(!joint||joint.part!==id)throw new Error('Unexpected joint on '+id+'.');
        node.extras.jointId=jointId;
        if(joint.teeth)Object.assign(node.extras,{teeth:joint.teeth,phaseDeg:joint.phaseDeg});
        if(joint.limitsDeg)node.extras.limitsDeg=joint.limitsDeg;
        targets.push({node:index,jointId});
      }
    }
    if(!readingLocked&&options.animation!==false&&targets.length)
      doc.animations=[sweep(spec,targets,accessor)];
    return finish();
  }
  return Object.freeze({encode,readingAtTime,duration});
});
