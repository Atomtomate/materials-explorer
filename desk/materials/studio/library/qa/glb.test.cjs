'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const crypto=require('node:crypto');
const {spawnSync}=require('node:child_process');
const I=require('../scenes/engine.js');
const preview=require('../mechanism/preview.js');
const glb=require('../mechanism/glb.js');
const cuff=require('../scenes/examples/cuff.json');
const digest=bytes=>crypto.createHash('sha256').update(bytes).digest('hex');
const close=(a,b,tol=1e-6)=>assert.ok(Math.abs(a-b)<=tol,a+' != '+b);

// Decode the binary independently of the exporter. Every accessor and view
// must be in bounds, tightly packed and contain only legal glTF data types.
function parse(bytes){
  const buf=Buffer.from(bytes.buffer,bytes.byteOffset,bytes.byteLength);
  const u32=offset=>buf.readUInt32LE(offset);
  assert.equal(buf.toString('ascii',0,4),'glTF');
  assert.equal(u32(4),2);
  assert.equal(u32(8),buf.length);
  assert.equal(u32(12)%4,0);
  assert.equal(buf.toString('ascii',16,20),'JSON');
  const end=20+u32(12);
  const json=buf.toString('utf8',20,end);
  assert.match(json,/} {0,3}$/);
  const doc=JSON.parse(json);
  assert.equal(doc.asset.version,'2.0');
  assert.equal(buf.toString('ascii',end+4,end+8),'BIN\0');
  assert.equal(u32(end)%4,0);
  assert.equal(end+8+u32(end),buf.length);
  assert.deepEqual(doc.buffers,[{byteLength:u32(end)}]);
  assert.equal(doc.accessors.length,doc.bufferViews.length);
  const binary=buf.subarray(end+8);
  let cursor=0;
  const arrays=doc.accessors.map((accessor,k)=>{
    const {bufferView,componentType,count,type}=accessor;
    const view=doc.bufferViews[bufferView];
    const Constructor={5123:Uint16Array,5125:Uint32Array,5126:Float32Array}[componentType];
    const length=count*{SCALAR:1,VEC3:3,VEC4:4}[type];
    assert.equal(bufferView,k);
    assert.ok(Constructor&&Number.isInteger(count)&&count>0);
    assert.equal(view.buffer,0);
    assert.equal(view.byteOffset,cursor);
    assert.equal(view.byteLength,length*Constructor.BYTES_PER_ELEMENT);
    const stop=cursor+view.byteLength;
    assert.ok(stop<=binary.length);
    cursor=Math.ceil(stop/4)*4;
    for(let i=stop;i<cursor;i++)assert.equal(binary[i],0);
    const data=new Constructor(binary.buffer,binary.byteOffset+view.byteOffset,length);
    assert.ok(data.every(Number.isFinite));
    return data;
  });
  assert.equal(cursor,binary.length);
  function read(index,type,target){
    assert.equal(doc.accessors[index].type,type);
    assert.equal(doc.bufferViews[index].target,target);
    return arrays[index];
  }
  return {doc,read};
}

function verifyPrimitive(file,prim,piece){
  const {doc,read}=file;
  assert.equal(prim.mode,4);
  assert.equal(prim.extras.slot,piece.slot);
  assert.equal(doc.materials[prim.material].extras.slot,piece.slot);
  const {POSITION,NORMAL}=prim.attributes;
  const pos=read(POSITION,'VEC3',34962),norm=read(NORMAL,'VEC3',34962);
  const idx=read(prim.indices,'SCALAR',34963);
  assert.ok(pos instanceof Float32Array&&norm instanceof Float32Array);
  assert.ok(idx instanceof Uint16Array||idx instanceof Uint32Array);
  assert.equal(idx.length%3,0);
  assert.equal(idx.length,piece.indices.length);
  assert.equal(pos.length,piece.positions.length);
  assert.equal(norm.length,pos.length);
  assert.ok(idx.every((n,i)=>n<pos.length/3&&n===piece.indices[i]));
  const min=[Infinity,Infinity,Infinity],max=[-Infinity,-Infinity,-Infinity];
  for(let i=0;i<pos.length;i+=3){
    for(let n=0;n<3;n++){
      const p=pos[i+n];
      assert.equal(p,Math.fround(piece.positions[i+n]/1000));
      if(Math.abs(norm[i+n]-piece.normals[i+n])>1e-6)assert.fail('Incorrect part normal');
      min[n]=Math.min(min[n],p);
      max[n]=Math.max(max[n],p);
    }
    const length=Math.hypot(norm[i],norm[i+1],norm[i+2]);
    if(Math.abs(length-1)>1e-6)assert.fail('Expected unit normal');
  }
  assert.deepEqual(doc.accessors[POSITION].min,min);
  assert.deepEqual(doc.accessors[POSITION].max,max);
}

