/* Follow a header switch back to the last design left in this tab. An explicit
   file, recipe or shared link always opens exactly what its author supplied. */
(()=>{
  'use strict';
  const link=document.querySelector('a[data-editor]');
  if(!link)return;
  const destination=link.dataset.editor;
  if(!['cabinet','instrument'].includes(destination))return;
  const current=destination==='cabinet'?'instrument':'cabinet';
  const direct=link.getAttribute('href');
  const key=name=>'nocturne.last.'+name;
  function refresh(){
    let hash='';
    try{
      const previous=sessionStorage.getItem(key(destination));
      if(previous?.startsWith('#spec=')&&previous.length<=65536)hash=previous;
    }catch{/* Storage is optional on local file URLs. */}
    link.setAttribute('href',direct+hash);
  }
  function leaving(){
    try{
      const hash=location.hash;
      if(hash.startsWith('#spec=')){
        (current==='cabinet'?window.Cabinet:window.Explorer.engine).fromHash(hash);
        sessionStorage.setItem(key(current),hash);
      }else sessionStorage.removeItem(key(current));
    }catch{/* Keep a direct link available even when storage is disabled. */}
  }
  refresh();
  addEventListener('pageshow',refresh);
  link.addEventListener('click',leaving);
  link.addEventListener('auxclick',leaving);
})();
