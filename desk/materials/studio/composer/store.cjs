// Files are local to the Studio, never named by a caller.
'use strict';
const fs=require('node:fs');
const path=require('node:path');
const crypto=require('node:crypto');
const {pathToFileURL}=require('node:url');
const C=require('./design.js');
const root=path.dirname(__dirname);
// Release resources are read-only (including on mounted AppImages).
// Developers can keep using their own Python, maps and cache in the checkout.
const release=json(path.join(__dirname,'release.json'));
const os=require('node:os');
const userHome=process.platform==='win32'?process.env.LOCALAPPDATA||path.join(os.homedir(),'AppData','Local'):
  process.platform==='darwin'?path.join(os.homedir(),'Library','Application Support'):
  process.env.XDG_DATA_HOME||path.join(os.homedir(),'.local','share');
const work=release?path.resolve(process.env.MATERIALS_DATA||path.join(userHome,'Materials Explorer'),release.id):path.join(root,'.work');
function current(){
  if(!release)return null;
  const name=json(path.join(work,'active.json'))?.name;
  return /^runtime-[a-f0-9]{32}$/.test(name)?path.join(work,name):null;
}
function runtime(base=current()){
  const cwd=base?path.join(base,'desk/materials/studio'):root;
  const python=base?path.join(base,'python',process.platform==='win32'?'python.exe':'bin/python3.13'):
    process.env.NOCTURNE_PYTHON||(process.platform==='win32'?'python':'python3');
  return {cwd,python,base};
}
const dir=path.resolve((!release&&process.env.NOCTURNE_CACHE)||path.join(work,'composer'));
const sha=data=>crypto.createHash('sha256').update(data).digest('hex');
const digest=value=>sha(JSON.stringify(value));
const nonce=()=>crypto.randomBytes(16).toString('hex');
const address=name=>path.join(dir,name);
const fail=(code,message,key='')=>{throw new C.InputError(code,key,message)};
const pause=new Int32Array(new SharedArrayBuffer(4));
function write(file,data,replace=fs.renameSync){
  fs.mkdirSync(path.dirname(file),{recursive:true});
  const tmp=file+'.'+nonce()+'.tmp';
  try{
    fs.writeFileSync(tmp,data,{flag:'wx'});
    // On Windows a concurrent reader can briefly block replacement. Keep
    // the previous complete file visible and retry only the atomic rename.
    for(let attempt=1;;attempt++){
      try{return replace(tmp,file)}
      catch(e){
        if(process.platform!=='win32'||attempt>=40||!['EPERM','EBUSY','EACCES'].includes(e.code))throw e;
        Atomics.wait(pause,0,0,10);
      }
    }
  }catch(error){
    try{fs.rmSync(tmp,{force:true})}catch{/* Preserve the write error. */}
    throw error;
  }
}
function json(file){
  try{return JSON.parse(fs.readFileSync(file,'utf8'))}
  catch(e){if(e.code==='ENOENT'||e instanceof SyntaxError)return null;throw e}
}
function artifact(name){
  if(typeof name!=='string'||!/^([a-f0-9]{64})\.(webp|zip)$/.test(name))return null;
  const file=address('artifacts/'+name);
  try{
    if(!fs.lstatSync(file).isFile())return null;
    const data=fs.readFileSync(file);
    if(sha(data)!==name.slice(0,64))return null;
    return data;
  }catch(e){if(e.code==='ENOENT')return null;throw e}
}
function save(data,ext){
  const sha256=sha(data),name=sha256+'.'+ext,file=address('artifacts/'+name);
  if(!artifact(name))write(file,data);
  return {sha256,bytes:data.length,file,uri:pathToFileURL(file).href,url:'/artifact/'+name};
}

const code=['composer/model.py','studio.py','cabinet.py','hardware.py','alloy.py','chasing.py','dial.py'];
const {maps}=require('./prepare.cjs');
const hashCache=new Map();
function source(relative,optional=false){
  const file=path.join(release&&relative.startsWith('.work/')?runtime().cwd:root,relative);
  const stat=fs.statSync(file,{throwIfNoEntry:false});
  if(!stat&&optional)return null;
  if(!stat)fail('MISSING_STOCK','Missing '+relative+'. Rebuild the working maps as described in composer/RENDERER.md.');
  const stamp=[stat.size,stat.mtimeMs,stat.ctimeMs,stat.ino].join('|');
  if(hashCache.get(file)?.stamp!==stamp)hashCache.set(file,{stamp,hash:sha(fs.readFileSync(file))});
  return hashCache.get(file).hash;
}
// Each build has a fixed input manifest. A portable copy can reuse the bundled plates
// without the large original maps. The hashes still describe the original build.
function blenderVersion(){
  if(release)return release.bpy;
  const wheel=path.join(work,'blender');
  const version=fs.existsSync(wheel)&&fs.readdirSync(wheel).find(v=>/^bpy-[\d.]+\.dist-info$/.test(v));
  return version?version.slice(4,-10):'5.2.6';
}
// Reconstruct existing receipts without probing Python. New jobs pass the
// resolved device explicitly before looking up or writing a cache entry.
function build(bundled=null,device=bundled?.device||'CPU'){
  const {sharp,webp,vips}=require('sharp').versions;
  const bpy=blenderVersion();
  const files=Object.fromEntries([...code,...maps].map(p=>[p,source(p,!!bundled)??bundled?.files[p]]));
  return {engine:'Blender Cycles',bpy,device,threads:8,
    output:{sharp,webp,vips,encoding:'webp-92-5-smart-subsample'},files};
}
module.exports={release,current,runtime,sha,digest,nonce,root,work,dir,address,write,json,artifact,save,fail,source,build,blenderVersion};
