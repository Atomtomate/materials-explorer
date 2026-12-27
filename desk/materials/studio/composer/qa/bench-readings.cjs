'use strict';
// From Studio: node composer/qa/bench-readings.cjs [--draft]
// Six native renders in .work/bench[/draft] -> readings.json + 12 lossless
// crops. Coordinates are image edges from top left, pixel centres at i+.5.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {createHash} = require('node:crypto');
const sharp = require('sharp');
const cuff = require('../../library/scenes/examples/cuff.json');
const fixture = require('../../library/trial/bench.json');
const mesh = require('../../library/mechanism/mesh.js');
const parts = mesh.getParts(...['construction','ornament','label'].map(key=>cuff.values['gauge.'+key]));
const lettering = parts.find(p=>p.id==='scale.label').boundsMm;
const views = ['high', 'low'], lights = ['left', 'right'], widths = [560, 360, 240];
const reading = cuff.values['gauge.reading'], expected = reading * 2.7 - 135;
const hash = data => createHash('sha256').update(data).digest('hex');
const mean = a => a.reduce((s,n) => s+n,0) / a.length;
const round = (n, digits=2) => +n.toFixed(digits);
const rad = Math.PI / 180;
const Y = (r,g,b) => .2126*r + .7152*g + .0722*b;
const linear = Array.from({length:256},(_,i) => i <= 10 ? i/3294.6 : ((i/255+.055)/1.055)**2.4);
const luma = (image,i) => Y(image.data[3*i], image.data[3*i+1], image.data[3*i+2]);

async function decode(file) {
  const {data,info} = await sharp(file).removeAlpha().raw().toBuffer({resolveWithObject:true});
  assert.equal(info.channels,3);
  return {data,width:info.width,height:info.height,rgbSHA256:hash(data)};
}

function project(matrix, x,y,z) {
  const [u,v,w] = matrix.map(([a,b,c,d]) => a*x + b*y + c*z + d);
  assert(w>0);
  return [u/w,v/w];
}

// Each camera sees the local gauge at world (X, Z-6, -Y) in millimetres.
function point(matrix, angle, radius, depth) {
  return project(matrix, radius*Math.sin(angle*rad), depth-6, -radius*Math.cos(angle*rad));
}
function box(points) {
  const xs = points.map(p=>p[0]), ys = points.map(p=>p[1]);
  const left = Math.floor(Math.min(...xs)), top = Math.floor(Math.min(...ys));
  return [left,top,Math.ceil(Math.max(...xs))-left,Math.ceil(Math.max(...ys))-top];
}
function visit(image, [x,y,w,h], fn) {
  assert(x>=0 && y>=0 && w>0 && h>0 && x+w<=image.width && y+h<=image.height, 'Region outside frame');
  for(let j=y;j<y+h;j++) for(let i=x;i<x+w;i++) fn(i+j*image.width, i+.5, j+.5);
}

// Use the very same exposed wood for both lights and their bare controls.
// The first draft showed overlapping shadows at X = ±35. Keep those
// controls and measure the two flanks 20 mm farther out along the same grain.
// Each box encloses a projected 8 × 7 mm rectangle, fixed before the final.
function shadows(images, matrix) {
  function patchAt(x,z) {
    const corners = [-4,4].flatMap(dx=>[-3.5,3.5].map(dz=>project(matrix,x+dx,-35,z+dz)));
    const rect = box(corners);
    function average(image) {
      let sum = 0;
      const {data} = image;
      visit(image,rect,i => {
        sum += Y(linear[data[3*i]],linear[data[3*i+1]],linear[data[3*i+2]]);
      });
      return sum/(rect[2]*rect[3]);
    }
    const patch = {pointMm:[x,-35,z],rect};
    for(const light of lights) {
      const id = 'high-'+light;
      const bare = average(images[id+'-bare']), withCuff = average(images[id]);
      assert(bare>0);
      patch[light] = {bare:round(bare,6),withCuff:round(withCuff,6),dropPct:round(100*(1-withCuff/bare))};
    }
    return patch;
  }
  return {patches:{left:patchAt(-55,48),right:patchAt(55,48),control:patchAt(83,-48)},
    inner:{left:patchAt(-35,48),right:patchAt(35,48)}};
}

