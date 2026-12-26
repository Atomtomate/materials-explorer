'use strict';
// node --test library/station/live-scene.test.cjs
// node library/station/live-scene.test.cjs --webgl  (includes offline Chromium)
const {test}=require('node:test');
const assert=require('node:assert/strict');
const path=require('node:path');
const S=require('./engine.js');
const H=require('./live-scene.js');
const P=require('../mechanism/preview.js');
const stock=new Map(S.catalog.materials.map(m=>[m.id,m]));
const byId=(s,id)=>s.parts.find(p=>p.id===id);

test('all four station views retain both mounts and all bound materials at each power',()=>{
  for(const view of ['full','lamp','gauge','movement'])for(const lens of ['amber','ruby','green']){
    for(const power of [0,.4,1]){
      const doc=S.create({'scene.view':view,'lamp.lens':lens,'lamp.power':power,
        'scene.yawDeg':12,'scene.tiltDeg':-9},['scene.host','scene.view','lamp.lens']);
      const resolved=S.resolve(doc),s=H.state(doc);
      assert.deepEqual(s.values,resolved.values);
      assert.equal(s.spanMm,resolved.camera.spanMm);
      assert.deepEqual(s.centerMm,resolved.camera.centerMm);
      assert.equal(s.stage.spanMm,170);
      assert.deepEqual(s.stage.centerMm,[0,0,0]);
      const origin=s.stage.signal.originMm;
      assert.deepEqual(origin,[39,3,0]);
      assert.deepEqual([...byId(s,'lamp').model.slice(12,15)],origin);
      assert.deepEqual(byId(s,'case').originMm,[-24,3,0]);
      assert.equal(s.stage.signal.power,power);
      assert.deepEqual(s.stage.signal.transmittedRGB,stock.get(lens).transmittedRGB);
      assert.deepEqual(s.stage.signal.emissionRGB,stock.get('lampCore').emissionRGB);
      for(const row of resolved.instances)for(const [slot,ref] of Object.entries(row.bindings)){
        const m=s.materials[slot];
        assert.equal(m.id,ref.id);
        assert.equal(m.version,ref.version);
        assert.equal(m.type,stock.get(ref.id).type);
        assert([...m.linearRGB,m.roughness,m.metallic,m.wear].every(Number.isFinite));
      }
    }
  }
});

test('the panel, gauge and lamp inherit shared settings and support local finishes',()=>{
  const base=S.create({'materials.alloy':'nickel','materials.wear':.26,'materials.roughness':.46});
  const m=H.state(base).materials;
  for(const slot of ['housing','hardware','lampHousing']){
    assert.equal(m[slot].id,'nickel');
    assert.equal(m[slot].wear,.26);
    assert.equal(m[slot].roughness,.46);
  }
  const edited=H.state(S.patch(base,{'lamp.alloy':'brass','lamp.roughness':.315,'lamp.wear':.42,
    'gauge.alloy':'copper','gauge.roughness':.265,'gauge.wear':.83})).materials;
  assert.deepEqual(edited.hardware,m.hardware);
  assert.deepEqual(edited.steel,m.steel);
  assert.deepEqual(edited.lampLens,m.lampLens);
  assert.deepEqual(edited.lampCore,m.lampCore);
  assert.deepEqual([edited.lampHousing.id,edited.lampHousing.roughness,edited.lampHousing.wear],['brass',.315,.42]);
  assert.deepEqual([edited.housing.id,edited.housing.roughness,edited.housing.wear],['copper',.265,.83]);
});

test('a translated gauge reuses the unchanged mesh and every joint in the v1 preview',()=>{
  const doc=S.create({'gauge.reading':13,'gauge.label':'3A','lamp.power':0});
  const standalone=P.state(S.projectGauge(doc));
  const station=H.state(doc);
  for(const p of standalone.parts){
    const mounted=byId(station,p.id);
    assert.equal(mounted.rotationDeg,p.rotationDeg);
    assert.equal(mounted.jointId,p.jointId);
    assert.deepEqual([...mounted.model.slice(0,12)],[...p.model.slice(0,12)]);
    const expected=p.originMm.map((x,i)=>x+[-24,3,0][i]);
    assert.deepEqual(mounted.originMm,expected);
    mounted.model.slice(12,15).forEach((x,i)=>assert(Math.abs(x-expected[i])<.00001));
    p.pieces.forEach((piece,i)=>assert.equal(mounted.pieces[i],piece));
  }
  const moved=H.state(S.patch(doc,{'lamp.power':.84,'lamp.lens':'ruby','gauge.reading':92}));
  for(const part of station.parts){
    const next=byId(moved,part.id);
    if(!part.jointId)assert.deepEqual(next.model,part.model);
    part.pieces.forEach((piece,i)=>assert.equal(next.pieces[i],piece));
  }
});

