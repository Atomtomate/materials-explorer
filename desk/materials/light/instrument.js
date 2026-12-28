'use strict';
(async()=>{
 const bake=new URLSearchParams(location.search).get('render')==='live';
 const canvas=document.querySelector('canvas');
 const pause=ms=>new Promise(resolve=>setTimeout(resolve,ms));
 const clamp=n=>Math.max(0,Math.min(1,n));
 let x=.14,y=.14,wear=.6,update=()=>{},request=0,mode='';
 const input=(u,v)=>{
   if(!Number.isFinite(u)||!Number.isFinite(v))return;
   x=clamp(u);y=clamp(v);
   if(!request)request=requestAnimationFrame(()=>{request=0;update()});
 };
 window.addEventListener('message',e=>{if(e.data?.type==='light'){if(Number.isFinite(e.data.wear))wear=clamp(e.data.wear);input(e.data.x??x,e.data.y??y)}});
 for(const evt of ['pointermove','pointerdown'])window.addEventListener(evt,e=>{
   const box=canvas.getBoundingClientRect();
   if(e.clientX<box.left||e.clientX>box.right||e.clientY<box.top||e.clientY>box.bottom)return;
   input((e.clientX-box.left)/box.width,(e.clientY-box.top)/box.height);
 });
 const status=k=>{mode=k;document.documentElement.dataset.render=k;parent.postMessage({type:'light-mode',mode:k},'*')};
 function staticFallback(){
   if(mode==='baked')return;
   // Decode only the nearby views. The normalised alpha accumulates a
   // weighted sum with source-over compositing. Each preset has an extra
   // exposure at the default wear to retain chips with sharp edges.
   const ids=['tl','tc','tr','ml','mc','mr','bl','bc','br'];
   const layers=ids.flatMap((id,index)=>(index%2?['','1']:['','6','1']).map(level=>{
     const image=new Image();image.alt='';image.style.opacity=0;
     image.onload=()=>input(x,y);
     canvas.parentElement.appendChild(image);return {id:id+level,index,image,level};
   }));
   update=()=>{
    const w=clamp((x-.14)/.72)*2,h=clamp((y-.14)/.72)*2;
    let sum=0;
    layers.forEach(({id,image,index:i,level})=>{
      let strength=level?wear:1-wear;
      if(i%2===0)strength=level==='6'?Math.min(wear/.6,(1-wear)/.4):level?clamp((wear-.6)/.4):clamp(1-wear/.6);
      const weight=clamp(1-Math.abs(w-i%3))*clamp(1-Math.abs(h-Math.floor(i/3)))*strength;
      if(!image.src&&weight>.001)image.src=id+'.webp';
      if(!image.naturalWidth)return;
      sum+=weight;image.style.opacity=sum?weight/sum:0;
    });
   };
   status('baked');update();
 }
 // Keep the frame responsive while the GPU compiles the full relief.
 if(!bake){staticFallback();await pause(240)}
 const gl=canvas.getContext('webgl2',{alpha:false,depth:false,stencil:false,antialias:false,preserveDrawingBuffer:true,powerPreference:'low-power',failIfMajorPerformanceCaveat:!bake});
 if(!gl)return staticFallback();
 const parallel=gl.getExtension('KHR_parallel_shader_compile');
 if(!bake){
   const ext=gl.getExtension('WEBGL_debug_renderer_info');
   const renderer=gl.getParameter(ext?.UNMASKED_RENDERER_WEBGL||gl.RENDERER);
   if(!parallel||/swiftshader|llvmpipe|softpipe|software|basic render|warp|swrast|lavapipe/i.test(renderer)){
     gl.getExtension('WEBGL_lose_context')?.loseContext();
     return staticFallback();
   }
 }
 canvas.addEventListener('webglcontextlost',staticFallback);
 async function program(frag){
  const prog=gl.createProgram();
  for(const [type,src] of [[gl.VERTEX_SHADER,vertex],[gl.FRAGMENT_SHADER,frag]]){
   const shader=gl.createShader(type);
   gl.shaderSource(shader,src);gl.compileShader(shader);
   gl.attachShader(prog,shader);gl.deleteShader(shader);
  }
  gl.linkProgram(prog);
  if(parallel)await pause(80);
  while(parallel&&!gl.getProgramParameter(prog,parallel.COMPLETION_STATUS_KHR)){
   if(gl.isContextLost())throw new Error('Context lost during compilation');
   await pause(40);
  }
  if(!gl.getProgramParameter(prog,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(prog));
  return prog;
 }
 try{
  const texSize=innerWidth<=510?1350:1800,H=texSize*2/3;
  await new Promise((ok,fail)=>{
    const tag=document.createElement('script');tag.src='stock.js';
    tag.onload=ok;tag.onerror=fail;document.head.append(tag);
  });
  const surfaces=window.dialStock.map(source=>{const img=new Image();img.src=source;return img});
  delete window.dialStock;
  const [p0,p1,p2]=await Promise.all([program(blank),program(slopes),program(lamps),...surfaces.map(img=>img.decode()),document.fonts.load('600 34px Besley'),document.fonts.load('500 24px Besley')]);
  if(gl.isContextLost())return;
  const size=()=>Math.min(texSize,Math.max(810,Math.ceil(innerWidth*devicePixelRatio*1.65/3)*3));
  canvas.width=size();canvas.height=canvas.width*2/3;
  const fb=gl.createFramebuffer();
  const texture=(src)=>{
   const tex=gl.createTexture();
   gl.bindTexture(gl.TEXTURE_2D,tex);
   if(src)gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,src);
   else gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,texSize,H,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
   gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
   gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
   gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
   gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
   return tex;
  };
  // A single repeatable noise table avoids expanding the hash into every
  // octave at every material branch when the driver compiles the program.
  const noise=()=>{
   const tex=gl.createTexture(),values=new Uint8Array(1024*1024);
   let seed=81441;
   for(let i=0;i<values.length;i++)values[i]=(seed=Math.imul(seed,1664525)+1013904223>>>0)>>>24;
   gl.bindTexture(gl.TEXTURE_2D,tex);
   gl.texImage2D(gl.TEXTURE_2D,0,gl.R8,1024,1024,0,gl.RED,gl.UNSIGNED_BYTE,values);
   gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
   return tex;
  };
  const maps={lettering:texture(makeFilm(texSize)),oak:texture(surfaces[0]),grip:texture(surfaces[1]),hide:texture(surfaces[2]),noiseTiles:noise(),paintMap:texture(),formMap:texture(),normalMap:texture(),ageMap:texture(),stockMap:texture()};
  const draw=(pr,inputs,outputs,props={})=>{
   gl.useProgram(pr);
   if(outputs.length){
    gl.bindFramebuffer(gl.FRAMEBUFFER,fb);
    const dst=outputs.map((key,i)=>{
     const attachment=gl.COLOR_ATTACHMENT0+i;
     gl.framebufferTexture2D(gl.FRAMEBUFFER,attachment,gl.TEXTURE_2D,maps[key],0);
     return attachment;
    });
    for(let i=outputs.length;i<4;i++)gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0+i,gl.TEXTURE_2D,null,0);
    gl.drawBuffers(dst);
    gl.viewport(0,0,texSize,H);
   }else{
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);
    gl.viewport(0,0,canvas.width,canvas.height);
   }
   inputs.forEach((key,i)=>{
    gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,maps[key]);gl.uniform1i(gl.getUniformLocation(pr,key),i);
   });
   for(const [k,v] of Object.entries(props))gl.uniform2fv(gl.getUniformLocation(pr,k),v);
   gl.drawArrays(gl.TRIANGLES,0,3);
  };
  draw(p0,['lettering','oak','grip','hide','noiseTiles'],['paintMap','formMap','ageMap','stockMap']);
  draw(p1,['formMap'],['normalMap'],{res:[texSize,H]});
  for(const k of ['lettering','oak','grip','hide','noiseTiles'])gl.deleteTexture(maps[k]);
  gl.deleteFramebuffer(fb);gl.deleteProgram(p0);gl.deleteProgram(p1);
  for(const k of ['paintMap','normalMap','ageMap','stockMap']){
    gl.bindTexture(gl.TEXTURE_2D,maps[k]);gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
  }
  const sync=gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE,0);
  gl.flush();
  while(sync&&!gl.isContextLost()&&gl.clientWaitSync(sync,0,0)===gl.TIMEOUT_EXPIRED)await pause(36);
  if(gl.isContextLost())return;
  if(sync)gl.deleteSync(sync);
  const repaint=()=>draw(p2,['paintMap','formMap','normalMap','ageMap','stockMap'],[],{lamp:[x,y],patina:[wear,0]});
  const fit=()=>{
    if(gl.isContextLost())return;
    const w=size();
    if(canvas.width!==w){canvas.width=w;canvas.height=w*2/3}
    repaint();
  };
  fit();
  const error=gl.getError();if(error!==gl.NO_ERROR)throw new Error('WebGL '+error);
  window.addEventListener('resize',fit);
  update=repaint;status('webgl');
  document.querySelectorAll('body>img').forEach(el=>el.remove());
 }catch(e){console.error(e);staticFallback()}
})();