// Disks projected at their actual depths. Invert the two perspective
// equations on the known plane Y=depth-6 for each native pixel centre.
function disk([a,b,c], radius, depth) {
  const at = row => row[1]*(depth-6)+row[3];
  const [A,B,C] = [a,b,c].map(at);
  return (u,v) => {
    const ax=a[0]-u*c[0], az=a[2]-u*c[2], bx=b[0]-v*c[0], bz=b[2]-v*c[2];
    const p=u*C-A, q=v*C-B;
    return (p*bz-q*az)**2+(q*ax-p*bx)**2 <= (radius*(ax*bz-bx*az))**2;
  };
}
function reflections(left,right,matrix,dial) {
  // The glass is a spherical cap. This records the appearance of the whole
  // optical path, including the scale beneath it. No specular pass is assumed.
  const glass = r => 11.8+.85 + Math.sqrt(96**2-r**2)-Math.sqrt(96**2-16.4**2);
  const [middle] = project(matrix,0,6,0);
  function ring(inner,outer) {
    const a=[], b=[], changes=[], halves=[[],[]];
    visit(left,dial,(i,u,v)=>{
      if(!outer(u,v) || inner(u,v))return;
      const l=luma(left,i), r=luma(right,i);
      a.push(l); b.push(r); changes.push(Math.abs(l-r));
      halves[+(u>=middle)].push(l-r);
    });
    const count = changes.length;
    assert(count>30,'Too few pixels in the projected rim');
    function stats(values) {
      values.sort((a,b)=>a-b);
      return {mean:round(mean(values)),p95:round(values[Math.ceil(.95*count)-1])};
    }
    return {count,left:stats(a),right:stats(b),halfDeltas:halves.map(h=>round(mean(h))),mae:round(mean(changes)),
      changedPct:round(100*changes.filter(d=>d>8).length/count)};
  }
  return {
    glass:ring(disk(matrix,3,glass(3)),disk(matrix,15.4,glass(15.4))),
    bezel:ring(disk(matrix,17.35,11.4),disk(matrix,19.1,11.2))
  };
}

// Read each actual-size raster. The brightest ray search sees all 360°
// without using the answer. Measure the authored ray separately for contrast.
// The finite pixel size and refraction limit precision, especially at 240 px.
function pointer(image, matrix, {crop:[x,y,w,h],pivot,tip,dial}) {
  const {width,height} = image;
  const sx=width/w, sy=height/h;
  const length = ([a,b],[c,d]) => round(Math.hypot((a-c)*sx,(b-d)*sy));
  // Measure along the label's own upright, even when the camera rolls it.
  // Use exported VOLUME vertex bounds, which are smaller than the font size.
  const labelPoint = y => project(matrix,0,lettering.max[2]-6,-y);
  function beam(angle) {
    let total=0;
    for(let n=0;n<24;n++) {
      // Exclude the hub, counterweight and numeral track. Ivory hand at Z=9.775.
      const [u,v]=point(matrix,angle,4.5+.23*n,9.775);
      const a=(u-x)*sx-.5, b=(v-y)*sy-.5;
      const l=Math.floor(a), t=Math.floor(b), i=l+t*width, f=a-l, g=b-t;
      total += (1-g)*((1-f)*luma(image,i)+f*luma(image,i+1)) +
               g*((1-f)*luma(image,i+width)+f*luma(image,i+width+1));
    }
    return total/24;
  }
  const scores = Array.from({length:360},(_,i)=>beam(i-180));
  const angleDeg = scores.indexOf(Math.max(...scores))-180;
  const others = scores.map((score,i)=>Math.abs(i-180-expected)>25 ? score : -1);
  const rival = Math.max(...others), rivalAngleDeg = others.indexOf(rival)-180;
  const field = scores.sort((a,b)=>a-b)[180], hand = beam(expected);
  return {width,height,dialWidth:round(dial[2]*sx),dialHeight:round(dial[3]*sy),
    handLength:length(tip,pivot),labelHeight:length(labelPoint(lettering.min[1]),labelPoint(lettering.max[1])),
    angleDeg,rivalAngleDeg,hand:round(hand),field:round(field),contrast:round(hand-field),margin:round(hand-rival)};
}

