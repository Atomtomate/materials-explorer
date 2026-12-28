'use strict';
// A single local review file, independent of the checkout and the renderer.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const root=path.resolve(__dirname,'..');
const output=path.resolve(process.env.STAR_GLASS_CACHE||path.join(root,'../.work/star-glass'),'portable');
const asset=name=>fs.readFileSync(path.resolve(root,name));
const text=name=>asset(name).toString('utf8');
const sha=bytes=>createHash('sha256').update(bytes).digest('hex');
const escape=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const fonts='../../../../assets/fonts/';
const families=['eb-garamond','ibm-plex-mono','ibm-plex-sans'];
let html=require('../../standalone.cjs')(text('index.html'),controls=>
  '<header class="mast"><div class="page row"><div class="row brand">'+
  '<a href="#time=06:15" title="Return to first light">Materials Explorer</a></div>'+
  controls+'</div></header>');
const rooms=['frames','atelier','observatory','no-occlusion','unpainted'];
const sets=[...rooms,'paintings'];
const frames={};
for(const set of sets){
  const index=JSON.parse(text(set+'/index.json'));
  frames[set]={};
  for(const [id,item] of Object.entries(index.frames||index.pictures)){
    assert(/^\d{4}-(on|off)$/.test(id));
    const bytes=asset(set+'/'+id+'.webp');
    assert.equal(sha(bytes),item.webpSHA256);
    frames[set][id]='data:image/webp;base64,'+bytes.toString('base64');
  }
  assert.equal(Object.keys(frames[set]).length,set==='paintings'?3:36);
  if(set==='no-occlusion'){
    const bytes=asset(set+'/shelter.webp');
    assert.equal(sha(bytes),index.mask.webpSHA256);
    frames[set].shelter='data:image/webp;base64,'+bytes.toString('base64');
  }
}
const replace=(pattern,content)=>{
  const old=html;
  html=html.replace(pattern,()=>content);
  assert.notEqual(html,old,'Source markup changed at '+pattern);
};
const faces=families.map(name=>text(fonts+name+'.css')
  .replace(/url\("([^"]+\.woff2)"\)/g,(_,file)=>'url("data:font/woff2;base64,'+asset(fonts+file).toString('base64')+'")')).join('\n');
const notices=families.map(name=>'\n\n'+text(fonts+name+'.LICENSE.txt')).join('')+
  '\n\n'+text('../../../../assets/games/wow/fonts/OFL-Cinzel.txt');
replace(/<link rel="stylesheet" href="\.\.\/\.\.\/\.\.\/fonts.css">/, '<style>'+faces+'</style>');
replace('<link rel="stylesheet" href="scenes.css">','<style>'+text('scenes.css')+
  '\n.credits{width:100%}.credits summary{cursor:pointer}.credits pre{font-size:12px;line-height:1.55;white-space:pre-wrap;overflow-wrap:anywhere;max-height:34vh;overflow:auto}</style>');
replace(/<script defer src="model.js"><\/script>[\s\S]*?<script defer src="viewer.js"><\/script>/,'');
const app=['model.js',...rooms.map(k=>k+'/samples.js'),'viewer.js'].map(text).join('\n');
assert(app.includes('window.StarGlassFrames')&&!/<\/script/i.test(app));
replace('</body>','<script>window.StarGlassFrames='+JSON.stringify(frames)+';\n'+app+'</script>\n</body>');
html=html.replace(/src="(frames|atelier|paintings|observatory|no-occlusion|unpainted)\/(\d{4}-(?:off|on)|shelter)\.webp"/g,(_,set,id)=>{
  assert(frames[set][id]);
  return 'src="'+frames[set][id]+'"';
});
replace(/<a data-notebook [\s\S]*?<\/a>/,'');
replace(/<footer[\s\S]*?<\/footer>/,
  '<footer class="page row"><details class="credits"><summary>Materials Explorer · Offline edition · Credits and licences</summary>'+
  '<p>Scene and visual study by the Constellate project. Materials Explorer code is licensed under GNU GPL version 3 only. Typefaces include EB Garamond, IBM Plex Sans and IBM Plex Mono. The atlas and instrument engravings use Cinzel. The room uses the project’s prepared timber, leather and metal maps. The three illustrations are Constellate concept art generated with ImageGen. Their terms are separate from the code.</p>'+
  '<pre tabindex="0">'+escape(text('../../../../LICENSE')+notices)+'</pre></details></footer>');
assert(!/(?:href|src)="(?!#|data:)/.test(html),'Non-portable link');
assert(!/(?:src|href)="file:/i.test(html));
fs.mkdirSync(output,{recursive:true});
const file=path.join(output,'The Star Glass.html');
fs.writeFileSync(file,html);
console.log('Portable study',Object.values(frames).reduce((sum,set)=>sum+Object.keys(set).length,0),'images,',fs.statSync(file).size,'bytes, SHA-256',sha(html));
