// Build offline browser and CLI assets from the Blender plates. The public CLI has no dependencies.
'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const api=require('../engine.js');
const root=path.dirname(__dirname);
const save=(name,data)=>fs.writeFileSync(path.join(root,name),JSON.stringify(data,null,2)+'\n');
save('catalog.json',api.catalog);
save('schema.json',api.schema);
save('references.json',require('../references.js'));
save('examples/dial.json',api.create());
save('examples/locked.json',api.create({'trim.alloy':'copper','dial.detail':3},['view.style','trim.alloy']));
save('examples/vary.json',['scene.light','dial.detail']);
save('examples/window.json',{'scene.light':'window'});
if (process.argv[2]==='--contract') process.exit(0);
if(!process.argv[2])throw Error('Provide the directory of lossless render frames.');
const sharp=require('../../../../../tools/browser.cjs').dependency('sharp');
(async()=>{
  const manifest={model:api.catalog.model,plates:{}};
  const missing=[];
  for(const spec of api.sweep(api.create(),api.keys)){
    const {id,plate}=api.resolve(spec);
    const png=path.resolve(process.argv[2],id+'.png'),out=path.join(root,plate);
    if(!fs.existsSync(png)){missing.push(id);continue}
    if(!fs.existsSync(out)||fs.statSync(out).mtimeMs<fs.statSync(png).mtimeMs){
      const image=sharp(png);
      const {width,height}=await image.metadata();
      if(width!==api.catalog.plate.width||height!==api.catalog.plate.height)throw Error('Plate size mismatch for '+id);
      await image.webp({quality:91,smartSubsample:true,effort:5}).toFile(out);
    }
    const data=fs.readFileSync(out);
    manifest.plates[id]={file:plate,bytes:data.length,sha256:crypto.createHash('sha256').update(data).digest('hex')};
  }
  console.log(Object.keys(manifest.plates).length+' packed, '+missing.length+' outstanding');
  if(!missing.length)save('manifest.json',manifest);
  else if (!process.argv.includes('--partial'))process.exitCode=1;
})().catch(err=>{console.error(err);process.exitCode=1});
