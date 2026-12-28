'use strict';
// node --test scenes/tide_gate/air/reach/verify_shore.cjs
const assert=require('node:assert/strict');
const test=require('node:test');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const {createHash}=require('node:crypto');
const sharp=require('node:module').createRequire(require.resolve('../../../../composer/package.json'))('sharp');
const file=f=>path.join(__dirname,f);
const digest=f=>createHash('sha256').update(fs.readFileSync(file(f))).digest('hex');
const read=f=>JSON.parse(fs.readFileSync(file(f),'utf8'));
const deck=vm.runInNewContext(fs.readFileSync(file('shore/readings.js'),'utf8')+'\nshoreline');
const close=(v,w,t=1e-6)=>assert(Math.abs(v-w)<t,v+' differs from '+w);
const digestD='da70ef74c050082bce8719f3481bce5075352753131fdde2d9ff90dd8363fb71';

test('The small cap window distinguishes metal, open background and mixed edges',()=>{
  const q=read('shore/eyelet.json'),source=read('shore/F/metrics.json').sets[1827];
  const {bands}=require('./eyelet.cjs');
  for(const [k,h] of Object.entries(q.inputs))assert.equal(digest(k),h);
  assert.equal(q.meter,digest('eyelet.cjs'));
  assert.deepEqual(q.camera,read('rays.json').camera);
  assert.deepEqual(q.rect,[1400,432,1413,448]);
  assert.deepEqual(q.device,source.D.meta.device);
  for(const label of ['D','E','F']){
    const ref=label==='E'?read('shore/E/metrics.json').sets[1827].E:source[label];
    assert.equal(q.receipts[label],ref.meta.receipt);
  }
  assert.equal(q.pixels.length,208);
  const coords=new Set();
  for(const p of q.pixels){
    assert(p.x>=1400&&p.x<1413&&p.y>=432&&p.y<448);
    coords.add(p.x+'-'+p.y);
    assert(p.samples>=0&&p.samples<=16);
    assert(p.front?p.depth<13:p.depth>44.57);
  }
  assert.equal(coords.size,208);
  for(const k of ['all','metal','background','mixed']){
    const b=bands(q,k==='all'?undefined:k);
    const f=q.results[k];
    assert.equal(b.n,k==='all'?208:q.count[k]);
    assert.equal(b.n,f.n);
    for (const label of ['D','E','F'])
      for(const field of Object.keys(b[label]))close(b[label][field],f[label][field]);
  }
  for(const label of ['E','F']){
    const total=['metal','background','mixed'].reduce((sum,k)=>
        sum+q.results[k][label].signed*q.results[k].n,0);
    close(total/208,q.results.all[label].signed);
  }
});

test('F carries a low skirt into the final ten columns while keeping upper light',()=>{
  const a=read('shore/E/metrics.json').sets[1827];
  const b=read('shore/F/metrics.json').sets[1827];
  for(const k of ['D','open']){
    assert.equal(a[k].meta.receipt,b[k].meta.receipt);
    assert.equal(a[k].hash,b[k].hash);
  }
  const tail=shot=>{
    const v=shot.outer.values.slice(6);
    assert.equal(v[0].x,1466);
    assert.equal(v.length,10);
    const sum=k=>v.reduce((n,r)=>n+r[k],0);
    return {lower:sum('lower')/sum('positive'),top:sum('upper')/90,bottom:sum('lower')/40};
  };
  const d=tail(b.D),e=tail(a.E),f=tail(b.F);
  close(d.lower,.06203,5e-6);
  close(e.lower,.06578,5e-6);
  close(f.lower,.27452,5e-6);
  assert(f.top>.5*e.top && f.top<e.top);
  assert(f.bottom>4*e.bottom);
  assert(b.F.outer.peak/b.D.outer.peak>.71 && b.F.outer.peak/b.D.outer.peak<.72);
  close(b.F.outer.area,b.D.outer.area,.0003);
  assert(b.F.outer.widthSD>b.D.outer.widthSD);
});

