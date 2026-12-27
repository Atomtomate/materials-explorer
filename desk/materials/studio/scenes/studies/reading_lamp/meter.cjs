'use strict';
// A display-space cross-check, independent of the Blender geometry tests.
// From Studio run node scenes/studies/reading_lamp/meter.cjs
const assert = require('node:assert/strict');
const path = require('node:path');
const fs = require('node:fs');
const sharp = require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const {views} = require('./examples.js');
const form = require('./form-data.js');
const dir = path.join(__dirname,'evidence');
const file = (view,id) => path.join(dir,view+(id==='atlas' && view.startsWith('../review/')?'':'-'+id)+'.webp');
const size = {profile:[960,720],pivot:[1152,768],shade:[1152,768],socket:[864,576],
  foot:[960,640],beam:[960,640],dawn:[1248,702],night:[1248,702]};
const avg = rows => rows.reduce((a,b)=>a+b)/rows.length;
const round = value => Number(value.toFixed(2));
const probe = async (group,id,points,radius) => {
  const {data,info:{width,height,channels}} = await sharp(file(group,id)).removeAlpha().raw()
    .toBuffer({resolveWithObject:true});
  assert.equal(channels,3);
  return points.map(([u,v])=>{
    const x = Math.round(u*width-.5), y = Math.round(v*height-.5), values=[];
    for (let j=-radius;j<=radius;j++) for(let i=-radius;i<=radius;i++) {
      if(i*i+j*j>radius*radius) continue;
      const p=((y+j)*width+x+i)*channels;
      values.push(.2126*data[p]+.7152*data[p+1]+.0722*data[p+2]);
    }
    const result = avg(values);
    assert.ok(Number.isFinite(result));
    return result;
  });
};

// The authored curved page and 1672-pixel gate, sampled within the margins.
// Both frames use identical material, clock, camera and Cycles settings.
function page(side) {
  const points=[], a=Math.PI/18;
  for (let j=0;j<20;j++) for(let i=0;i<14;i++) {
    const u=side*(.11+.78*i/13), v=.11+.78*j/19;
    const x=174*u, z=(.5-v)*286, t=Math.abs(u);
    const y=23+20*Math.sin(Math.PI*t**.61)-3*t+3*Math.sin(Math.PI*v)+3.5*Math.sin(9*v+2*u)*t;
    const scale=1750/(1200-(14-x*Math.sin(a)+z*Math.cos(a)));
    points.push([.5+scale*(240+x*Math.cos(a)+z*Math.sin(a))/1672,(300+scale*(310-y))/940.5]);
  }
  return points;
}

async function room() {
  for(const light of ['dawn','night']) for(const side of [-1,1]) {
    const grid=page(side);
    const [before,after] = await Promise.all(['original','atlas'].map(id=>probe(light,id,grid,2)));
    const delta=avg(after)-avg(before);
    console.log(light,side<0?'left':'right', 'original', round(avg(before)), 'atlas', round(avg(after)),
                'mean change', round(delta));
    assert.ok(Math.abs(delta)<5, 'Check the room aim or exposure');
  }
}

async function methods(prefix='') {
  const norm = points => points.map(([x,y])=>[(x+.5)/1152,(y+.5)/768]);
  const pivot = norm([[477,396],[510,435],[494,416]]);
  for(const id of ['nostrip','clean','atlas']) {
    const [a,b] = await probe(prefix+'pivot',id,pivot.slice(0,2),8);
    const [slot] = await probe(prefix+'pivot',id,pivot.slice(-1),3);
    console.log('Pivot', id, 'cheeks', round(a), round(b), 'slot', round(slot),
                'mean cheek minus slot', round((a+b)/2-slot));
    if(!prefix) {
      // Lower arc in each brass lug. Probe just outside the captive heads,
      // holding both centres and radii fixed between the native plates.
      const shoulders=[];
      for (const [cx,cy] of [[428,218],[609,227]]) {
        const samples=[];
        for(let angle=45;angle<=135;angle+=5) {
          const t=angle*Math.PI/180;
          samples.push([cx+26*Math.cos(t),cy+26*Math.sin(t)]);
        }
        shoulders.push(round(avg(await probe('pivot',id,norm(samples),2))));
      }
      console.log('  lower edge of bolt seats',shoulders);
    }
  }
  for(const id of ['unbanded','atlas']) {
    const [body,band]=await probe(prefix+'shade',id,norm([[280,392],[280,437]]),5);
    console.log('Shade',id,'body',round(body),'waist',round(band),'difference',round(body-band));
  }
}