test('the assembled mesh preserves every local triangle, pivot, slot and finish in metres',()=>{
  const spec=I.create({'gauge.alloy':'nickel','gauge.roughness':.36,'gauge.wear':.79});
  const state=preview.state(spec);
  const file=parse(glb.encode(spec)),{doc}=file,root=doc.nodes[0];
  assert.deepEqual(doc.asset.extras,{model:spec.model,component:I.catalog.component.id});
  assert.equal(doc.scene,0);
  assert.deepEqual(doc.scenes,[{name:'Gauge',nodes:[0]}]);
  assert.equal(doc.cameras,undefined);
  assert.equal(doc.extensions,undefined);
  assert.equal(root.name,'nocturne.gauge@1');
  assert.equal(root.extras.mount,'mount.back');
  assert.equal(root.extras.reading,65);
  assert.equal(root.extras.label,'VOLUME');
  assert.equal(root.extras.labelPresent,true);
  assert.equal(doc.meshes.length,state.parts.length);
  assert.equal(doc.nodes.length,state.parts.length+1);
  assert.deepEqual(root.children,state.parts.map((_,k)=>k+1));
  assert.deepEqual(doc.materials.map(m=>m.extras.slot).sort(),Object.keys(state.materials).sort());
  for(const mat of doc.materials){
    const {slot}=mat.extras;
    const {id,version,type,name,wear,roughness,metallic,linearRGB}=state.materials[slot];
    assert.deepEqual(mat.extras,{slot,id,version,type,name,wear});
    assert.equal(mat.alphaMode,slot==='cover'?'BLEND':undefined);
    assert.deepEqual(mat.pbrMetallicRoughness,{
      baseColorFactor:[...linearRGB,slot==='cover' ? .11 : 1],
      roughnessFactor:roughness,metallicFactor:metallic
    });
  }
  for(const [index,part] of state.parts.entries()){
    const node=doc.nodes[index+1],mesh=doc.meshes[node.mesh];
    assert.equal(node.name,part.id);
    assert.equal(node.extras.partId,part.id);
    assert.equal(node.extras.attachment,I.catalog.component.parts.find(p=>p.id===part.id).attachment);
    assert.equal(mesh.name,part.name);
    assert.equal(node.extras.name,part.name);
    assert.equal(node.extras.rotationDeg,part.rotationDeg);
    assert.deepEqual(node.extras.originMm,part.originMm);
    assert.deepEqual(node.translation,part.originMm.map(n=>n/1000));
    const [x,y,z,w]=node.rotation;
    assert.equal(x,0);
    assert.equal(y,0);
    close(Math.hypot(z,w),1);
    close(w*w-z*z,part.model[0]);
    close(2*z*w,part.model[1]);
    assert.equal(node.extras.jointId??null,part.jointId);
    if(part.jointId){
      const joint=I.catalog.component.joints.find(j=>j.id===part.jointId);
      assert.equal(node.extras.attachment,joint.attachment);
      assert.equal(node.extras.teeth,joint.teeth);
      assert.equal(node.extras.phaseDeg,joint.phaseDeg);
    }
    assert.equal(mesh.primitives.length,part.pieces.length);
    mesh.primitives.forEach((p,i)=>verifyPrimitive(file,p,part.pieces[i]));
  }
});

test('all twenty control exports keep the active assembly and track only fitted joints',()=>{
  const matrix=I.matrix();
  assert.equal(matrix.length,20);
  for(const spec of matrix){
    const {doc}=parse(glb.encode(spec));
    const assembly=I.resolve(spec).mechanism.parts;
    assert.deepEqual(doc.nodes.slice(1).map(n=>n.name),assembly);
    assert.equal(doc.nodes[0].extras.style,spec.values['presentation.style']);
    const active=I.catalog.component.joints.filter(j=>assembly.includes(j.part));
    const animated=doc.animations[0].channels.map(c=>doc.nodes[c.target.node].name);
    assert.deepEqual(animated,active.map(j=>j.part));
  }
});