async function sample(image, crop, width) {
  const [left,top,w,h] = crop;
  return sharp(image.data,{raw:{width:image.width,height:image.height,channels:3}})
    .extract({left,top,width:w,height:h}).resize({width,kernel:'lanczos3'})
    .png({compressionLevel:9}).toBuffer();
}

// Keep the physical width fixed and move only one edge of the source crop.
// Near a tie, changing the sampling grid can swap a highlight and the hand.
async function sensitivity(image,matrix,shot,save) {
  const [x,y,w,h]=shot.crop;
  const result={width:240};
  for(const edge of ['top','bottom']) {
    const crop=[x,y-(edge==='top'?1:0),w,h+1];
    const bytes=await sample(image,crop,result.width);
    const raster=await decode(bytes);
    const {height,angleDeg,margin}=pointer(raster,matrix,{...shot,crop});
    result[edge]={height,angleDeg,margin};
    if(save) {
      const file='samples/low-left-240-'+edge+'.png';
      Object.assign(result[edge],{file,rgbSHA256:raster.rgbSHA256,fileSHA256:hash(bytes)});
      save.push([file,bytes]);
    }
  }
  return result;
}

// Camera matrices and short numeric landmarks suffice for a replay of every
// pixel measurement without Blender or a local copy of any working maps.
function geometry(projection) {
  const {worldToPixel:matrix,boundsPx:[x,y,w,h],pivotPx:pivot,tipPx:tip,marksPx:marks} = projection;
  assert(matrix.length===3 && matrix.every(row=>row.length===4 && row.every(Number.isFinite)));
  const crop = box([[x,y],[x+w,y+h]]);
  const dial = box([...projection.bezelPx,...projection.glassPx,...projection.facePx]);
  return {matrix,crop,dial,pivot,tip,marks};
}