if(process.argv.includes('--webgl'))test('live optical response and repeated gestures in offline Chromium',async()=>{
  const {launch}=require('../../../../../tools/browser.cjs');
  const browser=await launch();
  try{
    const page=await browser.newPage({viewport:{width:720,height:360}});
    const faults=[];
    page.on('pageerror',err=>faults.push(err.message));
    await page.setContent('<canvas width="720" height="360"></canvas>');
    for(const name of ['../scenes/data','../scenes/engine','../mechanism/mesh','../mechanism/preview',
      '../mechanism/view','data','engine','panel-mesh','lamp-mesh','live-scene']){
      await page.addScriptTag({path:path.resolve(__dirname,name+'.js')});
    }
    const result=await page.evaluate(()=>{
      const canvas=document.querySelector('canvas'),viewer=MechanismView.create(canvas);
      const gl=canvas.getContext('webgl2');
      let uploads=0;
      const bufferData=gl.bufferData.bind(gl);
      gl.bufferData=(...args)=>{uploads++;bufferData(...args)};
      const base=Station.create({'scene.view':'lamp'});
      function capture(changes){
        const scene=StationView.state(Station.patch(base,changes));
        viewer.draw(scene);
        const w=canvas.width,h=canvas.height,rgba=new Uint8Array(4*w*h);
        gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,rgba);
        const error=gl.getError();
        if(error!==0)throw new Error('Station draw failed with WebGL error '+error);
        const zones=[[0,0,0,0],[0,0,0,0],[0,0,0,0]];
        for(let y=0;y<h;y++)for(let x=0;x<w;x++){
          const r=Math.hypot(x+.5-w/2,y+.5-h/2)*scene.spanMm/w;
          const i=r<2.4?0:r>5.2&&r<10.2?1:r>16.8&&r<20.6?2:-1;
          if(i<0)continue;
          const offset=(y*w+x)*4;
          for(let k=0;k<3;k++)zones[i][k]+=rgba[offset+k];
          zones[i][3]++;
        }
        return zones.map(([r,g,b,n])=>[r/n,g/n,b/n]);
      }
      capture({});
      const first=uploads;
      const pairs=[];
      for(const [lens,rig] of [['amber','bench'],['ruby','platform'],['green','parlour']]){
        const levels=[0,.4,1].map(power=>capture({'lamp.lens':lens,'lamp.power':power,'environment.id':rig}));
        pairs.push({lens,levels});
      }
      for(const [width,view] of [[504,'full'],[360,'movement'],[720,'gauge'],[720,'lamp']]){
        canvas.width=width;canvas.height=width/2;
        capture({'scene.view':view,'scene.yawDeg':14,'scene.tiltDeg':-15,'lamp.wear':.9});
      }
      viewer.dispose();
      return {pairs,first,uploads};
    });
    assert.deepEqual(faults,[]);
    assert(result.first>0);
    assert.equal(result.uploads,result.first);
    for(const {lens,levels} of result.pairs){
      const [dark,half,on]=levels,channel=lens==='green'?1:0;
      const mean=rgb=>(rgb[0]+rgb[1]+rgb[2])/3;
      assert(mean(half[0])>mean(dark[0])+10,lens+' partial power');
      assert(mean(on[0])>mean(half[0])+3,lens+' full power');
      assert(dark[1][channel]>Math.min(...dark[1])+18,lens+' retains tint when off');
      assert(on[1][channel]>Math.min(...on[1])+18,lens+' retains tint when lit');
      assert(on[2][channel]>dark[2][channel]+1,lens+' spill reaches the rim');
    }
  }finally{await browser.close()}
});