test('The guarded flank stays beyond the actual core paths and the nominal beam',()=>{
  const paths=read('rays.json'),audit=read('shore/'+deck.variant+'/audit.json');
  const leg=audit.maps.wall.rightOnlyT,mask=paths.receiverMasks.waterCore;
  const geo=read('shore/cliff.json'),s=geo.spot;
  for(const [name,h] of Object.entries(geo.inputs)){
    const file=['wind.py','wall.py'].includes(name)?'../'+name:name;
    assert.equal(digest(file),h);
  }
  assert.equal(geo.fields.D.source,digestD);
  assert.deepEqual(geo.camera,paths.camera);
  assert(!Object.values(geo.lamps).some(Boolean));
  assert.equal(Object.values(geo.hits).reduce((a,b)=>a+b),64*72);
  for(const [label,p] of Object.entries(geo.fields)){
    assert.equal(p.grid.length,18);
    for (const row of p.grid)assert(row.length===16 && row.every(t=>t>=0 && t<=1));
    if(label!=='D')assert.equal(p.source,digest('shore/'+label+'/drift.py'));
    assert(p.maxError<.005);
    const total=p.grid.flat().reduce((a,b)=>a+b);
    close(p.whole.lower,p.grid.slice(14).flat().reduce((a,b)=>a+b)/total);
  }
  close(s.halfAngle,6.4);
  close(s.radius_m,.06775);
  close(s.ball.separation_m,.16252,5e-5);
  assert(s.limitHalfAngle>6.78 && s.limitHalfAngle<6.79);
  assert(s.point.separation_m>s.ball.separation_m);
  const [x0,y0]=s.exit,[nx,ny]=s.normal;
  close(s.initialGap,s.offset-x0*nx-y0*ny);
  close(s.ball.coordinateGap,s.initialGap-s.radius_m*Math.hypot(nx,ny)
     -s.ball.travelBound_m*s.ball.normalSpeedMax);
  const points=new Set(),eye=paths.camera[0],margin=[],distance=[],z=[],lamp=[];
  const hit=(x,y)=>{
    const f=1536*32/36,v=432-y;
    const d=[(x-768)*Math.hypot(1,.012),f-.012*v,v+.012*f];
    return eye.map((a,i)=>a-eye[2]*d[i]/d[2]);
  };
  for(const [y,x0,x1] of mask.scanlines)for(let x=x0;x<x1;x++){
    points.add(x+'-'+y);
    const target=hit(x+.5,y+.5);
    const h=eye[2]*(1-(geo.depthBounds[0]-eye[1])/(target[1]-eye[1]));
    z.push(h);
    assert.equal(leg['core-eye-'+x+'-'+y],1);
    lamp.push(leg['core-light-'+x+'-'+y]);
    for(const [i,j] of [[0,0],[1,0],[0,1],[1,1],[.5,.5]]){
      const b=hit(x+i,y+j);
      for(const a of [s.exit,eye]){
        const [l,h]=geo.depthBounds.map(y=>(y-a[1])/(b[1]-a[1])).sort((u,v)=>u-v);
        const endpoints=[Math.max(l,0),Math.min(h,1)];
        if(endpoints[0]>endpoints[1])continue;
        const gap=Math.min(...endpoints.map(t=>
            s.offset-nx*(a[0]+t*(b[0]-a[0]))-ny*(a[1]+t*(b[1]-a[1]))));
        (i===.5?distance:margin).push(gap);
      }
    }
  }
  for(let y=492;y<495;y++)for(let x=1346;x<1365;x++)assert(points.has(x+'-'+y));
  assert(Math.max(...z)<.126);
  assert.equal(lamp.filter(n=>n<1).length,222);
  close(Math.min(...lamp),.83749,1.e-5);
  assert(Math.min(...distance)>1.28);
  assert(Math.min(...margin)>.74);
});

