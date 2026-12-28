// The study owns its hash. Carry only the register controls in the query.
(()=>{
  'use strict';
  const inventory=document.currentScript.getAttribute('src').replace(/study-return\.js$/,'index.html');
  const raw=new URLSearchParams(location.search).get('register')||'';
  const from=new URLSearchParams(raw);
  const valid=raw.length<=8192 && /^item=[a-z0-9]+(?:-[a-z0-9]+)*(?:&|$)/.test(raw) && from.getAll('item').length===1;
  const harbour=document.querySelector('[data-mx-link="harbour"]');
  const siblings=new Set([...document.querySelectorAll('#mx-sections a:not(.mx-parent)')].map(a=>a.pathname));
  if(valid && (!harbour || from.get('item')===document.currentScript.dataset.item)){
    if(harbour)harbour.hash=from.toString();
    for(const a of document.links){
      const href=a.getAttribute('href');
      if(a.origin===location.origin&&siblings.has(a.pathname)&&!a.search&&!href.startsWith('#'))
        a.setAttribute('href',href.split('#')[0]+'?register='+encodeURIComponent(raw)+a.hash);
    }
  }
  if(harbour)return;
  const state=valid?from:new URLSearchParams({item:document.currentScript.dataset.item});
  if(!state.has('method')&&!state.has('zoom'))state.set('card','1');
  // The destination is fixed. Even untrusted input is re-encoded as fragment data.
  const fragment='#'+state.toString().replaceAll('%3A',':');
  const directory=new URL(inventory,location.href);
  for(const a of document.links){
    if(a.origin!==directory.origin)continue;
    const href=a.getAttribute('href');
    if(a.pathname===directory.pathname&&!a.hash){
      a.setAttribute('href',href+fragment);
    }
  }
  // The scene tab returns to the same light even when a study was opened
  // from a shared object link in a fresh tab.
  if(valid && from.has('time')){
    const mood=new URLSearchParams(from.get('mood')||'');
    for(const key of ['time','lamp','lock']){
      if(from.has(key))mood.set(key,from.get(key));
      else mood.delete(key);
    }
    for(const scene of document.querySelectorAll('#mx-primary [data-mx-to="scenes"]')){
      scene.setAttribute('href',scene.getAttribute('href')+'#'+mood.toString().replaceAll('%3A',':').replaceAll('%2C',','));
      scene.dataset.mxFixed='';
    }
  }
})();
