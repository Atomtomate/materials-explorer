/* Resume work from the shared navigation only. Never redirect a pasted URL,
   an example, a file import or a page's own explicit return link. */
(() => {
  'use strict';
  const screen=document.documentElement.dataset.mxPage;
  if(!screen)return;
  const scene=document.documentElement.dataset.mxScene;
  let page=screen;
  const key=name=>'nocturne.last.'+name;
  const editors=['cabinet','instrument'];
  const designLink=document.querySelector('#mx-sections [data-mx-link="instrument"]');
  const focusKey=name=>name==='cabinet'?'part':'tool';
  const hashType={
    objects:/^#(?:observatory|harbour|editors)$/,
    workshop:/^#(?:(?:age|build|moving|craft)$|a=)/,
    cabinet:/^#spec=/, instrument:/^#(?:spec|placement)=/, dial:/^#spec=/,
    scenes:/^#time=/, concepts:/^#(?:collection|concept)=/,
    library:/^#(?:item|kind|q|assembly)=/, catalog:/^#(?:(?:item|kind|q|verdict)=|[a-z0-9-]+$)/,
    roomObjects:/^#item=/, lighting:/^#page=/,
    tidegate:/^#view=harbour(?:&|$)/, harbour:/^#item=/,
    harbourBook:/^#(?:study|detail)=/, paintings:/^#view=art(?:&|$)/,
    fieldNotes:/^#(?:air|sky|water|glass|signal|fluids|dust)$/,
    lamp:/^#view=/, form:/^#view=/, band:/^#[a-z]+=[^&]+&left=/, fitting:/^#[a-z-]+(?:\/[\w.-]+){0,2}$/,
    reflector:/^#test=/
  };
  const queryKeys={
    atlas:['view','zoom','plate','detail','gatherings','tooling','paper','cover','ribbon','route'],
    vernier:['view','against','cut'], signal:['pair']
  };
  function studyQuery(name,source){
    const query=new URLSearchParams();
    for(const key of queryKeys[name]||[]){
      const value=source.get(key);
      if(value&&value.length<=80)query.set(key,value);
    }
    return query;
  }
  function read(name){
    try{return sessionStorage.getItem(key(name))||''}
    catch{return ''} // Storage can be disabled, especially on file URLs.
  }
  function remember(){
    try{
      if(scene)sessionStorage.setItem(key('scene'),scene);
      if(Object.hasOwn(queryKeys,page)){
        const query=studyQuery(page,new URLSearchParams(location.search));
        if(query.size)sessionStorage.setItem(key(page+'.query'),query.toString());
        else sessionStorage.removeItem(key(page+'.query'));
      }
      if(!Object.hasOwn(hashType,page))return;
      let hash=location.hash;
      if(page==='objects'&&hash==='#all')hash='';
      if(page==='library'){
        // A library bookmark should not include a private editor document.
        const params=new URLSearchParams(hash.slice(1));
        params.delete('returnSpec');
        params.delete('focus');
        hash=params.size?'#'+params:'';
      }
      if(hash && (!hashType[page].test(hash)||hash.length>65536))return;
      if(editors.includes(page)){
        if(hash.startsWith('#spec=')){
          (page==='cabinet'?window.Cabinet:window.Explorer.engine).fromHash(hash);
        }else if(hash.startsWith('#placement='))window.NocturnePlacement.fromHash(hash);
        const browse=document.querySelector('[data-browse]');
        const focus=new URLSearchParams(browse.hash.slice(1)).get('focus');
        if(focus)sessionStorage.setItem(key(page+'.focus'),focus);
        else sessionStorage.removeItem(key(page+'.focus'));
      }
      if(page==='dial'&&hash)window.Nocturne.fromHash(hash);
      // Editing the clock in either inventory also changes the light to
      // resume from a different scene, the gallery or another section.
      if(page==='roomObjects'||page==='harbour'){
        const viewer=page==='roomObjects'?'scenes':'tidegate';
        const destination=document.querySelector('#mx-sections [data-mx-to="'+viewer+'"]')?.hash;
        if(destination&&hashType[viewer].test(destination))sessionStorage.setItem(key(viewer),destination);
      }
      if(hash)sessionStorage.setItem(key(page),hash);
      else sessionStorage.removeItem(key(page));
    }catch{/* Leave the last valid document intact. */}
  }
  const original=new WeakMap();
  // Reuse the time and any pinned reference when moving between tools, even
  // on the first visit to a scene's inventory via the other scene.
  function sceneFragment(target,saved){
    if(target==='roomObjects'||target==='lighting'){
      const state=new URLSearchParams(saved.slice(1));
      const live=page==='scenes'?location.hash:
        document.querySelector('#mx-sections [data-mx-to="scenes"]')?.hash;
      const light=live||read('scenes');
      if(!hashType.scenes.test(light))return saved;
      const mood=new URLSearchParams(light.slice(1));
      if(target==='roomObjects'){
        if(!state.has('item'))state.set('item',mood.get('view')==='atlas'?'atlas':'star-glass');
        for(const name of ['time','lamp','lock']){
          if(mood.has(name))state.set(name,mood.get(name));
          else state.delete(name);
        }
      }
      state.set('mood',light.slice(1));
      return '#'+state;
    }
    if(target==='harbourBook')return saved||'#study=dust';
    if(target==='paintings')return saved||'#view=art';
    if(target==='tidegate'&&scene==='tidegate'&&document.documentElement.dataset.mxSection==='objects'){
      const register=new URLSearchParams(location.search).get('register');
      const mood=new URLSearchParams(register).get('mood');
      if(['day','dawn','night'].includes(mood)){
        const state=new URLSearchParams(saved.slice(1));
        state.set('view','harbour');
        state.set('mood',mood);
        return '#'+state;
      }
    }
    if(target==='harbour'||target==='tidegate'&&page==='harbour'){
      const light=page==='tidegate'||page==='harbour'?location.hash:read('tidegate');
      const current=new URLSearchParams(light.slice(1));
      const params=new URLSearchParams(saved.slice(1));
      if(target==='harbour'&&!params.has('item'))params.set('item','valve');
      if(target==='tidegate')params.set('view','harbour');
      const mood=current.get('mood');
      if(['day','dawn','night'].includes(mood))params.set('mood',mood);
      return '#'+params;
    }
    return saved;
  }
  function refresh(){
    if(screen==='tidegate'){
      page=document.querySelector('#route [aria-current]')?.dataset.mxTo||screen;
    }
    const main=document.querySelector('#mx-primary [data-mx-tab=scenes]');
    if(main?.dataset.mxDefault){
      const tide=read('scene')==='tidegate';
      main.dataset.mxTo=tide?'tidegate':'scenes';
      main.setAttribute('href',tide?main.dataset.mxHarbour:main.dataset.mxDefault);
    }
    const resume=document.getElementById('resume');
    for(const a of document.querySelectorAll('#mx-primary a, #mx-links a[data-mx-to], #mx-scenes a, #mx-collection a, #mx-directory a, [data-mx-resume]')){
      const target=a.dataset.mxTo;
      if(target===page||a.hasAttribute('data-mx-fixed'))continue;
      if(target==='instrument'&&a.closest('#mx-choices')&&designLink?.hash.startsWith('#spec=')){
        a.setAttribute('href',designLink.getAttribute('href'));
        continue;
      }
      if(!Object.hasOwn(hashType,target)&&!Object.hasOwn(queryKeys,target)&&!a.dataset.mxItem)continue;
      if(a.hasAttribute('data-mx-link')&&!['cabinetStudies','lighting','tidegate'].includes(screen))continue;
      if(target==='scenes' && (page==='roomObjects'||page==='lighting') && a.hash)continue;
      if(target==='roomObjects' && (page==='scenes'||a.classList.contains('mx-parent')))continue;
      if(resume&&!resume.hidden&&a.href===resume.href)continue;
      if(a.hasAttribute('data-browse'))continue; // Owned by the editor.
      const saved=read(target);
      const hash=sceneFragment(target,saved.length<=65536 && hashType[target]?.test(saved)?saved:'');
      if(!original.has(a))original.set(a,new URLSearchParams(a.search));
      const params=studyQuery(target,new URLSearchParams(read(target+'.query')));
      const explicit=original.get(a).get('register');
      if(explicit)params.set('register',explicit);
      else if(a.dataset.mxItem){
        // A trip through Objects should retain the selected part, room light
        // and filters, without applying another object's filters to this one.
        const room=(page===a.dataset.mxRoom?location.hash:read(a.dataset.mxRoom)).slice(1);
        if(room.length<=8192 && new URLSearchParams(room).get('item')===a.dataset.mxItem)
          params.set('register',room);
      }
      if(editors.includes(target)){
        const focus=read(target+'.focus');
        if(/^[a-z][a-z.-]{0,48}$/.test(focus))params.set(focusKey(target),focus);
      }
      let href=a.getAttribute('href').split(/[?#]/)[0];
      if(params.size)href+='?'+params;
      href+=hash;
      if(!href&&target==='tidegate')href='#view=harbour';
      if(!href)continue;
      a.setAttribute('href',href);
    }
  }
  document.addEventListener('DOMContentLoaded',refresh);
  if(designLink)new MutationObserver(refresh).observe(designLink,{attributes:true,attributeFilter:['href']});
  document.addEventListener('mx-directory-ready',refresh);
  if(screen==='tidegate'||screen==='harbour'){
    addEventListener('mx-scene-change',refresh);
    addEventListener('hashchange',()=>queueMicrotask(refresh));
  }
  if(page==='roomObjects'){
    document.addEventListener('click',event=>{if(event.target.closest('#mx-open, #mx-picker button'))refresh()},true);
    document.addEventListener('keydown',event=>{if(event.ctrlKey||event.metaKey||event.target.closest('#mx-picker'))refresh()},true);
  }
  addEventListener('pageshow',refresh);
  addEventListener('pagehide',remember);
  // A new tab inherits session state at navigation time, before pagehide.
  for(const type of ['click','auxclick'])document.addEventListener(type,event=>{
    if(event.target.closest('a[href]'))remember();
  });
  // The library applies its explicit return document in its own popstate handler.
  if(page==='library')addEventListener('DOMContentLoaded',()=>addEventListener('popstate',refresh));
})();
