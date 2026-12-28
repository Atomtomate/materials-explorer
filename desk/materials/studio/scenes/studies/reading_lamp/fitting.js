(() => {
  'use strict';
  const $ = sel => document.querySelector(sel);
  const items = window.lampFittings;
  const {views, trials, motion, cards} = items;
  const dock = $('#window'), zoom = $('#zoom'), dialog = $('#inspection');
  const range = box => box.querySelector('input');
  const file = stem => 'evidence/fitting/' + stem + '.webp';
  let active, inspect, change = 0, cut = 0;
  function button(label, fn) {
    const b = document.createElement('button');
    b.type = 'button';
    b.textContent = label;
    b.addEventListener('click', fn);
    return b;
  }
  function thumbnail(label, stem, fn, lazy=false) {
    const b = button(label, fn);
    const img = new Image();
    if(lazy)img.loading='lazy';
    img.decoding='async';
    img.onerror=()=>{
      const notice=document.createElement('span');
      notice.className='missing-print';
      notice.textContent='No preview';
      img.replaceWith(notice);
    };
    img.src = file(stem);
    img.alt = '';
    b.prepend(img);
    return b;
  }
  function load(stem) {
    return new Promise((ok, fail) => {
      const img = new Image();
      img.onload = () => ok(img);
      img.onerror = () => fail(new Error('This copy is missing ' + imageName(stem) + '. Choose another comparison. The previous view is unchanged.'));
      img.src = file(stem);
    });
  }
  const imageName = stem => stem + '.webp';
  function paint(box, pair) {
    for (const [image, name] of [[pair.a,'first'],[pair.b,'revised']]) {
      const target = box.querySelector('.' + name);
      target.src = image.src;
      const base = pair.revision ? 'Control' : 'First fitting';
      target.alt = (name === 'first' ? base : pair.revision || 'Revised fitting') + ' · ' + pair.title;
    }
  }
  async function images(v) {
    const [a,b] = await Promise.all([load(v.old),load(v.img)]);
    if (a.naturalWidth !== b.naturalWidth || a.naturalHeight !== b.naturalHeight)
      throw new Error('The saved photographs have different frame sizes.');
    return {...v, a, b, w:b.naturalWidth, h:b.naturalHeight};
  }
  function slide(box, n) {
    const input = range(box);
    input.value = Math.max(0, Math.min(100, n));
    const pos = +input.value;
    box.style.setProperty('--cut', pos+'%');
    const single = pos === 100 || pos === 0;
    box.classList.toggle('solo', single);
    const bar = box === dock ? $('#desk') : dialog;
    for (const b of bar.querySelectorAll('[data-cut]'))
      b.setAttribute('aria-pressed', Number(b.dataset.cut) === (single ? pos : 50));
    const experiment = box === zoom && inspect?.revision;
    const left = experiment ? 'Control' : 'First', right = experiment ? 'Trial' : 'Revised';
    box.dataset.left = left;
    box.dataset.right = right;
    box.classList.toggle('tight-left', pos<22);
    box.classList.toggle('tight-right', pos>78);
    input.setAttribute('aria-valuetext', pos + '% ' + left + ', ' + (100-pos) + '% ' + right);
    if (box === dock) cut = pos;
  }
  function install(box, root) {
    for (const b of root.querySelectorAll('[data-cut]'))
      b.addEventListener('click', () => {
        let n=+b.dataset.cut;
        if (box===zoom && n===50 && box.classList.contains('pan')) {
          const viewport=$('.scroll').getBoundingClientRect();
          const rect=box.getBoundingClientRect();
          n=Math.round(100*(viewport.left+viewport.width/2-rect.left)/rect.width);
        }
        slide(box,n);
      });
    const input = range(box);
    input.addEventListener('input', () => slide(box,+input.value));
    // The pixel-width of an invisible native thumb differs by browser.
    // Map the whole actual image rectangle to [0,100] for a precise wipe.
    let drag;
    function move(e) {
      if (drag !== e.pointerId) return;
      const rect = box.getBoundingClientRect();
      slide(box,Math.round((e.clientX-rect.left)*100/rect.width));
    }
    input.addEventListener('pointerdown', e => {
      if (e.button !== 0 || !e.isPrimary) return;
      e.preventDefault();
      input.focus({preventScroll:true});
      input.setPointerCapture(e.pointerId);
      drag = e.pointerId;
      move(e);
    });
    input.addEventListener('pointermove', move);
    input.addEventListener('lostpointercapture', () => {drag = undefined;});
  }
  // On the native plate, only the divider changes the split. Every other
  // pixel remains available for dragging to another detail, even on touch.
  function pan() {
    const scroll=$('.scroll');
    let start;
    zoom.addEventListener('pointerdown', e => {
      if (!zoom.classList.contains('pan') || e.target !== zoom ||
          e.pointerType === 'touch' || e.button !== 0 || !e.isPrimary) return;
      e.preventDefault();
      start = [e.pointerId,e.clientX+scroll.scrollLeft,e.clientY+scroll.scrollTop];
      zoom.setPointerCapture(e.pointerId);
      zoom.classList.add('moving');
    });
    zoom.addEventListener('pointermove',e => {
      if (e.pointerId !== start?.[0]) return;
      scroll.scrollTo(start[1]-e.clientX,start[2]-e.clientY);
    });
    zoom.addEventListener('lostpointercapture',e => {
      if (e.pointerId !== start?.[0]) return;
      start = undefined;
      zoom.classList.remove('moving');
    });
  }
  const steps=$('#room-steps'), finder=$('#finder');
  const crops=[
    {id:'whole',label:'2×',rect:[1234,222,430,570]},
    {id:'head',label:'6×',rect:[1336,266,268,190]},
    {id:'band',label:'18×',rect:[1378,356,88,66]}
  ];
  let eye=null;
  function showGate(gate){
    finder.hidden=true;
    if(!eye||!gate)return;
    const [x,y,w,h]=eye.rect, [u,v,a,b]=gate.rect;
    if(a>=w||b>=h)return;
    Object.assign(finder.style,{left:100*(u-x)/w+'%',top:100*(v-y)/h+'%',
      width:100*a/w+'%',height:100*b/h+'%'});
    finder.hidden=false;
  }
  for(const gate of crops){
    const place=views.find(v=>v.id===gate.id);
    const b=button(gate.label,()=>go(place,active.id,true));
    b.setAttribute('aria-label',place.name+' at '+gate.label);
    b.title=place.name+' · '+gate.label;
    b.addEventListener('focus',()=>showGate(gate));
    b.addEventListener('pointerenter',()=>showGate(gate));
    b.addEventListener('pointerleave',()=>showGate());
    b.addEventListener('blur',()=>showGate());
    steps.append(b);
  }
  function context(v,row,pair){
    eye=['dawn','night'].includes(row.id)&&crops.find(c=>c.id===v.id);
    showGate();
    steps.hidden=!eye;
    for(const [index,b] of [...steps.children].entries())b.setAttribute('aria-pressed',crops[index]===eye);
    $('#setting').textContent=eye?row.gate.split(' · ').slice(0,2).join(' · '):row.gate;
    const pixels=document.createElement('span');
    pixels.textContent=pair.w+' × '+pair.h+'  ·  ';
    $('#resolution').replaceChildren(pixels,row.spp+' spp');
  }
  function size(box, pair, scale) {
    if (!pair) return;
    box.style.width = Math.round(pair.w*scale)+'px';
    box.style.height = Math.round(pair.h*scale)+'px';
  }
  function fit() {
    const stage = $('#stage');
    if (active) size(dock, active, Math.min(stage.clientWidth/active.w,stage.clientHeight/active.h));
  }
  function resizeDialog(centre) {
    if (!dialog.open || !inspect) return;
    const container = $('.scroll');
    const preview = $('#preview').value;
    const fitted = preview === 'fit';
    const scale = fitted ? Math.min(1,container.clientWidth/inspect.w,container.clientHeight/inspect.h) :
      preview === 'native' ? 1 : Math.min(1, Number(preview)/inspect.w);
    size(zoom, inspect, scale);
    zoom.classList.toggle('pan', !fitted && (inspect.w*scale>container.clientWidth || inspect.h*scale>container.clientHeight));
    $('#fit').setAttribute('aria-pressed',String(fitted));
    $('#fit').textContent = fitted ? '100%' : 'Fit';
    if (centre) {
      container.scrollLeft = Math.max(0,(container.scrollWidth - container.clientWidth)*.5);
      container.scrollTop = Math.max(0,(container.scrollHeight - container.clientHeight)*.5);
    }
    $('#zoom-note').textContent = Math.round(inspect.w*scale) + ' × ' + Math.round(inspect.h*scale);
    $('#zoom-note').title = inspect.w + ' × ' + inspect.h + ' native pixels';
  }
  function show(pair, at) {
    inspect = pair;
    paint(zoom, pair);
    $('#inspected').textContent = pair.title;
    $('#open-image').href = file(pair.img);
    $('#open-image').textContent = pair.revision ? 'Open trial' : 'Open revised image';
    dialog.querySelector('[data-cut="0"]').textContent = pair.revision ? 'Trial' : 'Revised';
    dialog.querySelector('[data-cut="100"]').textContent = pair.revision ? 'Control' : 'First';
    slide(zoom,at);
    $('#preview').value='native';
    for (const opt of $('#preview').options) opt.disabled=Number(opt.value)>pair.w;
    dialog.showModal();
    resizeDialog(true);
  }
  function warning(error) {
    $('#message').textContent = error.message;
  }
  function route(hash) {
    const url=new URL(location.href);
    url.hash=hash;
    history.replaceState(null,'',url);
  }
  function remember(v, id, card) {
    route(v.id+'/'+id+(card?'/'+card.angle:''));
  }
  const lampButton=$('#strip'), angle=$('#raking');
  function chooseCard(degrees) {
    go(views.find(v=>v.id==='band'),'rose',true,degrees);
  }
  lampButton.addEventListener('click',()=>chooseCard(
    lampButton.getAttribute('aria-pressed')==='true'?undefined:Number(angle.value)));
  angle.addEventListener('input',()=>chooseCard(Number(angle.value)));
  const degreesText=value=>(value>0?'+':value<0?'−':'')+Math.abs(value)+'°';
  function showCard(enabled, card){
    $('#rake').hidden=!enabled;
    if(!enabled)return;
    const on=!!card;
    lampButton.setAttribute('aria-pressed',String(on));
    lampButton.textContent=on?'Strip on':'Strip off';
    if(on)angle.value=card.angle;
    angle.setAttribute('aria-valuetext',degreesText(Number(angle.value))+(on?'':' · strip off'));
    $('#strip-angle').textContent=on?degreesText(card.angle):'Off';
  }
  function settingsFor(row) {
    const reachMm = row.reach || 76;
    const frame = ({70:'short',82:'long'})[reachMm] || 'atlas';
    const recipe = {angleDeg:0,shade:'bell',finish:'brass',reachMm};
    $('#save').textContent = row.reach?'Save '+reachMm+' mm · JSON':'Save settings · JSON';
    $('#save').href = 'data:application/json;charset=utf-8,'+encodeURIComponent(JSON.stringify(recipe,null,2)+'\n');
    $('#save').download = 'reading-lamp-fitting-'+reachMm+'mm.json';
    $('#settings-editor').href = 'index.html#view=profile&frame='+frame;
  }
  async function go(v, light, store, degrees) {
    const x = ++change;
    const row = v.photos.find(p => p.id===light) || v.photos[0];
    $('#message').textContent = '';
    $('#stage').setAttribute('aria-busy','true');
    $('#full').disabled = true;
    try {
      const rose=v.id==='band'&&row.id==='rose';
      const card=rose&&cards.find(c=>c.angle===degrees);
      const pair = await images({...row,...card,title:row.title || v.title});
      if (x !== change) return;
      const n = views.indexOf(v);
      for (const [i,b] of [...$('#places').children].entries()) {
        b.setAttribute('aria-current', i===n);
        if (n===i) {
          const rail = $('#places');
          const start = rail.getBoundingClientRect().left;
          const offset = b.getBoundingClientRect().left - start;
          if (offset<0 || offset+b.offsetWidth>rail.clientWidth)
            rail.scrollLeft += offset + (b.offsetWidth-rail.clientWidth)/2;
        }
      }
      const buttons = v.photos.map(p => {
        const b = button(p.label,() => go(v,p.id,true));
        b.setAttribute('aria-pressed',p===row);
        return b;
      });
      const refocus = $('#light').contains(document.activeElement);
      $('#light').replaceChildren(...buttons);
      if (refocus) buttons[v.photos.indexOf(row)].focus({preventScroll:true});
      active = pair;
      paint(dock,pair);
      fit();
      slide(dock,cut);
      context(v,row,pair);
      showCard(rose,card);
      $('#entry').textContent = String(n+1).padStart(2,'0') + ' of ' + views.length + '  /  ' + v.name;
      $('#title').textContent = pair.title;
      $('#observation').textContent = row.note || v.note;
      const cue=$('#look');
      cue.textContent = row.check || v.check;
      const link=document.createElement('a');
      const target={
        band:['#section','Measure the layers'],
        head:['#motion/atlas','Try the stops'],
        glass:['#motion/atlas/off','Switch off at midnight'],
        pivot:['#motion/raised','See the right stop'],
        socket:['#trails/fit','Compare the cuts'],
        foot:['#motion/atlas','Switch the lamp'],
        weight:['#motion/lowered','See the lower limit'],
        whole:['#motion/atlas','Aim at the atlas']
      }[v.id];
      [link.href,link.textContent]=target;
      if(target[0]!=='#section'||window.lampSection)cue.append(' ',link);
      if(v.id==='band'&&!rose){
        const lightLink=document.createElement('a');
        lightLink.href='#band/rose/0';
        lightLink.textContent='Move the light';
        cue.append(' · ',lightLink);
      }
      settingsFor(row);
      if (store) remember(v,row.id,card);
    } catch (error) {
      if (x === change) warning(error);
    } finally {
      if (x === change) {
        $('#stage').setAttribute('aria-busy','false');
        $('#full').disabled = !active;
      }
    }
  }
  let moveID=0, jointSetting=motion[1], lit=true;
  async function pose(row,store,power=lit) {
    jointSetting=row;
    lit=power;
    const token=++moveID;
    const caption=$('#motion');
    caption.setAttribute('aria-busy','true');
    try {
      const [beam,joint]=await Promise.all([load(power?row.beam:row.off),load(row.clutch)]);
      if (token!==moveID) return;
      const label=(row.angle>0?'+':'')+row.angle+'°';
      $('#beam').src=$('#beam-link').href=beam.src;
      $('#pointer').src=$('#pointer-link').href=joint.src;
      $('#beam').alt='The atlas at midnight, lamp '+(power?'on':'off')+', arm at '+label;
      $('#power').setAttribute('aria-pressed',power);
      $('#power').textContent=power?'Lamp on':'Lamp off';
      $('#pointer').alt='Stationary pointer and moving wheel, arm at '+label;
      const [[a,b],[c,d]]=row.path;
      const line=$('#ray line');
      for(const [key,value] of Object.entries({x1:1500*a,y1:1000*b,x2:1500*c,y2:1000*d}))
        line.setAttribute(key,value);
      for(const [i,dot] of [...$('#ray').querySelectorAll('circle')].entries()){
        dot.setAttribute('cx',1500*(i===0?a:c));
        dot.setAttribute('cy',1000*(i===0?b:d));
      }
      $('#angle').textContent=label+'  /  '+row.page+' page';
      $('#result').textContent=power?row.note:'The sky and the room lights stay fixed. Show the aim to see where the lamp will shine when switched on.';
      $('#hit').textContent=(power?'Hit':'Aim')+' in mm   '+row.hit.map(v=>v.toFixed(1)).join('  ·  ');
      const save=$('#save-angle');
      const recipe={angleDeg:row.angle,shade:'bell',finish:'brass',reachMm:76};
      save.href='data:application/json;charset=utf-8,'+encodeURIComponent(JSON.stringify(recipe,null,2)+'\n');
      save.download='reading-lamp-fitting-'+row.id+'.json';
      save.textContent='Save '+label+' · JSON';
      $('#edit-angle').href='index.html#view=beam&frame='+row.id+'&aim=1';
      for(const [i,b] of [...$('#poses').children].entries())
        b.setAttribute('aria-pressed',row===motion[i]);
      if(store)route('motion/'+row.id+(power?'':'/off'));
    } catch (error) {
      if(token===moveID)$('#result').textContent=error.message;
    } finally {
      if (token===moveID)caption.setAttribute('aria-busy','false');
    }
  }
  for(const p of motion) $('#poses').append(button(p.label,()=>pose(p,true)));
  $('#power').addEventListener('click',()=>pose(jointSetting,true,!lit));
  $('#guide').addEventListener('click',e=>{
    const current=e.currentTarget.getAttribute('aria-pressed')==='true';
    e.currentTarget.setAttribute('aria-pressed',!current);
    e.currentTarget.textContent=current?'Show aim':'Hide aim';
    $('#ray').toggleAttribute('hidden',current);
  });
  const groups={all:'All',band:'Star band',finish:'Surfaces',fit:'Fittings'};
  function filter(group,persist){
    const id=Object.hasOwn(groups,group)?group:'all';
    for(const node of $('#experiments').children)
      node.hidden=id!=='all'&&node.dataset.group!==id;
    for(const b of $('#groups').children)b.setAttribute('aria-pressed',b.dataset.group===id);
    if(persist){
      route('trails'+(id==='all'?'':'/'+id));
      $('#trails').scrollIntoView();
    }
  }
  for(const [id,title] of Object.entries(groups)){
    const b=button(title,()=>filter(id,true));
    b.dataset.group=id;
    b.setAttribute('aria-pressed',id==='all');
    $('#groups').append(b);
  }
  function init() {
    const [id, l, power] = location.hash.slice(1).split('/');
    if(id==='band'&&active)$('#desk').scrollIntoView({block:'start'});
    if(id==='trails')filter(l,false);
    if(id==='motion'||!active) {
      pose(motion.find(p=>p.id===l)||motion[1],false,power!=='off').then(()=>{
        if(id==='motion')$('#motion').scrollIntoView();
      });
    }
    if(['section','trails'].includes(id)){
      if(!active)go(views[0],null,false);
      requestAnimationFrame(()=>$('#'+id).scrollIntoView());
    } else if(id!=='motion'||!active)go(views.find(v => v.id===id) || views[0], l, false, power===undefined?undefined:Number(power));
  }
  views.forEach(v => $('#places').append(thumbnail(v.name,v.photos[0].img,
      () => go(v,active && active.id,true))));
  for (const t of trials) {
    const div = document.createElement('article');
    div.className = 'experiment';
    div.dataset.group=t.group;
    const block = document.createElement('div'), head = document.createElement('h3');
    const note = document.createElement('p'), samples = document.createElement('div');
    head.textContent = t.title;
    note.textContent = t.note;
    block.append(head,note);
    samples.className = 'samples';
    for (const [revision,img] of t.tests) {
      const b = thumbnail(revision,img,async () => {
        try {
          const pair = await images({old:t.old, img, revision, title:t.title+' · '+revision});
          show(pair,50);
        } catch (error) {warning(error);}
      },true);
      b.setAttribute('aria-label', 'Compare ' + t.title + ' · ' + revision);
      samples.append(b);
    }
    div.append(block,samples);
    $('#experiments').append(div);
  }
  install(dock,$('#desk'));
  install(zoom,dialog);
  pan();
  $('#full').addEventListener('click', () => {if (active) show(active,cut);});
  $('#leave').addEventListener('click', () => dialog.close());
  $('#fit').addEventListener('click', e => {
    const b=e.currentTarget;
    $('#preview').value=b.getAttribute('aria-pressed') === 'true'?'native':'fit';
    resizeDialog(true);
  });
  $('#preview').addEventListener('change',()=>resizeDialog(true));
  new ResizeObserver(fit).observe($('#stage'));
  window.addEventListener('resize',()=>resizeDialog(false));
  window.addEventListener('hashchange',init);
  init();
})();
