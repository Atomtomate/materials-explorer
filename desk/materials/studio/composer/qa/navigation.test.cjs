'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {sections,objects,scenes,sceneTools,sceneReferences,previews}=require('../../../../navigation.js');
const standalone=require('../../standalone.cjs');
const root=path.resolve(__dirname,'../../../../..');
const entries=Object.values(sections).flatMap(([,items])=>items);
const paths=new Map(entries.map(([id,,file])=>[id,file]));
const html=file=>fs.readFileSync(path.join(root,file),'utf8');

function* screens(folder){
  for(const entry of fs.readdirSync(path.join(root,folder),{withFileTypes:true})){
    if(entry.name.startsWith('.')||['node_modules','__pycache__'].includes(entry.name))continue;
    const file=path.posix.join(folder,entry.name);
    if(entry.isDirectory())yield* screens(file);
    else if(entry.name.endsWith('.html'))yield file;
  }
}

test('every public screen has one route, one global bar and the same workspace',()=>{
  assert.equal(paths.size,entries.length,'Duplicate destination ID');
  assert.equal(new Set(paths.values()).size,paths.size,'Duplicate destination URL');
  for(const [section,[,items]] of Object.entries(sections))assert.equal(items[0][0],section);
  const expected=new Set([...paths.values()].map(route=>route.split(/[?#]/)[0]));
  const actual=new Set(['index.html',...['desk','docs','examples','output/nocturne/bench-study','output/nocturne/scene-trial'].flatMap(folder=>[...screens(folder)])]);
  assert.deepEqual(actual,expected);
  for(const file of actual){
    const source=html(file);
    const scripts=[...source.matchAll(/<(?:script|link)\b[^>]*\b(?:href|src)="([^"]*(?:navigation\.(?:css|js)|workspace\.js))"/g)]
      .map(m=>path.posix.join(path.posix.dirname(file),m[1]));
    assert.deepEqual(scripts,['desk/navigation.css','desk/navigation.js','desk/materials/studio/workspace.js'],file);
    const topOnly=previews.includes(file)||[paths.get('home'),paths.get('objects')].includes(file);
    assert.equal((source.match(/id="mx-context"/g)||[]).length,topOnly?0:1,file);
    assert(!source.includes('id="mx-header"'),file+' must use the shared header');
    for(const [,id] of source.matchAll(/data-mx-link="([^"]+)"/g))assert(paths.has(id),file+' → '+id);
  }
});

test('every object study belongs to one object and each scene has every tool',()=>{
  const objectIDs=new Set();
  for(const object of objects){
    assert(fs.statSync(path.join(root,object.image)).isFile(),object.image);
    assert(object.pages.length>0,object.name);
    for(const id of [...object.pages,...(object.more||[])]){
      assert(!objectIDs.has(id),id+' belongs to more than one object');
      objectIDs.add(id);
      assert(sections.objects[1].some(([key])=>key===id),id);
    }
    if(object.room)assert(scenes.some(group=>group[1]===object.room),object.name);
  }
  for(const [id] of sections.objects[1]){
    if(id!=='objects')assert(objectIDs.has(id),id);
  }
  assert.deepEqual(sceneTools,['Lightroom','Scene objects','Notebook']);
  assert.equal(new Set(scenes.flat()).size,scenes.length*sceneTools.length);
  assert.deepEqual(new Set([...scenes.flat(),...Object.values(sceneReferences).flat()]),new Set(sections.scenes[1].map(([id])=>id)));
  for(const ids of scenes){
    assert.equal(ids.length,sceneTools.length);
    for(const id of ids)assert(sections.scenes[1].some(([key])=>key===id),id);
  }
});

test('standalone studies detach navigation while keeping their own controls',()=>{
  for(const id of ['scenes','lighting','optics','tidegate','stationStudy']){
    const result=standalone(html(paths.get(id)),tools=>'<header class="local">'+tools+'</header>');
    assert(!/\/(?:navigation\.(?:css|js)|workspace\.js)|id="mx-context"|data-mx-link=/.test(result),id);
    assert(result.includes('<header class="local">'),id);
  }
});
