'use strict';
// A single-file reading copy. The source edition keeps its normal folder links.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const root=path.resolve(__dirname,'..');
const licenceRoot=path.resolve(root,'../../../../..');
const hash=data=>createHash('sha256').update(data).digest('hex');
const escape=text=>text.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const base64=data=>data.toString('base64');

function bind({source,edition,pages,scripts,styles,remove,attribution,destination,header,lazy=[]}) {
  const local=(name,encoding)=>fs.readFileSync(path.resolve(source,name),encoding);
  const text=name=>local(name,'utf8');
  const families=['eb-garamond','ibm-plex-mono','ibm-plex-sans'];
  const fonts=path.join(licenceRoot,'assets/fonts');
  const faces=families.map(name=>text(path.join(fonts,name+'.css'))
    .replace(/url\("([^"]+\.woff2)"\)/g,(_,file)=>'url("data:font/woff2;base64,'+
      base64(local(path.resolve(fonts,file)))+'")')).join('\n');
  const notice=[text(path.join(licenceRoot,'LICENSE')),
    ...families.map(name=>text(path.join(fonts,name+'.LICENSE.txt')))].join('\n\n');
  const credits='<details class="credits"><summary>Credits and licences</summary><p>'+
    escape(attribution)+' Materials Explorer code is licensed under GNU GPL version 3 only. Typefaces include EB Garamond, IBM Plex Sans and IBM Plex Mono.</p>'+
    '<pre tabindex="0">'+escape(notice)+'</pre></details>';
  let html=require('../../../standalone.cjs')(text('index.html'),header||(()=>
    '<header><div class="page mast"><a class="brand" id="home" href="#view=table">Materials Explorer</a>'+
    '<nav><a id="all" href="#view=table">Study table</a></nav></div></header>'));
  function replace(pattern,content) {
    const old=html;
    html=html.replace(pattern,()=>content);
    assert(html!==old,'Source markup changed at '+pattern);
  }
  replace(/<link rel="stylesheet" href="[^"]+fonts\.css">/,'<style>'+faces+'</style>');
  for(const name of styles) replace('<link rel="stylesheet" href="'+name+'">','<style>'+text(name)+'</style>');
  for(const name of scripts) replace('<script defer src="'+name+'"></script>','');
  for(const rule of remove) replace(...rule);
  replace('</footer>',credits+'</footer>');
  assert(!/(?:href|src)="(?!#|data:|https:\/\/)/.test(html),'Non-portable link');
  const app=[...lazy,...scripts].map(name=>text(name)).join('\n');
  assert(!/<\/script/i.test(app));
  replace('</body>','<script>globalThis.'+edition+'='+JSON.stringify(pages)+';\n'+app+'</script>\n</body>');
  fs.mkdirSync(path.dirname(destination),{recursive:true});
  fs.writeFileSync(destination,html);
  console.log(path.basename(destination),Object.keys(pages).length,'plates,',fs.statSync(destination).size,'bytes, SHA-256',hash(html));
}

function pack(destination) {
  const records=require('../evidence.js');
  const pages={};
  for (const [id,rec] of Object.entries(records.outputs)) {
    assert(/^[a-z0-9-]+$/.test(id));
    const data=fs.readFileSync(path.join(root,'plates',id+'.webp'));
    assert.equal(hash(data),rec.sha256);
    pages[id]='data:image/webp;base64,'+base64(data);
  }
  bind({source:root,edition:'PortablePlates',pages,
    scripts:['../library.js','guide.js','evidence.js','meters.js','reader.js'],styles:['bench.css'],
    remove:[
      [/<a id="(?:notes|fieldcase|concept|harbour|methods)"[^>]*>.*?<\/a>/g,'']
    ],
    attribution:'Original optical studies and images by the Constellate project. Research links open externally.',
    destination});
}

if(require.main===module) {
  if (!process.argv[2]) throw Error('Supply the output directory');
  pack(path.resolve(process.argv[2],'Light in matter.html'));
}
module.exports={bind,pack};
