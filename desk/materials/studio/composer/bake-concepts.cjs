'use strict';
// Rebuild small, labelled comparison sheets for MCP. Only this build step uses
// the offline browser. The server serves fixed image files, never a browser.
const path = require('node:path');
const fs = require('node:fs');
const {createHash} = require('node:crypto');
const {launch} = require('../../../../tools/browser.cjs');
const {concepts} = require('../concepts/library.js');
const comparisons = require('../concepts/comparisons.js');
const root = path.resolve(__dirname, '../concepts');
const output = path.join(root, 'previews');
const illustration = path.join(root,'illustrations.js');
const digest = data => createHash('sha256').update(data).digest('hex');
const source = name => fs.readFileSync(path.resolve(root,name));

function inputs({id,title}) {
  const {subject,labels,images} = comparisons[id];
  const art = images ? images.map(name => digest(source(name))) : [digest(source('illustrations.js'))];
  return digest(JSON.stringify({id,title,subject,labels,art}));
}

// Run the very same illustration code as the viewer. Load asset bytes directly
// to keep the canvas local and independent of file URL policies.
async function draw({id,title,labels,subject,images}) {
  async function decode(src) {
    const pic = new Image();
    pic.src = src;
    await pic.decode();
    return pic;
  }
  const pair = images ? await Promise.all(images.map(decode))
    : [conceptIllustration(id,false),conceptIllustration(id,true)];
  const ratio = pair[0].width / pair[0].height;
  const w = Math.min(900, ...pair.map(pic => pic.width), Math.round(512*ratio));
  const h = Math.min(512, Math.round(w/ratio)); // rounding w up can add a pixel
  const bar = 48;
  const sheet = document.createElement('canvas');
  sheet.width = w;
  sheet.height = 2*(bar+h);
  const ctx = sheet.getContext('2d');
  ctx.fillStyle = '#10191a';
  ctx.fillRect(0,0,w,sheet.height);
  ctx.imageSmoothingQuality = 'high';
  for (const [i,pic] of pair.entries()) {
    if (Math.abs(pic.width / pic.height - ratio) > 0.001) throw Error('Different aspect ratios for ' + id);
    const y = i*(h+bar);
    ctx.drawImage(pic,0,y+bar,w,h);
    ctx.textAlign = 'left';
    ctx.fillStyle = '#efca8a';
    ctx.font = 'bold 17px monospace';
    ctx.fillText(i ? 'B' : 'A',18,y+30);
    ctx.fillStyle = '#f5ecda';
    ctx.font = '18px Arial, sans-serif';
    ctx.fillText(labels[i],49,y+30);
    const gap = 49 + ctx.measureText(labels[i]).width + 25;
    ctx.fillStyle = '#c3ccc4';
    ctx.font = '16px Arial, sans-serif';
    ctx.textAlign = 'right';
    ctx.fillText(i ? subject || 'Illustration' : title,w-18,y+30,w-18-gap);
  }
  return sheet.toDataURL('image/webp',0.9).split(',')[1];
}

async function bake() {
  const browser = await launch();
  try {
    const page = await browser.newPage({offline:true});
    await page.addScriptTag({path:illustration});
    fs.mkdirSync(output,{recursive:true});
    const manifest = {};
    let bytes = 0;
    for (const c of concepts) {
      const {id,title} = c;
      const {subject,labels,images} = comparisons[id];
      const data = await page.evaluate(draw,{id,title,labels,subject,images:images?.map(name=>
        'data:image/' + path.extname(name).slice(1).replace(/^jpg$/,'jpeg') + ';base64,' + source(name).toString('base64'))});
      const image = Buffer.from(data,'base64');
      if (image.toString('ascii',8,12) !== 'WEBP') throw Error('Expected WebP for ' + id);
      fs.writeFileSync(path.join(output,id + '.webp'),image);
      bytes += image.length;
      manifest[id] = {input:inputs(c),sha256:digest(image)};
    }
    fs.writeFileSync(path.join(output,'manifest.json'),JSON.stringify(manifest,null,2)+'\n');
    console.log('Prepared ' + concepts.length + ' offline comparison sheets (' + bytes + ' bytes).');
  } finally { await browser.close(); }
}

if (require.main === module) bake().catch(error=>{console.error(error);process.exitCode=1;});
module.exports = {inputs,digest};
