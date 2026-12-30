/* One route map for the desktop app and the unzipped, offline edition.
   The first page in a section is its landing page. Keep exact document links
   in the owning tool (data-mx-link) so a change of view never loses the file. */
(() => {
  'use strict';
  const studio = 'desk/materials/studio/';
  const library = studio + 'library/';
  const rooms = studio + 'scenes/';
  const studies = rooms + 'studies/';
  const glass = studies + 'star_glass/examples/vitreous/';
  const lamp = studies + 'reading_lamp/';
  const plateViews = [
    ['plate','Composed plate','desk/materials/plate/index.html','cabinet light wear image vectors'],
    ['relief','Cast relief','desk/materials/relief/index.html','cabinet light wear exposures'],
    ['engraved','Engraved brass','desk/materials/engraved/index.html','cabinet light wear swallow'],
    ['light','Live shading','desk/materials/light/index.html','cabinet light wear webgl']
  ];
  const plateIDs=plateViews.map(([id])=>id);
  const sections = {
    home: ['Home', [
      ['home', 'Materials Explorer', 'index.html', 'start overview rendering'],
      ['placements', 'Scene placement examples', 'index.html#placements', 'place an instrument bench rail cuff station']
    ]],
    objects: ['Objects', [
      ['objects', 'All objects', studio + 'objects/index.html', 'collection gallery designs editors studies'],
      ['cabinet', 'Cabinet editor', studio + 'index.html', 'music design finishes'],
      ['cabinetStudies', 'Cabinet studies', studio + 'studies.html', 'textures maps close ups scale'],
      ['dial', 'Volume dial', studio + 'patterns/index.html', 'pattern control editor'],
      ['workshop', 'Light & wear', 'desk/materials/index.html', 'light workshop direction lamp compare'],
      ...plateViews,
      ['reflections', 'Reflections', studio + 'reflections/index.html', 'lighting brass'],
      ['contact', 'Contact shadows', studio + 'reflections/contact.html', 'joints handle feet mounting pull'],
      ['surfaces', 'Edit surfaces', studio + 'index.html?panel=surfaces', 'roughness wear texture'],
      ['textures', 'Texture maps', studio + 'studies.html#textures', 'colour height roughness'],
      ['instrument', 'Instrument editor', library + 'index.html', 'gauge control wrist cuff cabinet signal panel station'],
      ['recipes', 'Recipe shelf', library + 'references.html', 'reference recipes'],
      ['compare', 'Compare designs', library + 'comparison.html', '20 instrument studies matrix'],
      ['mechanism', 'Live mechanism', library + 'mechanism/index.html', '3d inspector exploded glb'],
      ['panel', 'Signal panel', library + 'index.html?host=station', 'station 3a gauge lamp'],
      ['bench', 'Station 3A on oak', library + 'index.html?place=station&support=bench', 'scene placement bench'],
      ['rail', 'Station 3A on the railing', library + 'index.html?place=station&support=rail&light=platform', 'scene placement railway platform'],
      ['cuff', 'Wrist cuff on oak', library + 'index.html?place=cuff&support=bench', 'scene placement bench'],
      ['vernier', 'Star glass', studies + 'star_glass/index.html', 'transit vernier globe instrument gimbal'],
      ['orrery', 'Between two lights', studies + 'star_glass/examples/orrery/index.html', 'star glass orrery inside depth'],
      ['enamel', 'Cobalt over silver', glass + 'index.html', 'star glass enamel inlay'],
      ['lip', 'The lip and the lettering', glass + 'qa/index.html', 'star glass blue enamel'],
      ['joint', 'What holds the 40?', glass + 'qa/joint/index.html', 'star glass enamel joint light paths'],
      ['lamp', 'Reading lamp', lamp + 'index.html', 'brass articulated'],
      ['form', 'Form and finish', lamp + 'form.html', 'reading lamp'],
      ['band', 'The star band', lamp + 'finish.html', 'reading lamp 18x finish'],
      ['fitting', 'Brass, enamel and glass', lamp + 'fitting.html', 'reading lamp fittings'],
      ['reflector', 'The turned shade', lamp + 'examples/reflector/index.html', 'reading lamp reflector window brass opal'],
      ['atlas', 'Open atlas', studies + 'atlas/index.html', 'book binding pages'],
      ['progress', 'Making the atlas', studies + 'atlas/progress.html', 'book progress trials'],
      ['signal', 'Signal glass', rooms + 'tide_gate/glass/review.html', 'tide gate hollow crown scale'],
      ['tide', 'Signal locker', rooms + 'tide_gate/dust/inspect.html', 'dust tide gate light'],
      ['blind', 'Blind comparison', rooms + 'tide_gate/dust/blind/index.html', 'dust tide gate light above the brake']
    ]],
    scenes: ['Scenes', [
      ['scenes', 'The Star Glass', rooms + 'index.html', 'room lightroom mood time observatory indoor'],
      ['roomObjects', 'Room objects', rooms + 'inventory/index.html', 'inventory register table parts writing table atlas lamp globe'],
      ['lighting', 'Lighting notebook', rooms + 'lighting/index.html', 'room experiments light'],
      ['tidegate', 'The Tide Gate', rooms + 'tide_gate/index.html', 'harbour harbor outdoor lightroom mood daylight dawn night sea glass water dust sources'],
      ['harbour', 'Harbour objects', rooms + 'tide_gate/inventory/index.html', 'tide gate harbour harbor outdoor objects register inventory'],
      ['harbourBook', 'Harbour notebook', rooms + 'tide_gate/index.html#study=dust', 'tide gate harbour lighting experiments water signal sky'],
      ['fieldNotes', 'Light at the Tide Gate', rooms + 'tide_gate/synthesis/index.html', 'field notes harbour seven experiments print mist light'],
      ['roomPass', 'Beyond the three studies', studies + 'room_pass/index.html', 'star glass observatory surroundings components inventory'],
      ['lanternStudy', 'Landing lantern', rooms + 'tide_gate/water/lantern/compare.html', 'harbour tide gate water night lamp beam reflection'],
      ['leeStudy', 'In the lee of the landing', rooms + 'tide_gate/water/lee/compare.html', 'harbour tide gate water steps wake shelter'],
      ['smoke', 'Sea smoke in the channel', rooms + 'tide_gate/air/reach/look.html', 'tide gate harbour lighting air mist beam'],
      ['cloud', 'Broken cloud', rooms + 'tide_gate/sky/followup/compare.html', 'tide gate harbour sky sun lighting clouds'],
      ['paintings', 'Harbour paintings', rooms + 'tide_gate/index.html#view=art', 'tide gate illustration art'],
      ['ledger', 'Harbour ledger', rooms + 'tide_gate/index.html#view=ledger', 'tide gate measurements']
    ]],
    library: ['Library', [
      ['library', 'Design library', library + 'browse.html', 'components assemblies presets materials environments'],
      ['catalog', 'Material catalog', studio + 'catalog/index.html', 'source textures wood leather metal maps stock']
    ]],
    concepts: ['Concepts', [
      ['concepts', 'Concepts library', studio + 'concepts/index.html', 'design methods materials surface camera environment shade'],
      ['optics', 'Light in matter', studio + 'concepts/transport/index.html', 'optical studies transport scattering'],
      ['table', 'Study table', studio + 'concepts/transport/index.html#view=table', 'optical studies transport'],
      ['experiments', 'Open experiments', studio + 'concepts/transport/index.html#view=next', 'optical studies transport'],
      ['figures', 'People and animals', studio + 'concepts/figures/index.html', 'human character person crowd hair fur animal bird fish MPFB']
    ]],
    examples: ['Examples', [
      ['examples', 'Constellate', 'examples/constellate/index.html', 'gallery six designs'],
      ['stationStudy', 'Station 3A study', 'output/nocturne/scene-trial/index.html', 'placement panel railway workbench'],
      ['cuffStudy', 'Wrist cuff study', 'output/nocturne/bench-study/index.html', 'placement oak bench scale']
    ]],
    guides: ['Guides', [
      ['guides', 'Getting started', 'docs/getting-started.html', 'help first design rendering'],
      ['cabinetGuide', 'Cabinet guide', studio + 'composer/guide.html', 'handles help'],
      ['dialGuide', 'Volume dial guide', studio + 'patterns/guide.html', 'patterns help']
    ]]
  };
  // The switcher, object gallery and individual study pages share one list.
  // An editor is one way of working with an object, not a navigation level.
  const objects = [
    {name:'Star glass', pages:['vernier','orrery','enamel','lip','joint'], room:'roomObjects', item:'star-glass',
      image:studies+'star_glass/plates/transit.webp', description:'Read the transit scale and look under the blue glass at the cut silver.'},
    {name:'Reading lamp', pages:['lamp','form','band','fitting','reflector'], room:'roomObjects', item:'reading-lamp',
      image:lamp+'evidence/profile-atlas.webp', description:'Adjust the brass arm and follow the beam across the open atlas.'},
    {name:'Open atlas', pages:['atlas','progress'], room:'roomObjects', item:'atlas',
      image:studies+'atlas/spread.webp', description:'Turn from the printed stars to the ribbon, stitched spine and page edges.'},
    {name:'Music cabinet', pages:['cabinet','cabinetStudies','dial','workshop','reflections','contact'], more:['surfaces','textures',...plateIDs],
      image:studio+'composer/plates/387db8b0a6c5dc9e2d4b.webp', description:'Change the wood, leather and fittings, then compare the finish in different light.'},
    {name:'Instrument', pages:['instrument','recipes','compare','mechanism'], more:['panel','bench','rail','cuff'],
      image:library+'plates/cuff-864c550d7991b5668cf1.webp', description:'Fit a gauge to a wrist cuff or signal panel and inspect the mechanism in 3D.'},
    {name:'Signal glass', pages:['signal'], room:'harbour', item:'crown',
      image:rooms+'tide_gate/glass/plates/field.webp', description:'Compare the rim and engraved scale as light crosses the hollow crown.'},
    {name:'Signal locker', pages:['tide','blind'], room:'harbour', item:'hoist',
      image:rooms+'tide_gate/dust/plates/field.webp', description:'Open the shutter and trace the sun through the dust above the brake.'}
  ];
  // Keep the selected tool when changing scenes. In the other direction the
  // tool tabs always stay within the selected scene.
  const sceneTools=['Lightroom','Scene objects','Notebook'];
  const scenes=[['scenes','roomObjects','lighting'],['tidegate','harbour','harbourBook']];
  const sceneReferences={scenes:['roomPass'],tidegate:['paintings','ledger','fieldNotes','smoke','cloud','lanternStudy','leeStudy']};
  const sceneFor=id=>scenes.find(ids=>ids.includes(id)||sceneReferences[ids[0]]?.includes(id));
  const previews=plateViews.map(([, ,path])=>path);
  if (typeof document === 'undefined' && typeof module !== 'undefined' && module.exports) {
    module.exports = {sections, objects, scenes, sceneTools, sceneReferences, previews};
    return;
  }
  const root = new URL('../', document.currentScript.src);
  const localPath = location.pathname.slice(root.pathname.length).replace(/(^|\/)$/, '$1index.html');
  const pages = new Map();
  for (const [section, [,items]] of Object.entries(sections)) {
    for (const [id,label,path,terms] of items) pages.set(id,{id,label,path,terms,section});
  }
  const preview = previews.includes(localPath);
  // Only embedded workshop plates delegate navigation to the parent.
  if (preview && window.self !== window.top) return;
  const here=[...pages.values()].find(p=>p.path===localPath);
  if (!here) return;
  function currentPage() {
    if(here.id==='tidegate'){
      const state=new URLSearchParams(location.hash.slice(1));
      if(state.has('study')||state.has('detail'))return pages.get('harbourBook');
      if(state.get('view')==='art')return pages.get('paintings');
      if(state.get('view')==='ledger')return pages.get('ledger');
    }
    if(here.id==='optics'){
      const view=new URLSearchParams(location.hash.slice(1)).get('view');
      if(view==='table')return pages.get('table');
      if(view==='next')return pages.get('experiments');
    }
    return here;
  }

  // Relative URLs work under file:, localhost, and a mounted subdirectory.
  function relative(path) {
    const from = localPath.split('/').slice(0,-1), to = path.split('/');
    while (from.length && from[0]===to[0]) {from.shift(); to.shift();}
    return '../'.repeat(from.length)+to.join('/');
  }
  function link(id, label) {
    const page=pages.get(id), a=document.createElement('a');
    a.dataset.mxTo=id;
    const owner=objects.find(o=>o.pages[0]===id);
    if(owner?.item){
      a.dataset.mxItem=owner.item;
      a.dataset.mxRoom=owner.room;
    }
    a.setAttribute('href',relative(page.path));
    a.textContent=label||page.label;
    return a;
  }

  const header=document.createElement('header');
  header.id='mx-header';
  header.innerHTML=`<div class="mx-width">
    <a class="brand" aria-label="Materials Explorer home" data-mx-to="home">
      <svg width="34" height="34" viewBox="0 0 42 42" aria-hidden="true">
        <circle cx="21" cy="21" r="15"/><circle cx="21" cy="21" r="2"/>
        <path d="M21 1 24 18 41 21 24 24 21 41 18 24 1 21 18 18Z M9 9 15 15 M27 27 33 33 M9 33 15 27 M27 15 33 9"/>
      </svg>Materials Explorer</a>
    <nav id="mx-primary" aria-label="Main"></nav>
    <button id="mx-open" type="button" aria-haspopup="dialog" aria-expanded="false" aria-keyshortcuts="Control+k Meta+k">
      <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10" cy="10" r="6.8"/><path d="m15 15 6 6"/></svg>
      All pages <kbd>Ctrl K</kbd>
    </button>
  </div>`;
  const brand=header.querySelector('.brand'), primary=header.querySelector('nav'), opener=header.querySelector('button');
  brand.setAttribute('href',relative('index.html'));
  if(here.id==='home')brand.setAttribute('aria-current','page');
  if(/Mac|iPhone|iPad/.test(navigator.platform)) opener.querySelector('kbd').textContent='⌘ K';
  const editing=['instrument','cabinet'].includes(here.id);
  const object=objects.find(o=>o.pages.includes(preview?'workshop':here.id));
  const scene=sceneFor(here.id);
  // A standalone scene experiment belongs to that scene's Notebook.
  const scenePage=scene&&!scene.includes(here.id)?scene[2]:here.id;
  const parentScene=scene||scenes.find(ids=>ids.includes(object?.room));
  if(parentScene)document.documentElement.dataset.mxScene=parentScene[0];
  for(const [id,[label]] of Object.entries(sections)){
    if(id==='home')continue;
    const a=link(id==='scenes'&&parentScene?parentScene[0]:id,label);
    a.dataset.mxTab=id;
    if(id==='scenes'&&!parentScene){
      a.dataset.mxDefault=a.getAttribute('href');
      a.dataset.mxHarbour=relative(pages.get('tidegate').path);
    }
    if(id===here.section)a.setAttribute('aria-current',a.dataset.mxTo===here.id?'page':'location');
    if(id==='library' && editing)a.dataset.browse='';
    a.className='mx-top';
    primary.append(a);
  }
  document.documentElement.dataset.mxPage=here.id;
  document.documentElement.dataset.mxSection=here.section;
  document.body.prepend(header);

  // The arrow beside a section switches only between its objects or places.
  // The tools for the selected place live below the scene selector.
  function switcher(section,noun,prefix){
    const picker=document.createElement('div');
    picker.id=prefix+'picker';
    picker.className='mx-picker';
    const tab=primary.querySelector('[data-mx-tab="'+section+'"]');
    tab.before(picker);
    picker.innerHTML=`<button type="button" aria-label="Switch ${noun}" title="Switch ${noun}" aria-controls="${prefix}choices" aria-expanded="false">
      <svg viewBox="0 0 24 24" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>
    </button><div class="mx-choices" id="${prefix}choices" hidden></div>`;
    picker.prepend(tab);
    const chooser=picker.querySelector('button'), choices=picker.querySelector('.mx-choices');
    choices.setAttribute('role','group');
    choices.setAttribute('aria-label',sections[section][0]);
    function show(open){
      choices.hidden=!open;
      chooser.setAttribute('aria-expanded',String(open));
    }
    chooser.onclick=()=>show(choices.hidden);
    picker.addEventListener('keydown',e=>{
      if(e.altKey||e.ctrlKey||e.metaKey||e.shiftKey)return;
      // The focused menu owns its keys. Escape must leave a comparison,
      // animation or other activity in the underlying tool alone.
      if(!choices.hidden || e.key==='ArrowDown' || e.key==='ArrowUp')e.stopPropagation();
      if(e.key==='Escape'&&!choices.hidden){
        e.preventDefault();
        show(false);
        chooser.focus();
      }else if(['ArrowDown','ArrowUp'].includes(e.key)){
        e.preventDefault();
        show(true);
        const options=[...choices.children], i=options.indexOf(e.target);
        options[e.key==='ArrowDown'?(i+1)%options.length:i<=0?options.length-1:i-1].focus();
      }
    });
    document.addEventListener('click',e=>{
      if(chooser.contains(e.target)||choices.hidden)return;
      if(choices.contains(document.activeElement))chooser.focus({preventScroll:true});
      show(false);
    });
    document.addEventListener('focusin',e=>{if(!picker.contains(e.target))show(false)});
    return choices;
  }
  const choices=switcher('objects','object','mx-');
  const places=switcher('scenes','scene','mx-scene-');
  function sceneLink(targets){
    const tool=scene?Math.max(0,scene.indexOf(here.id===scenePage?currentPage().id:scenePage)):0;
    const a=link(targets[tool],pages.get(targets[0]).label);
    a.title=pages.get(targets[0]).label+' · '+sceneTools[tool];
    a.dataset.mxScene=targets[0];
    if(targets===scene)a.setAttribute('aria-current','location');
    return a;
  }
  places.append(...scenes.map(sceneLink));
  const gallery=document.getElementById('mx-collection');
  if(here.id==='harbour'){
    const study=document.getElementById('study-link');
    function showStudy(){
      const state=location.hash.slice(1);
      const id=new URLSearchParams(state).get('item');
      const owner=objects.find(o=>o.room===here.id&&o.item===id);
      study.hidden=!owner;
      if(!owner)return;
      study.textContent='Open '+owner.name+' →';
      study.href=relative(pages.get(owner.pages[0]).path)+'?register='+encodeURIComponent(state);
    }
    document.addEventListener('DOMContentLoaded',showStudy);
    window.addEventListener('mx-scene-change',showStudy);
    window.addEventListener('hashchange',showStudy);
  }
  for(const entry of objects){
    const id=entry.pages[0];
    const a=link(id,entry.name);
    if(entry===object)a.setAttribute('aria-current','location');
    if(['cabinet','instrument'].includes(id) && id!==here.id){
      a.dataset.editor=id;
      if(here.id==='library')a.id=id;
    }
    choices.append(a);
    if(gallery){
      const card=link(id);
      card.replaceChildren();
      const img=document.createElement('img'), heading=document.createElement('h2');
      const description=document.createElement('p'), category=document.createElement('small');
      img.src=relative(entry.image);
      img.alt='';
      category.textContent=entry.room?(entry.room==='harbour'?'Harbour':'Observatory'):'Design editor';
      heading.textContent=entry.name;
      description.textContent=entry.description;
      card.append(img,category,heading,description);
      gallery.append(card);
    }
  }
  const allObjects=link('objects');
  if(gallery)allObjects.setAttribute('aria-current','page');
  allObjects.dataset.mxFixed='';
  choices.append(allObjects);
  if(gallery){
    const groups=[...document.querySelectorAll('#mx-groups a')];
    function filterObjects(){
      const selected=groups.find(a=>a.hash===location.hash)||groups[0];
      for(const a of groups){
        if(a===selected)a.setAttribute('aria-current','true');
        else a.removeAttribute('aria-current');
      }
      let count=0;
      for(const card of gallery.querySelectorAll('a')){
        const category=card.dataset.mxRoom==='roomObjects'?'#observatory':card.dataset.mxRoom?'#harbour':'#editors';
        card.hidden=selected.hash!=='#all'&&category!==selected.hash;
        if(!card.hidden)count++;
      }
      document.getElementById('mx-count').textContent=selected.textContent+' · '+count+(count===1?' object':' objects');
    }
    filterObjects();
    window.addEventListener('hashchange',filterObjects);
  }

  // The short row is for this section only. The right-hand directory always
  // contains every destination, including deeper studies and compact views.
  const groups = [
    ['library','catalog'],
    ['concepts','optics','table','experiments','figures'],
    ['examples','stationStudy','cuffStudy'],
    ['guides','cabinetGuide','dialGuide']
  ];
  const siblings=preview?plateIDs:object?.pages||scene||groups.find(g=>g.includes(here.id))||[];
  const parent=preview?'workshop':object?.room;
  const context=preview?document.createElement('header'):document.getElementById('mx-context');
  if(preview){
    context.id='mx-context';
    context.setAttribute('role','group');
    header.after(context);
    document.documentElement.dataset.mxPreview='';
  }
  if(context){
    const row=document.createElement('div');
    row.className='mx-width';
    const nav=document.createElement('nav');
    nav.id='mx-sections';
    const localName=object?.name||sections[here.section][0];
    nav.setAttribute('aria-label',scene?'Scene tools':localName+' pages');
    if(scene){
      context.dataset.scene=scene[0];
      const chooser=document.createElement('nav');
      chooser.id='mx-scenes';
      chooser.setAttribute('aria-label','Scenes');
      chooser.append(...scenes.map(sceneLink));
      row.append(chooser);
    }
    // The portable Tide Gate field guide owns a standalone route bar. In the
    // complete app, reuse its real links and controls inside the shared row.
    const guide=here.id==='tidegate'?document.getElementById('route'):null;
    if(guide){
      for(const [route,id] of [['harbour','tidegate'],['study','harbourBook']]){
        const a=guide.querySelector('[data-route="'+route+'"]');
        a.dataset.mxLink=id;
        context.append(a);
      }
    }
    const order=parent?[parent,...siblings]:siblings;
    for(const id of order){
      const a=context.querySelector(`[data-mx-link="${id}"]`)||link(id);
      a.dataset.mxTo=id;
      if(scene)a.textContent=sceneTools[scene.indexOf(id)];
      if(id===here.id)a.setAttribute('aria-current','page');
      if(id===parent)a.classList.add('mx-parent');
      if(id===siblings[0])a.classList.add('mx-first');
      nav.append(a);
    }
    const links=document.createElement('div');
    links.id='mx-links';
    links.append(nav,...context.querySelectorAll('.mx-extra'));
    if(guide){
      const extra=document.createElement('nav');
      extra.className='mx-tools';
      extra.setAttribute('aria-label','Harbour references');
      for(const [route,id] of [['art','paintings'],['ledger','ledger']]){
        const a=guide.querySelector('[data-route="'+route+'"]');
        a.dataset.mxTo=id;
        const label=document.createElement('span');
        label.textContent=a.textContent;
        a.title=label.textContent;
        a.setAttribute('aria-label',label.textContent);
        const path=route==='art'?'M3 4h18v16H3z M3 17l6-6 4 4 3-3 5 5 M15 8h1':
          'M5 3h14v18H5z M9 3v18 M12 8h4 M12 12h4';
        a.innerHTML='<svg aria-hidden="true" viewBox="0 0 24 24"><path d="'+path+'"/></svg>';
        a.append(label);
        extra.append(a);
      }
      const routes=document.createElement('div');
      routes.id='route';
      guide.remove();
      routes.append(nav,extra);
      links.append(routes);
    }
    const toggle=document.createElement('button');
    toggle.id='mx-toggle';
    toggle.type='button';
    toggle.setAttribute('aria-controls',links.id);
    toggle.setAttribute('aria-expanded','false');
    const caption=document.createElement('span');
    toggle.append(caption);
    const shortcut=nav.querySelector('.mx-parent, .objects-link, #mood, #back, #return, .back, #all, [data-shelf]');
    shortcut?.classList.add('mx-shortcut');
    row.append(toggle,links,...context.children);
    context.replaceChildren(row);
    context.setAttribute('aria-label',sections[here.section][0]+' tools');

    // Measure real link and toolbar widths. A translated page, a late font or
    // the appearance of a return link can change the fit without a breakpoint.
    function close(){
      toggle.setAttribute('aria-expanded','false');
      links.classList.remove('mx-revealed');
    }
    function fit(){
      if(scene)return;
      close();
      context.removeAttribute('data-fit');
      for(const size of ['compact','short','icons']){
        if(row.scrollWidth<=row.clientWidth+1)break;
        context.dataset.fit=size;
      }
    }
    function selectPage(){
      const selected=currentPage();
      toggle.setAttribute('aria-label',selected.label+' · '+localName+' pages');
      caption.textContent=selected.label;
      if(guide){
        const tool=Math.max(0,scene.indexOf(selected.id));
        for(const target of scenes){
          const id=target[tool];
          for(const a of document.querySelectorAll('a[data-mx-scene="'+target[0]+'"]')){
            if(a.dataset.mxTo===id)continue;
            a.dataset.mxTo=id;
            a.title=pages.get(target[0]).label+' · '+sceneTools[tool];
            a.setAttribute('href',relative(pages.get(id).path));
          }
        }
      }
      for(const a of nav.children){
        if(a.dataset.mxTo===selected.id)a.setAttribute('aria-current','page');
        else if(scenePage!==here.id&&a.dataset.mxTo===scenePage)a.setAttribute('aria-current','location');
        else a.removeAttribute('aria-current');
      }
      fit();
    }
    selectPage();
    if(here.id==='optics'||guide)window.addEventListener('hashchange',selectPage);
    let width=0;
    new ResizeObserver(()=>{
      if(width!==row.clientWidth){width=row.clientWidth;fit()}
    }).observe(row);
    document.fonts.ready.then(fit);
    document.addEventListener('DOMContentLoaded',fit);
    const resume=context.querySelector('#resume');
    if(resume)new MutationObserver(fit).observe(resume,{attributes:true,attributeFilter:['hidden']});
    toggle.onclick=()=>{
      const open=links.classList.toggle('mx-revealed');
      toggle.setAttribute('aria-expanded',String(open));
    };
    document.addEventListener('click',e=>{
      if(!toggle.contains(e.target))close();
    });
    document.addEventListener('focusin',e=>{
      if(!context.contains(e.target))close();
    });
    context.addEventListener('keydown',e=>{
      if(!links.classList.contains('mx-revealed')||e.ctrlKey||e.metaKey||e.altKey)return;
      e.stopPropagation();
      if(e.key==='Escape'){
        e.preventDefault();
        close();
        toggle.focus();
      }
    });
  }
  const skip=document.createElement('button');
  skip.id='mx-skip';
  skip.type='button';
  skip.textContent='Skip to content';
  function focusPage(){
    const main=[...document.querySelectorAll('main')].find(el=>!el.hidden)||document.querySelector('#machine,canvas,[role="img"]');
    if(!main)return;
    if(!main.hasAttribute('tabindex'))main.tabIndex=-1;
    main.focus({preventScroll:true});
    main.scrollIntoView({block:'start'});
  }
  // Several tools own the entire URL fragment, including Back/Forward.
  skip.onclick=focusPage;
  header.before(skip);

  const localLink=id=>context?.querySelector(`#mx-links [data-mx-to="${id}"]`);
  // A standalone experiment may link to one particular notebook entry.
  // Keep that address whichever of the two scene selectors the reader uses.
  if(scene && scenePage!==here.id){
    const back=localLink(scenePage);
    if(back)for(const a of document.querySelectorAll('a[data-mx-scene="'+scene[0]+'"]')){
      a.setAttribute('href',back.getAttribute('href'));
      a.dataset.mxFixed='';
    }
  }
  function destination(id){
    // Prefer a page's own annotated link (return document, mood, etc.).
    return localLink(id)||header.querySelector(`[data-mx-to="${id}"]`);
  }
  // An active page must not reset an in-progress edit. Deliberate links to a
  // different view, such as a placement's original instrument, still work.
  function stayOnPage(event){
    const a=event.target.closest('a[data-mx-to]');
    if(!a||event.defaultPrevented||event.ctrlKey||event.metaKey||event.shiftKey||event.altKey||event.button)return;
    if(a.dataset.mxTo!==currentPage().id||a.hasAttribute('data-mx-link'))return;
    if(gallery&&location.hash&&location.hash!=='#all')return;
    if(here.id==='instrument' && location.hash.startsWith('#placement=') && a.hash.startsWith('#spec='))return;
    event.preventDefault();
    window.scrollTo(0,0);
  }
  header.addEventListener('click',stayOnPage);
  context?.addEventListener('click',stayOnPage);

  function directory(){
    const dialog=document.createElement('dialog');
    dialog.id='mx-directory';
    dialog.setAttribute('aria-labelledby','mx-heading');
    dialog.innerHTML=`<div class="mx-panel">
      <div class="mx-panel-top">
        <h2 id="mx-heading">All pages</h2>
        <button type="button" aria-label="Close pages" title="Close (Esc)"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m6 6 12 12M18 6 6 18"/></svg></button>
      </div>
      <label class="mx-search">
        <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10" cy="10" r="6.8"/><path d="m15 15 6 6"/></svg>
        <input type="search" aria-label="Search pages" placeholder="Search pages and tools" autocomplete="off" spellcheck="false" maxlength="120">
      </label>
      <div class="mx-feedback" role="status"></div>
      <nav aria-label="Page directory"></nav>
    </div>`;
    const list=dialog.querySelector('nav'), input=dialog.querySelector('input'), feedback=dialog.querySelector('[role=status]');
    const clean=value=>value.toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
    const records=[];
    for(const [key,[title,items]] of Object.entries(sections)){
      const details=document.createElement('details');
      const heading=document.createElement('summary');
      heading.textContent=title;
      details.append(heading);
      if(key===here.section)details.className='mx-here';
      const links=items.map(([id],index)=>{
        const item=pages.get(id);
        const a=link(id);
        // "All objects" always clears the collection filter. The main
        // Objects tab resumes the last collection in this tab.
        const original=id==='objects'?allObjects:destination(id)||context?.querySelector(`#mx-scenes [data-mx-to="${id}"]`);
        if(original && original.hasAttribute('href')){
          a.setAttribute('href',original.getAttribute('href'));
          a.dataset.mxFixed='';
        }
        if(id===currentPage().id)a.setAttribute('aria-current','page');
        const owner=objects.find(o=>o.pages.includes(id)||o.more?.includes(id));
        const place=sceneFor(id);
        const rootScene=place?.[0]===id;
        const tool=place&&!rootScene?sceneTools[place.indexOf(id)]:'';
        a.dataset.mxKind=place&&!rootScene?pages.get(place[0]).label:
          owner&&owner.pages[0]!==id?owner.name:title;
        const name=clean(item.label);
        const keywords=clean([place&&!rootScene?tool:title,name,item.terms,owner?.name].join(' '));
        return {id,a,keywords,name,section:index===0?clean(title):''};
      });
      records.push({key,details,links});
    }
    function sceneChoice(ids){
      const a=places.querySelector('[data-mx-scene="'+ids[0]+'"]').cloneNode(true);
      a.dataset.mxFixed='';
      return a;
    }
    // Keep the main objects in gallery order and directly clickable. A
    // separate disclosure gives access to all pages for just one object.
    function indexGroup({key,details,links}){
      details.open=key===here.section;
      details.replaceChildren(details.firstElementChild);
      function take(id){
        const {a}=links.find(entry=>entry.id===id);
        a.textContent=pages.get(id).label;
        return a;
      }
      if(key==='objects'||key==='scenes'){
        const isScene=key==='scenes';
        if(!isScene)details.append(take('objects'));
        const entries=isScene?scenes.map(ids=>({
          name:pages.get(ids[0]).label,pages:ids,more:sceneReferences[ids[0]]
        })):objects;
        for(const entry of entries){
          const main=entry.pages[0];
          const children=isScene?entry.pages:entry.pages.slice(1).concat(entry.more||[]);
          // A place changes the scene but retains the current view. Inside
          // it, the three named tools each have their own explicit address.
          const a=isScene?sceneChoice(entry.pages):take(main);
          a.textContent=entry.name;
          if(!isScene&&entry===object&&entry.pages[0]!==here.id){
            a.setAttribute('aria-current','location');
          }
          if(!children.length){details.append(a);continue;}
          const row=document.createElement('div'), toggle=document.createElement('button');
          const sub=document.createElement('div');
          row.className='mx-family';
          sub.id='mx-group-'+main;
          sub.className='mx-children';
          for(const id of children){
            const child=take(id);
            if(isScene)child.textContent=sceneTools[entry.pages.indexOf(id)];
            sub.append(child);
          }
          if(isScene&&entry.more?.length){
            const notes=document.createElement('details'), summary=document.createElement('summary');
            summary.textContent='Studies and references';
            notes.append(summary,...entry.more.map(take));
            sub.append(notes);
          }
          toggle.type='button';
          toggle.setAttribute('aria-label',entry.name+(isScene?' tools':' pages'));
          toggle.setAttribute('aria-controls',sub.id);
          function disclose(open){
            sub.hidden=!open;
            toggle.setAttribute('aria-expanded',String(open));
          }
          toggle.onclick=()=>disclose(sub.hidden);
          disclose(false);
          row.append(a,toggle);
          details.append(row,sub);
        }
      }else{
        details.append(...links.map(({id})=>take(id)));
      }
      list.append(details);
    }
    // Keep the normal directory grouped. For a search, show exact titles
    // and object names ahead of incidental mentions in another tool.
    function filter(){
      const query=clean(input.value);
      list.classList.toggle('mx-results',!!query);
      if(!query){
        list.replaceChildren();
        records.forEach(indexGroup);
        feedback.textContent='';
      }else if(query==='scene'||query==='scenes'){
        list.replaceChildren(...scenes.map(sceneChoice));
        feedback.textContent=scenes.length+' scenes';
      }else{
        const words=query.split(' ');
        const rank=({section,name})=>name===query||section===query?0:name.startsWith(query)?1:
          name.includes(query)?2:words.every(word=>name.includes(word))?3:4;
        const matches=records.flatMap(r=>r.links).filter(({keywords})=>words.every(word=>keywords.includes(word)));
        matches.sort((a,b)=>rank(a)-rank(b));
        list.replaceChildren(...matches.map(({a,id})=>{
          a.textContent=pages.get(id).label;
          return a;
        }));
        const count=matches.length;
        feedback.textContent=count?count+(count===1?' page':' pages'):'No pages found. Try “lamp” or “cabinet”.';
      }
      list.scrollTop=0;
    }
    filter();
    input.oninput=filter;
    dialog.querySelector('button').onclick=()=>dialog.close();
    dialog.addEventListener('click',e=>{
      if(e.target===dialog){dialog.close();return;}
      if(e.target.closest('a')){
        dialog.close();
        stayOnPage(e);
      }
    });
    dialog.addEventListener('keydown',e=>{
      e.stopPropagation();
      if(e.isComposing||e.altKey||e.ctrlKey||e.metaKey||e.shiftKey)return;
      if(e.key==='Escape'){
        e.preventDefault();
        dialog.close();
        return;
      }
      const links=[...list.querySelectorAll('details[open] a, :scope > a')].filter(a=>a.offsetWidth);
      const index=links.indexOf(e.target);
      if(e.target!==input&&index<0)return;
      if(e.key==='Enter' && e.target===input && clean(input.value)){
        e.preventDefault();
        links[0]?.click();
      }
      if(e.key==='ArrowDown'||e.key==='ArrowUp'){
        e.preventDefault();
        const move=index+(e.key==='ArrowDown'?1:-1);
        (index===-1&&move===-2?links.at(-1):links[move]||input)?.focus();
      }
    });
    const previous=document.activeElement;
    dialog.onclose=()=>{
      dialog.remove();
      opener.setAttribute('aria-expanded','false');
      if(previous===document.body)opener.focus({preventScroll:true});
    };
    document.body.append(dialog);
    document.dispatchEvent(new Event('mx-directory-ready'));
    opener.setAttribute('aria-expanded','true');
    dialog.showModal();
    if(matchMedia('(pointer: fine)').matches)input.focus({preventScroll:true});
    const active=list.querySelector('[aria-current]');
    if(active && active.getBoundingClientRect().bottom>list.getBoundingClientRect().bottom)
      active.scrollIntoView({block:'center'});
  }
  opener.onclick=directory;
  document.addEventListener('keydown',event=>{
    if(event.defaultPrevented||event.isComposing||event.altKey||event.shiftKey||!(event.ctrlKey||event.metaKey)||event.key.toLowerCase()!=='k')return;
    if(document.querySelector('dialog[open]'))return;
    event.preventDefault();
    directory();
  });
})();