test('unlocked sweeps travel through both stops, preserve the tooth ratio and return to the exact authored pose',()=>{
  assert.equal(glb.duration,8);
  assert.throws(()=>glb.readingAtTime(101,2),RangeError);
  assert.throws(()=>glb.readingAtTime(55,NaN),RangeError);
  for(const start of [0,37,65,100]){
    assert.equal(glb.readingAtTime(start,-1),start);
    assert.equal(glb.readingAtTime(start,9),start);
    close(glb.readingAtTime(start,start/25),0);
    close(glb.readingAtTime(start,(100+start)/25),100);
  }
  const spec=I.create({'gauge.reading':37}),{doc,read}=parse(glb.encode(spec));
  assert.equal(doc.animations.length,1);
  const clip=doc.animations[0];
  assert.equal(clip.extras.autoplay,false);
  assert.equal(clip.extras.startPercent,37);
  assert.equal(clip.channels.length,3);
  assert.equal(clip.samplers.length,3);
  const tracks={};
  for(const {target,sampler} of clip.channels){
    const node=doc.nodes[target.node],sam=clip.samplers[sampler];
    assert.equal(target.path,'rotation');
    assert.equal(sam.interpolation,'LINEAR');
    const t=read(sam.input,'SCALAR'),q=read(sam.output,'VEC4');
    assert.deepEqual(doc.accessors[sam.input].min,[0]);
    assert.deepEqual(doc.accessors[sam.input].max,[8]);
    assert.equal(t.length,201);
    assert.equal(q.length,t.length*4);
    let angle=node.extras.rotationDeg;
    const degrees=tracks[node.extras.jointId]=[];
    for(let i=0;i<t.length;i++){
      assert.equal(t[i],Math.fround(i/25));
      const [x,y,z,w]=q.subarray(4*i,4*i+4);
      assert.equal(x,0);
      assert.equal(y,0);
      close(Math.hypot(z,w),1);
      if(i){
        const prevZ=q[4*i-2],prevW=q[4*i-1];
        const diff=2*Math.atan2(prevW*z-prevZ*w,prevZ*z+prevW*w)*180/Math.PI;
        assert.ok(Math.abs(diff)<5);
        angle+=diff;
      }
      if(i===0||i===200)node.rotation.forEach((v,n)=>close(q[4*i+n],v));
      degrees.push(angle);
    }
  }
  assert.deepEqual(Object.keys(tracks).sort(),['driver','pinion','reading']);
  for(let i=0;i<=200;i++){
    const expected=i<37?37-i:i<=137?i-37:237-i;
    close(glb.readingAtTime(37,i/25),expected);
    const rotations=I.resolve(I.patch(spec,{'gauge.reading':expected})).mechanism.rotationDeg;
    for(const id of Object.keys(tracks))close(tracks[id][i],rotations[id],2e-5);
    close(tracks.pinion[i]-tracks.pinion[0],-1.5*(tracks.driver[i]-tracks.driver[0]),3e-5);
  }
  close(tracks.pinion[137]-tracks.pinion[37],405,2e-5);
});

test('static and locked exports suppress motion, retain captions and reject damaged graphs',()=>{
  const locked=I.create({'gauge.label':'音','gauge.reading':22},['gauge.reading']);
  const copy=structuredClone(locked);
  const {doc}=parse(glb.encode(locked,{animation:true}));
  assert.deepEqual(copy,locked);
  assert.equal(doc.animations,undefined);
  assert.equal(doc.nodes[0].extras.readingLocked,true);
  assert.equal(doc.nodes[0].extras.reading,22);
  assert.equal(doc.nodes[0].extras.label,'音');
  assert.equal(doc.nodes[0].extras.labelPresent,false);
  assert.ok(!doc.nodes.some(n=>n.name==='scale.label'));
  const empty=parse(glb.encode(I.create({'gauge.label':''}),{animation:false})).doc;
  assert.equal(empty.animations,undefined);
  assert.equal(empty.nodes[0].extras.label,'');
  assert.equal(empty.nodes[0].extras.labelPresent,false);
  assert.equal(empty.nodes[0].extras.readingLocked,false);
  const simple=parse(glb.encode(I.create({'gauge.construction':1,'gauge.ornament':'sparse','gauge.reading':100}))).doc;
  assert.equal(simple.animations[0].channels.length,1);
  assert.equal(simple.nodes[simple.animations[0].channels[0].target.node].name,'hand');
  assert.ok(!simple.nodes.some(n=>n.name.startsWith('movement.')));
  assert.throws(()=>glb.encode(cuff,{explode:1}),TypeError);
  assert.throws(()=>glb.encode(cuff,{animation:1}),TypeError);
  copy.instances[1].transform.translationMm[0]=4;
  assert.throws(()=>glb.encode(copy),I.InputError);
});

