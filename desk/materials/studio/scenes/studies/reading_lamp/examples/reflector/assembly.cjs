'use strict';
// A source record of the Python modules actually loaded by build(m).
// Run with no arguments to check the saved record. The two measured
// hashes retain study-relative paths. Earlier groups use bare filenames.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {hash,manifest,names,sets,check}=require('./source.cjs');
const home=path.resolve(__dirname,'../..');
const output=path.join(__dirname,'evidence/sources.json');
const line=(file,h)=>h+'  '+file+'\n';
const body='examples/reflector/';
const stock='examples/fitting/';
const recipe={broadgold:'convex',pearl:'polished',pearlwipe:'polished',dressed:'treated'};

function read(filename){
  const bytes=fs.readFileSync(filename);
  const codec=bytes[0]===255&&bytes[1]===254?'utf16le':'utf8';
  return JSON.parse(bytes.toString(codec).replace(/^\uFEFF/,'').trim());
}

function validate(data,trial=false){
  const {choice,packages,files,defaults}=data;
  const family=recipe[choice];
  assert(family,choice);
  assert.deepEqual(defaults,{angleDeg:0,finish:'brass',reachMm:76,shade:'bell'});
  const flat=Object.values(packages).flat().sort();
  assert.deepEqual(flat,Object.keys(files).sort());
  assert.deepEqual(Object.keys(packages).sort(),['fitting','host','reflector']);
  const deps=names(sets[family]).map(name=>body+'parts/'+name);
  if(!trial)deps.push(body+'study.py');
  assert.deepEqual(packages.reflector,deps.sort());
  for(const name of flat){
    assert(/^(?:examples\/(?:fitting|reflector|reflector\/parts)\/)?[a-z_]+\.py$/.test(name),name);
    const text=fs.readFileSync(path.join(home,name),'utf8').replace(/\r\n?/g,'\n');
    assert.equal(hash(text),files[name],name);
  }
  const signature=keys=>hash(keys.slice().sort().map(k=>line(k,files[k])).join(''));
  assert.equal(signature(packages.reflector),data.bodySHA256);
  assert.equal(signature(flat),data.studySHA256);
  const stockHash=hash(packages.fitting.map(k=>{
    assert(k.startsWith(stock));
    return line(k.slice(stock.length),files[k]);
  }).join(''));
  assert.equal(stockHash,'4707801d030961991a1430e0125dd1359aec50ec8cbed7e7e28e9d7b644e4fe6');
  assert.equal(signature(packages.host),'e23ac7313d35b04f7585ba22a12f301845eebb6d75cbdc752eca2db46bac8558');
  assert.equal(check(manifest(path.join(__dirname,'parts'),names(sets[family]))),family);
  console.log(data.choice,packages.reflector.length,'reflector files,',flat.length,'lamp files',
      '\nReflector',data.bodySHA256,'\nStudy',data.studySHA256);
}

function main(){
  const [op,src]=process.argv.slice(2);
  assert([undefined,'--trial','--compare','--publish'].includes(op));
  assert.equal(Boolean(op),Boolean(src));
  const measured=read(src||output);
  validate(measured,op==='--trial');
  if(op==='--compare')assert.deepEqual(measured,read(output));
  if(op==='--publish'){
    const json=JSON.stringify(measured,null,2)+'\n';
    if(fs.existsSync(output))assert.equal(fs.readFileSync(output,'utf8'),json);
    else fs.writeFileSync(output,json,{flag:'wx'});
  }
}

if(require.main===module)main();