async function build(dir,draft) {
  const data = {version:1,draft,widths,reading,expectedAngleDeg:round(expected),
    method:{
      coordinates:'Native PNG pixels from top left. Rectangles are x, y, width, height. Samples use the assembly crop and Lanczos3.',
      size:'Projected lengths in sample pixels. The dial includes its outer bezel. Letter height uses the centre of the VOLUME mesh, before glass refraction or occlusion.',
      shadow:'Mean relative luminance after decoding sRGB. dropPct = 100 × (1 − withCuff / bare) under the same light.',
      reflection:'Display luma 0–255. The glass at radii 3–15.4 mm includes the underlying scale. Bezel radii span 17.35–19.1 mm. changedPct counts changes above 8 levels. halfDeltas give left key minus right key in the left and right halves of the gauge.',
      pointer:'Brightest ray clockwise from twelve in the dial plane. contrast compares the authored ray with the median ray, margin with the brightest ray over 25° away. Both in display luma 0–255.',
      sensitivity:'Top and bottom each extend the crop by one source pixel at that edge before resizing to 240 px wide.'
    },shots:{},bare:{},matrices:{},reflection:{}};
  const images = {}, lighting = {}, samples = [];
  let baseline;
  for(const view of views) {
    let geometryAtView;
    for(const light of lights) {
      const key = view+'-'+light;
      for(const bare of view==='high' ? [false,true] : [false]) {
        const id = key+(bare?'-bare':'');
        const source = JSON.parse(fs.readFileSync(path.join(dir,id+'.json')));
        const bytes = fs.readFileSync(path.join(dir,id+'.png'));
        assert.equal(hash(bytes),source.imageSHA256,id+' differs from its render report');
        const image = images[id] = await decode(bytes);
        const size = [image.width,image.height];
        assert.deepEqual(size,[source.width,source.height]);
        assert.deepEqual([source.id,source.bare,source.reading,source.lighting.id],[id,bare,reading,light]);
        assert.equal(source.quality,draft?'draft':'final');
        assert.deepEqual(source.document,cuff);
        assert.deepEqual(source.placement,fixture.placement);
        assert.deepEqual([image.width,source.samples],[fixture[source.quality].width,fixture[source.quality].samples]);
        assert.equal(Math.sign(source.lighting.positionMm[0]),light==='left'?-1:1);
        assert(Math.abs(source.support.topMm+35)<.005);
        assert.deepEqual(source.assemblyCamera,cuff.camera);
        const fixed = [source.assembly.meshDigest,source.contacts,source.seed,source.samples,source.renderer];
        baseline ??= fixed;
        assert.deepEqual(fixed,baseline,'Assembly or renderer changed in '+id);
        lighting[light] ??= source.lighting;
        assert.deepEqual(source.lighting,lighting[light],'Light changed in '+id);
        const viewData = geometry(source.projection);
        geometryAtView ??= viewData;
        assert.deepEqual(viewData,geometryAtView,'Camera or cuff moved in '+id);
        const item = {size,rgbSHA256:image.rgbSHA256};
        if(bare) { data.bare[id]=item; continue; }
        const {matrix,...layout} = viewData;
        data.matrices[view] = matrix;
        const shot = data.shots[id] = {...item,...layout,samples:[]};
        assert(draft || shot.crop[2]>=widths[0],id+' would require enlargement');
        for(const width of widths) {
          const file='samples/'+id+'-'+width+'.png';
          const sampleBytes = await sample(image,shot.crop,width);
          const raster = await decode(sampleBytes);
          const metrics = pointer(raster,matrix,shot);
          shot.samples.push({...metrics,file,rgbSHA256:raster.rgbSHA256,fileSHA256:hash(sampleBytes)});
          samples.push([file,sampleBytes]);
        }
        shot.sensitivity=await sensitivity(image,matrix,shot,id==='low-left'?samples:null);
      }
    }
    data.reflection[view]=reflections(images[view+'-left'],images[view+'-right'],
      geometryAtView.matrix,geometryAtView.dial);
  }
  data.shadow=shadows(images,data.matrices.high);
  // An incomplete bake must leave the preceding comparison intact.
  fs.mkdirSync(path.join(dir,'samples'),{recursive:true});
  for(const [file,bytes] of samples) fs.writeFileSync(path.join(dir,file),bytes);
  fs.writeFileSync(path.join(dir,'readings.json'),JSON.stringify(data,null,2)+'\n');
  return data;
}

if(require.main===module) {
  const args=process.argv.slice(2), draft=args.includes('--draft');
  assert(args.length===Number(draft),'Use node composer/qa/bench-readings.cjs [--draft]');
  const dir=path.resolve(__dirname,'../../.work/bench',draft?'draft':'');
  build(dir,draft).then(({shots,shadow,reflection})=>{
    console.table(Object.entries(shots).flatMap(([id,shot])=>shot.samples.map(
      ({width,dialWidth,dialHeight,handLength,labelHeight,angleDeg,contrast,margin})=>
        ({id,width,dialWidth,dialHeight,handLength,labelHeight,angleDeg,contrast,margin}))));
    console.log(JSON.stringify({shadow,reflection},null,2));
  }).catch(e=>{console.error(e);process.exitCode=1;});
}
module.exports = {hash,decode,project,shadows,reflections,pointer,sample,sensitivity};
