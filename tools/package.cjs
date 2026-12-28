// Assemble a fresh release from Git files and a private, relocatable Python distribution.
'use strict';
const fs=require('node:fs');
const path=require('node:path');
const crypto=require('node:crypto');
const {execFileSync}=require('node:child_process');
const root=path.resolve(__dirname,'..');
const studio='desk/materials/studio/',composer=studio+'composer/';
const resolve=require('node:module').createRequire(path.join(root,composer,'package.json'));
const sharp=resolve('sharp');
const {maps}=resolve('./prepare.cjs');
const {sha}=resolve('./store.cjs');
const {isStudyViewer}=resolve('./public-assets.cjs');
const platform=process.platform+'-'+process.arch;
// Git Bash's GNU tar interprets Windows drive letters as remote host names.
const tar=process.platform==='win32'?path.join(process.env.SystemRoot,'System32','tar.exe'):'tar';
const tag=process.argv[2];
if(!/^v\d+\.\d+\.\d+(?:-[a-zA-Z0-9.-]+)?$/.test(tag||''))throw Error('Use node tools/package.cjs v1.2.3');
const build=path.join(root,'.work','release'),app=path.join(build,'app'),runtime=path.join(build,'runtime');
const dist=path.join(build,'dist');
const original='materials-catalog.tar.gz';
const url='https://github.com/Atomtomate/materials-explorer/releases/download/'+tag+'/';
const modules=path.join(runtime,'modules');
const run=(file,args,opts={})=>execFileSync(file,args,{cwd:root,stdio:'inherit',...opts});

function copy(name,target){
  const dest=path.join(target,name);
  fs.mkdirSync(path.dirname(dest),{recursive:true});
  fs.copyFileSync(path.join(root,name),dest);
}
function inputFiles(){
  const files=execFileSync('git',['ls-files','-z','--cached'],{cwd:root,encoding:'utf8'}).split('\0');
  // The fitted scene worker reuses the measured supports and their contact
  // checks. Ship only these runtime modules from the experimental renderers.
  const placement=new Set([
    'components/test_gauge.py','station/test_station.py',
    ...['bench','bench_light','check_cuff','placement','railway','render','window'].map(name=>'trial/'+name+'.py')
  ].map(file=>studio+'library/'+file));
  for(const name of placement)if(!files.includes(name))throw Error('Missing placement module '+name);
  return files.filter(file=>file===studio+'scenes/trial/instrument.py'||placement.has(file)||isStudyViewer(file)||/^(?:index\.html$|home\.css$|THIRD_PARTY\.md$|docs\/getting-started\.html$|assets\/|desk\/|examples\/constellate\/|output\/nocturne\/(?:scene-trial|bench-study)\/)/.test(file)
    &&!/(?:^|\/)(?:\.|node_modules\/|qa\/|workstreams\/|trial\/|__pycache__\/)|(?:\.test\.|\/test_|\/AGENTS\.md|\/ROADMAP\.md)|\.(?:ps1|cmd|log|zip|blend|pyc)$/.test(file)
    &&!/(?:\/(?:bench-trial|scene-trial|bake[^/]*|compile|audit|pack|boards)\.(?:cjs|js|py))$/.test(file));
}
async function packageApp(){
  if(!fs.existsSync(modules)||!fs.existsSync(path.join(runtime,'python',process.platform==='win32'?'python.exe':'bin/python3.13')))
    throw Error('Stage the private Python distribution and modules first.');
  if(fs.existsSync(app)||fs.existsSync(dist))throw Error('Use a clean release staging directory.');
  fs.mkdirSync(dist,{recursive:true});
  const catalog=studio+'catalog/';
  for(const name of ['LICENSE','docs/SOURCES.md','docs/LGPL-3.0.txt']){
    copy(name,app);
    copy(name,runtime);
  }
  fs.cpSync(path.join(build,'notices'),path.join(app,'notices'),{recursive:true});
  fs.cpSync(path.join(build,'notices'),path.join(runtime,'notices'),{recursive:true});
  for(const name of inputFiles()){
    if(!fs.lstatSync(path.join(root,name)).isFile())throw Error('Unexpected non-file '+name);
    if(name.startsWith(catalog+'library/')){
      const target=path.join(app,name);
      fs.mkdirSync(path.dirname(target),{recursive:true});
      await sharp(path.join(root,name)).resize(800,800,{fit:'inside',withoutEnlargement:true}).toFile(target);
    }else copy(name,app);
    // Keep the worker's existing relative asset paths and renderer fingerprints.
    if((name.startsWith(studio)&&/\.(?:py|json)$/.test(name))||name.startsWith('assets/games/wow/fonts/'))
      copy(name,runtime);
  }
  if(fs.existsSync(path.join(root,studio,'library/trial/README.md')))copy(studio+'library/trial/README.md',app);
  if(platform==='win32-x64')fs.copyFileSync(path.join(__dirname,'desktop/Start Materials Explorer.cmd'),path.join(build,'Start Materials Explorer.cmd'));
  if(platform==='linux-x64'){
    run('tar',['-czf',path.join(dist,original),catalog+'library',catalog+'manifest.json',catalog+'reviewed.json','THIRD_PARTY.md','LICENSE','docs/SOURCES.md']);
  }
  const index=path.join(app,catalog,'index.html');
  fs.writeFileSync(index,fs.readFileSync(index,'utf8').replace('<head>','<head>\n<meta name="originals" content="'+url+original+'">'));
  for (const [dir,file] of [[runtime,'cycles_device.py'],[app,'composer/cycles.cjs'],[runtime,'composer/worker.py'],[app,'composer/worker.cjs']]) {
    const source=fs.readFileSync(path.join(root,studio,file));
    if(!source.equals(fs.readFileSync(path.join(dir,studio,file))))throw Error('Missing or outdated renderer module '+file);
  }
  const fingerprints={};
  for(const name of maps){
    copy(studio+name,runtime);
    fingerprints[name]=sha(fs.readFileSync(path.join(runtime,studio,name)));
  }
  for(const name of ['THIRD_PARTY.md','tools/renderer-requirements.txt'])copy(name,runtime);
  const filename='renderer-'+platform+'.tar.gz',archive=path.join(dist,filename);
  run(tar,['-czf',archive,'-C',runtime,'.']);
  const digest=crypto.createHash('sha256');
  for await(const buf of fs.createReadStream(archive))digest.update(buf);
  const bytes=fs.statSync(archive).size;
  let expanded=0;
  for(const file of fs.readdirSync(runtime,{recursive:true,withFileTypes:true}))
    if(file.isFile())expanded+=fs.statSync(path.join(file.parentPath,file.name)).size;
  const pack={url:url+filename,bytes,required:bytes+expanded+256*1024*1024,sha256:digest.digest('hex')};
  const manifest={id:tag+'-'+platform,platform,bpy:'5.2.6',pack,maps:fingerprints};
  fs.writeFileSync(path.join(app,composer,'release.json'),JSON.stringify(manifest,null,2));
  fs.copyFileSync(process.execPath,path.join(app,process.platform==='win32'?'node.exe':'node'));
  console.log('Prepared',manifest.id,pack);
}
packageApp().catch(e=>{console.error(e);process.exitCode=1});
