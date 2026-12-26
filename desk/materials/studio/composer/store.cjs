// Files are local to the Studio, never named by a caller.
'use strict';
const fs=require('node:fs');
const path=require('node:path');
const crypto=require('node:crypto');
const {pathToFileURL}=require('node:url');
const C=require('./design.js');
const root=path.dirname(__dirname);
const work=path.join(root,'.work');
const dir=path.resolve(process.env.NOCTURNE_CACHE||path.join(work,'composer'));
const sha=data=>crypto.createHash('sha256').update(data).digest('hex');
const digest=value=>sha(JSON.stringify(value));
const nonce=()=>crypto.randomBytes(16).toString('hex');
const address=name=>path.join(dir,name);
const fail=(code,message,key='')=>{throw new C.InputError(code,key,message)};
function write(file,data){
  fs.mkdirSync(path.dirname(file),{recursive:true});
  const tmp=file+'.'+nonce()+'.tmp';
  try{
    fs.writeFileSync(tmp,data,{flag:'wx'});
    fs.renameSync(tmp,file);
  }finally{fs.rmSync(tmp,{force:true})}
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
  const file=path.join(root,relative);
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
  const wheel=path.join(work,'blender');
  const version=fs.existsSync(wheel)&&fs.readdirSync(wheel).find(v=>/^bpy-[\d.]+\.dist-info$/.test(v));
  return version?version.slice(4,-10):'5.2.6';
}
function build(bundled=null){
  const {sharp,webp,vips}=require('sharp').versions;
  const bpy=blenderVersion();
  const files=Object.fromEntries([...code,...maps].map(p=>[p,source(p,!!bundled)??bundled?.files[p]]));
  return {engine:'Blender Cycles',bpy,device:process.env.CABINET_CUDA?'CUDA':'CPU',threads:8,
    output:{sharp,webp,vips,encoding:'webp-92-5-smart-subsample'},files};
}
module.exports={sha,digest,nonce,root,work,dir,address,write,json,artifact,save,fail,source,build,blenderVersion};
