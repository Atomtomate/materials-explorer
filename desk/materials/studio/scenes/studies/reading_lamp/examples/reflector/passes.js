(function(){
  'use strict';
  const $=id=>document.getElementById(id);
  const frame=$('passes');
  const data=globalThis.lampPasses;
  if(!data||!globalThis.lampHead||!frame)return;
  const {time,selected}=globalThis.lampHead;
  const controls={'pass-hour':'dawn','pass-object':'new','pass-level':'clean'};
  const names={noisy:'Before denoising',clean:'After denoising',glow:'With room glow'};
  const copy={
    noisy:'The same AgX view shows the reflection before filtering. The fine speckle includes sampling noise. Follow the wide bars of light as you change the filter.',
    clean:'A denoiser removes most sampling noise and some fine detail. Look at the direction of the brush marks and the edge of the large reflection.',
    glow:'The room compositor spreads light near bright surfaces. Compare the outline of the reflection with the denoised image.'
  };
  let token=0;
  async function show(){
    const request=++token;
    for(const [id,value] of Object.entries(controls)){
      for(const button of $(id).querySelectorAll('button'))
        button.setAttribute('aria-pressed',String(button.value===value));
    }
    if(!frame.open)return;
    const {['pass-hour']:when,['pass-object']:body,['pass-level']:level}=controls;
    const version=body==='new'?selected:'fitting';
    const name=when+'-flare-'+version;
    const row=data[name];
    const label=body==='new'?'Convex brass':'Second fitting';
    const image=new Image();
    const well=$('stage-photo');
    well.setAttribute('aria-busy','true');
    try{
      image.alt=names[level]+' · '+label+' · '+time[when];
      image.src='evidence/signal/'+name+'-'+level+'.webp';
      await image.decode();
      if(request!==token)return;
      if(image.naturalWidth!==966||image.naturalHeight!==417)throw Error('Scale');
      well.replaceChildren(image);
      well.href=image.src;
      $('stage-title').textContent=names[level];
      $('stage-note').textContent=copy[level];
      $('stage-description').textContent=time[when]+' · '+label;
      $('stage-change').textContent=row.local[level].toFixed(2)+' Y′';
      $('stage-filter').textContent=row.denoising.toFixed(2)+' Y′';
      $('stage-glow').textContent=row.bloom.toFixed(2)+' Y′';
      $('stage-data').href='evidence/signal/'+name+'.json';
    }catch(error){
      if(request!==token)return;
      well.removeAttribute('href');
      well.replaceChildren('This saved pass is unavailable.');
    }finally{
      if(request===token)well.setAttribute('aria-busy','false');
    }
  }
  for(const id of Object.keys(controls)){
    $(id).addEventListener('click',e=>{
      const button=e.target.closest('button');
      if(!button)return;
      controls[id]=button.value;
      show();
    });
  }
  frame.hidden=false;
  frame.addEventListener('toggle',show);
  show();
})();
