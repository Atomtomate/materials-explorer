// The study owns its hash. Carry only the register controls in the query.
(()=>{
  'use strict';
  const inventory='../../inventory/index.html';
  const raw=new URLSearchParams(location.search).get('register')||'';
  const from=new URLSearchParams(raw);
  const valid=/^item=[a-z0-9]+(?:-[a-z0-9]+)*(?:&|$)/.test(raw)&&from.getAll('item').length===1;
  const state=valid?from:new URLSearchParams({item:document.currentScript.dataset.item});
  if(!state.has('method')&&!state.has('zoom'))state.set('card','1');
  // The destination is fixed. Even untrusted input is re-encoded as fragment data.
  const href=inventory+'#'+state.toString().replaceAll('%3A',':');
  for(const a of document.querySelectorAll('a[href="'+inventory+'"]'))a.setAttribute('href',href);
})();