async function main() {
  if (process.argv.includes('--form')) return compareTrials();
  if (process.argv.includes('--archive')) return methods('../review/sparse-');
  if (process.argv.includes('--room')) return room();
  if (process.argv.includes('--methods')) return methods();
  const frames = views.flatMap(v=>v.frames);
  assert.deepEqual(frames.map(f=>f.file).sort(), fs.readdirSync(dir).filter(s=>s.endsWith('.webp')).sort());
  let bytes=0;
  for (const v of views) {
    const names=new Set();
    for(const frame of v.frames) {
      const current=file(v.id,frame.id);
      const data=fs.readFileSync(current);
      assert.equal(path.basename(current),frame.file);
      const meta=await sharp(data).metadata();
      assert.equal(meta.format,'webp');
      assert.deepEqual([meta.width,meta.height],size[v.id]);
      assert.ok(!names.has(frame.id));
      names.add(frame.id);
      bytes+=data.length;
    }
  }
  console.log(frames.length,'local WebPs,',bytes,'bytes. Measurements are luma codes out of 255 after AgX and WebP.');
  await room();
  await methods();
  const beam = views.find(v=>v.id==='beam');
  const stops=['raised','atlas','lowered'];
  const points=stops.map(id=>beam.frames.find(f=>f.id===id).ray[1]);
  const rows=[];
  for(const id of stops) {
    const row=await probe('beam',id,points,14);
    console.log(id,'left, centre, outer right',row.map(round),'left minus outer right',round(row[0]-row[2]));
    rows.push(row);
  }
  assert.ok(rows[0][0]-rows[0][2] > rows[2][0]-rows[2][2],'Check the beam direction');
  await compareTrials();
  await reviewLinks();
}

async function reviewLinks() {
  const targets = new Set();
  for (const name of ['AGENT-GUIDE.md','INVESTIGATION.md','README.md']) {
    const source = fs.readFileSync(path.join(__dirname,name),'utf8');
    assert.doesNotMatch(source, /[A-Za-z]:[\\/](?![\\/])/);
    if (name==='INVESTIGATION.md') assert.ok(source.match(/^## .+/gm).length>=10);
    for (const match of source.matchAll(/\[[^\]]+\]\(([^)#]+)(?:#[^)]*)?\)/g)) {
      if (/^https?:/.test(match[1])) continue;
      const location=path.resolve(__dirname,match[1]);
      assert.ok(fs.existsSync(location),name+' missing '+match[1]);
      targets.add(location);
    }
  }
  let total=0;
  for (const name of fs.readdirSync(path.join(__dirname,'review'))) {
    if (!name.endsWith('.webp')) continue;
    const src=path.join(__dirname,'review',name);
    assert.ok(targets.has(src),'Archive without explanation '+name);
    const data=fs.readFileSync(src);
    total+=data.length;
    assert.equal((await sharp(data).metadata()).format,'webp');
  }
  console.log(targets.size,'distinct local guide links checked,',total,'archive bytes.');
}

async function compareTrials() {
  const records = [...form.views.flatMap(v=>v.frames), ...form.macros];
  assert.equal(new Set(records.map(r=>r.file)).size,12);
  const files = fs.readdirSync(path.join(dir,'form')).filter(f=>f.endsWith('.webp'));
  assert.deepEqual(files.map(f=>'form/'+f).sort(),records.map(r=>r.file).sort());
  const data = {};
  let bytes = 0;
  for (const f of records) {
    const src = fs.readFileSync(path.join(dir,f.file));
    const meta = await sharp(src).metadata();
    assert.equal(meta.format,'webp');
    const width = f.span ? 1320 : f.file.startsWith('form/desk') ? 1296 : 1440;
    assert.deepEqual([meta.width,meta.height],[width,width*2/3]);
    bytes += src.length;
    data[f.file] = await sharp(src).removeAlpha().raw().toBuffer();
  }
  console.log('12 form and finish WebPs,',bytes,'bytes. Mean absolute RGB differences after encoding, out of 255.');
  for(const view of form.views) {
    const [a,b,c] = view.frames;
    assert.equal(a.triangles,283236);
    assert.equal(b.triangles,1009236);
    assert.equal(b.triangles,c.triangles);
    for (const [x,y] of [[a,b],[b,c]]) {
      const u = data[x.file], v = data[y.file];
      let total = 0, changed = 0;
      for (let i=0;i<u.length;i+=3) {
        const sum = Math.abs(u[i]-v[i])+Math.abs(u[i+1]-v[i+1])+Math.abs(u[i+2]-v[i+2]);
        total+=sum;
        if (sum>=30) changed++;
      }
      assert.ok(changed>0,'Expected distinct native frames');
      console.log(view.id,x.id+'→'+y.id,round(total/u.length),'mean,',round(300*changed/u.length),'% of pixels differ by 10+ codes');
    }
  }
}
main().catch(e=>{console.error(e);process.exitCode=1;});
