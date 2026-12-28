'use strict';
// A separate reading copy of the experiment notebook. It travels by
// itself. The full room viewer and the underlying .blend remain separate.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const S=require('./stage.cjs');
const source=path.resolve(__dirname,'../lighting');
const output=path.resolve(S.base,'../portable');
const read=f=>fs.readFileSync(path.resolve(source,f));
const text=f=>read(f).toString('utf8');
const families=['eb-garamond','ibm-plex-mono','ibm-plex-sans'];
const fonts='../../../../../assets/fonts/';
const encode=bytes=>bytes.toString('base64');
const escape=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const records=JSON.parse(text('evidence/index.json')).pictures;
const data={};
for(const [id,rec] of Object.entries(records)){
  assert(/^[a-z0-9-]+$/.test(id));
  const webp=read('evidence/'+id+'.webp');
  assert.equal(S.hash(webp),rec.webpSHA256);
  data[id]='data:image/webp;base64,'+encode(webp);
}
const faces=families.map(name=>text(fonts+name+'.css')
  .replace(/url\("([^"]+\.woff2)"\)/g,(_,file)=>'url("data:font/woff2;base64,'+encode(read(fonts+file))+'")')).join('\n');
const notices=families.map(name=>text(fonts+name+'.LICENSE.txt')).join('\n\n')+
  '\n\n'+text('../../../../../assets/games/wow/fonts/OFL-Cinzel.txt');
const app=text('plates.js')+'\n'+text('read.js');
assert(!/<\/script/i.test(app));
let html=require('../../standalone.cjs')(text('index.html'),()=>
  '<header><div class="page mast"><a class="brand" href="#page=sun">Materials Explorer</a>'+
  '<span>Offline edition</span></div></header>');
function replace(pattern,content){
  const old=html;
  html=html.replace(pattern,()=>content);
  assert.notEqual(html,old,'Source markup changed at '+pattern);
}
replace(/<link rel="stylesheet" href="[^"]+fonts\.css">/,'<style>'+faces+'</style>');
replace('<link rel="stylesheet" href="paper.css">','<style>'+text('paper.css')+
  '\n.credits summary{cursor:pointer}.credits pre{font-size:12px;line-height:1.55;white-space:pre-wrap;overflow-wrap:anywhere;max-height:34vh;overflow:auto}</style>');
replace(/<script defer src="plates.js"><\/script>[\s\S]*?<script defer src="read.js"><\/script>/,'');
replace('</body>','<script>window.StarGlassEvidence='+JSON.stringify(data)+';\n'+app+'</script>\n</body>');
replace(/<a id="visit".*?<\/a>/,'');
replace(/<a id="topic".*?<\/a>/,'');
replace(/<a href="\.\.\/index\.html#.*?<\/a>/g,'');
replace(/<footer[\s\S]*?<\/footer>/,
  '<footer class="page"><details class="credits"><summary>Materials Explorer · Credits and licences</summary>'+
  '<p>Scene and study by the Constellate project. Materials Explorer code is licensed under GNU GPL version 3 only. Typefaces include EB Garamond, IBM Plex Sans and IBM Plex Mono. The engravings use Cinzel. The room uses the project’s prepared timber, leather and metal maps.</p>'+
  '<pre tabindex="0">'+escape(text('../../../../../LICENSE')+'\n\n'+notices)+'</pre></details></footer>');
assert(!/(?:href|src)="(?!#|data:)/.test(html),'Non-portable link');
fs.mkdirSync(output,{recursive:true});
const file=path.join(output,'Lighting notebook.html');
fs.writeFileSync(file,html);
console.log('Portable notebook',Object.keys(data).length,'images,',fs.statSync(file).size,'bytes, SHA-256',S.hash(html));