test('The local test keeps wall D, cameras, circuits and measured paths fixed',async()=>{
  assert.equal(digest('../wall.py'),digestD);
  const variants=fs.readdirSync(file('shore')).filter(q=>/^[E-G]$/.test(q));
  assert(variants.includes(deck.variant));
  assert.equal(Object.keys(deck.index).length,3*deck.seeds.length);
  for(const name of variants){
    const folder='shore/'+name+'/';
    const result=read(folder+'metrics.json'),audit=read(folder+'audit.json');
    assert.equal(result.variant,name);
    assert.equal(result.source,digest(folder+'drift.py'));
    assert.equal(result.wall,digestD);
    assert.equal(result.wind,digest('../wind.py'));
    assert.equal(result.script,digest('shore.py'));
    assert.equal(result.meter,digest('shore.cjs'));
    assert.equal(result.check,digest(folder+'audit.json'));
    for(const [k,h] of Object.entries(audit.inputs)){
      const p=k==='drift.py'?folder+k:['wind.py','wall.py'].includes(k)?'../'+k:k;
      assert.equal(digest(p),h);
    }
    const a=audit.maps.wall,b=audit.maps.drift;
    assert.deepEqual(a.support,b.support);
    assert.deepEqual(a.rightOnlyT,b.rightOnlyT);
    assert.equal(audit.paths.total,1029);
    assert.equal(audit.paths.crossingDepth,540);
    assert(audit.paths.minGuard_m>1);
    assert.equal(audit.paths.maxTransmissionDifference,0);
    for(const value of [a,b]){
      assert.equal(value.edge.count,6144);
      assert(value.edge.maxPerM<1.e-7);
    }
    for(const n of [128,256]){
      for(const volume of ['whole','outer'])
        close(a[n][volume].crossSection_m2/b[n][volume].crossSection_m2,1,.001);
      assert(audit.tests[n].maxProtectedTau<1.e-5);
      assert(audit.tests[n].relativeL1<.002);
    }
    assert(audit.tests[256].relativeL1<audit.tests[128].relativeL1);
    if(name===deck.variant){
      assert.equal(result.source,digest('../drift.py'));
      assert.deepEqual(result.seeds,Array.from(deck.seeds));
    }
    for(const [seed,set] of Object.entries(result.sets)){
      const d=set.D.meta;
      for(const label of ['D',name,'open']){
        const frame=set[label],m=frame.meta;
        assert.equal(m.mood,'day');
        assert.equal(m.crop,'bank');
        assert.equal(m.samples,24);
        assert.equal(m.seed,+seed);
        assert.deepEqual(m.rect,[1260,396,1512,594]);
        assert.equal(m.variant,label==='D'?digestD:label==='open'?null:result.source);
        for(const [k,on] of Object.entries(m.lights)){
          assert.equal(on,false);
          assert.equal(m.peaks[k],0);
        }
        for(const k of ['mood','seed','samples','rect','ev','volumeBounces','lights',
                        'neighbours','device','version','gate','indirectClamp'])
          assert.deepEqual(m[k],d[k]);
        if(label!=='open'){
          assert.equal(m.airObjects,11);
          const outer=frame.outer;
          assert.equal(outer.values.length,16);
          for(const row of outer.values)assert.equal(row.delta.length,18);
          const sum=k=>outer.values.reduce((s,v)=>s+v[k],0);
          close(outer.lower,sum('lower')/sum('positive'));
          close(outer.upper,sum('upper')/sum('positive'));
        }
        const image=folder+frame.file;
        assert.equal(digest(image),frame.hash);
        const info=await sharp(file(image)).metadata();
        assert.deepEqual([info.width,info.height],[252,198]);
        if(name===deck.variant){
          const tile=deck.index['shore-'+label+'-'+seed];
          assert.equal(tile.file,image);
          if(frame.outer)close(tile.lower,frame.outer.lower);
        }
      }
    }
  }
});