test('classic scripts and Node agree byte for byte, independent of host, camera or environment',()=>{
  const hash=digest(glb.encode(cuff));
  const other=I.patch(cuff,{'scene.host':'cabinet','scene.view':'movement','environment.id':'platform'});
  assert.equal(digest(glb.encode(other)),hash);
  const context=vm.createContext({TextEncoder,TextDecoder,atob,btoa});
  for(const file of ['scenes/data.js','scenes/engine.js','mechanism/mesh.js','mechanism/preview.js','mechanism/glb.js']){
    const source=fs.readFileSync(path.join(__dirname,'..',file),'utf8');
    vm.runInContext(source,context,{filename:file});
  }
  assert.equal(digest(vm.runInContext('GaugeGLB.encode(Instrument.create())',context)),hash);
});

test('CLI reads a scene or stdin, emits a digest and preserves existing files',t=>{
  const studio=path.resolve(__dirname,'../..');
  const work=path.join(studio,'.work');
  fs.mkdirSync(work,{recursive:true});
  const dir=fs.mkdtempSync(path.join(work,'glb-test-'));
  t.after(()=>{
    assert.equal(path.dirname(fs.realpathSync(dir)),fs.realpathSync(work));
    fs.rmSync(dir,{recursive:true,force:true});
  });
  const cli=(args,input='')=>spawnSync(process.execPath,['library/mechanism/export.cjs',...args],{
    cwd:studio,windowsHide:true,input,encoding:'utf8'
  });
  const out=path.join(dir,'named asset.glb');
  const fromFile=cli(['library/scenes/examples/cuff.json','--out',out]);
  assert.equal(fromFile.status,0,fromFile.stderr);
  const result=JSON.parse(fromFile.stdout);
  assert.equal(result.file,out);
  assert.equal(result.sha256,digest(glb.encode(cuff)));
  assert.equal(result.bytes,fs.statSync(out).size);
  assert.equal(result.animationSeconds,8);
  const collision=cli(['-','--out',out],JSON.stringify(I.create({'gauge.reading':3})));
  assert.equal(collision.status,2);
  assert.equal(JSON.parse(collision.stderr).error.code,'EEXIST');
  assert.equal(digest(fs.readFileSync(out)),result.sha256);
  const alt=path.join(dir,'static.glb');
  const invalid=cli(['--out',alt],'{}');
  assert.equal(invalid.status,2);
  assert.equal(fs.existsSync(alt),false);
  assert.equal(cli(['--out',alt+'.json']).status,2);
  const fromStdin=cli(['-','--out',alt,'--static'],JSON.stringify(cuff));
  assert.equal(fromStdin.status,0,fromStdin.stderr);
  assert.equal(JSON.parse(fromStdin.stdout).animationSeconds,0);
  assert.equal(parse(fs.readFileSync(alt)).doc.animations,undefined);
  const station=require('../station/engine.js');
  const panel=station.create({'scene.view':'lamp','lamp.lens':'ruby','gauge.reading':38,'gauge.alloy':'copper'},
    ['scene.host','scene.view','lamp.lens','gauge.reading']);
  const gauge=path.join(dir,'station gauge.glb');
  const fromPanel=cli(['-','--out',gauge],JSON.stringify(panel));
  assert.equal(fromPanel.status,0,fromPanel.stderr);
  const info=JSON.parse(fromPanel.stdout);
  assert.equal(info.component,'nocturne.gauge@1');
  assert.equal(info.reading,38);
  assert.equal(info.animationSeconds,0);
  assert.equal(info.sha256,digest(glb.encode(station.projectGauge(panel))));
  const malformed=structuredClone(panel);
  malformed.instances[2].bindings.lampLens.id='amber';
  const target=path.join(dir,'bad station.glb');
  assert.equal(cli(['-','--out',target],JSON.stringify(malformed)).status,2);
  assert.equal(fs.existsSync(target),false);
});
