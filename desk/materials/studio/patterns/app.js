(() => {
  'use strict';
  const K=window.Nocturne, {axes}=K.catalog, $=id=>document.getElementById(id);
  const icon=id=>'<svg aria-hidden="true"><use href="#i-'+id+'"/></svg>';
  const svgNames=['surface','light','detail','style'];
  const label=(k,v)=>K.option(k,v).label;
  const summary=spec=>K.keys.map(k=>label(k,spec.values[k])).join(' · ');
  const rowId=k=>'property-'+K.keys.indexOf(k);
  let current=K.create(), pinned=null, primary=K.keys[0], secondary='';
  const past=[],future=[];
  function button(id,act){$(id).addEventListener('click',act)}
  function showMessage(s){$('status').textContent=s}
  function replace(next,announce=true){
    if (JSON.stringify(next)===JSON.stringify(current))return;
    past.push(current);
    if(past.length>150)past.shift();
    future.length=0;
    current=next;
    draw();
    if(announce)showMessage(summary(current));
  }
  function history(from,to){
    if(!from.length)return;
    to.push(current);current=from.pop();draw();showMessage(summary(current));
  }
  button('undo',()=>history(past,future));
  button('redo',()=>history(future,past));
  document.addEventListener('keydown',e=>{
    if($('panel').open||!(e.ctrlKey||e.metaKey))return;
    if(e.key.toLowerCase()==='z'){
      e.preventDefault();(e.shiftKey?$('redo'):$('undo')).click();
    }
  });
  function focusOn(key){
    primary=key;
    if(primary===secondary)secondary='';
    drawAxes();drawVariants();
  }
  function chooseOpenField(doc){
    if(doc.locks.includes(primary))primary=K.keys.find(k=>!doc.locks.includes(k))||primary;
  }
  function toggleLock(k){
    const was=current.locks.includes(k);
    replace(K.locks(current,was?current.locks.filter(v=>v!==k):current.locks.concat(k)),false);
    showMessage(axes[k].label+(was?' unlocked.':' locked.'));
  }
  function buildAxes(){
    $('axes').innerHTML=K.keys.map((k,i)=>'<div class="row"><button id="'+rowId(k)+'" class="prop">'+icon(svgNames[i])+
      '<span><small>'+axes[k].label+'</small><strong></strong></span></button><button class="lock icon"></button></div>').join('');
    for(const k of K.keys){
      const prop=$(rowId(k)),lock=prop.nextElementSibling;
      prop.addEventListener('click',()=>focusOn(k));
      lock.addEventListener('click',()=>toggleLock(k));
    }
  }
  function drawAxes(){
    for(const k of K.keys){
      const prop=$(rowId(k)),lock=prop.nextElementSibling;
      const held=current.locks.includes(k);
      prop.querySelector('strong').textContent=label(k,current.values[k]);
      prop.setAttribute('aria-pressed',String(primary===k));
      prop.parentElement.classList.toggle('active',primary===k);
      lock.innerHTML=icon(held?'lock':'open');
      lock.title=(held?'Unlock ':'Lock ')+axes[k].label.toLowerCase();
      lock.setAttribute('aria-label',lock.title);
      lock.setAttribute('aria-pressed',String(held));
    }
    $('lockcount').textContent=current.locks.length+' of '+K.keys.length+' locked';
    $('hint').textContent='Select a property to compare variants. Use the lock beside it to keep its value.';
  }
  function drawVariants(){
    const a=axes[primary], blocked=current.locks.includes(primary);
    const vary=K.keys.filter(k=>k!==primary&&!current.locks.includes(k));
    if(!vary.includes(secondary)||blocked)secondary='';
    $('variant-title').textContent=a.label;
    $('second').innerHTML='<option value="">None</option>'+vary.map(k=>'<option value="'+k+'">'+axes[k].title+'</option>').join('');
    $('second').value=secondary;
    $('second-label').hidden=blocked||!vary.length;
    const host=$('variants');
    host.textContent='';
    $('variant-caption').textContent=a.description;
    if(blocked){
      host.innerHTML='<div class="choice-lock"><span>'+label(primary,current.values[primary])+' is locked.</span><button>'+icon('open')+'Unlock</button></div>';
      host.querySelector('button').onclick=()=>{toggleLock(primary);$(rowId(primary)).focus()};
      return;
    }
    const grid=document.createElement('div'), columns=a.options.length;
    grid.className=secondary?'matrix':'samples';
    grid.style.setProperty('--cols',columns);
    grid.dataset.length=String(columns);
    const choices=K.sweep(current,secondary?[primary,secondary]:[primary]);
    const secondOptions=secondary?axes[secondary].options:[null];
    for(const row of secondOptions){
      if(row){
        const heading=document.createElement('h3');
        heading.textContent=axes[secondary].title+' · '+row.label;
        grid.append(heading);
      }
      for(const col of a.options){
        const choice=choices.find(doc=>doc.values[primary]===col.value&&(!row||doc.values[secondary]===row.value));
        const active=K.diff(current,choice).values.length===0;
        const {id,plate}=K.resolve(choice);
        const b=document.createElement('button');
        b.type='button'; b.className='sample'; b.dataset.plate=id;
        b.title=col.description||col.parts||col.label;
        b.setAttribute('aria-label',col.label+(row?' · '+row.label:''));
        b.setAttribute('aria-pressed',String(active));
        b.innerHTML='<img width="1120" height="560" alt="" src="'+plate+'"><span class="sample-cap"><span>'+col.label+'</span>'+icon('check')+'</span>';
        b.addEventListener('click',()=>{
          replace(choice);
          $('variants').querySelector('[data-plate="'+id+'"]')?.focus({preventScroll:true});
        });
        grid.append(b);
      }
    }
    host.append(grid);
  }
  $('second').addEventListener('change',e=>{secondary=e.target.value;drawVariants()});
  button('pin',()=>{
    pinned=pinned?null:current;
    $('split').value=50;drawComparison();
    showMessage(pinned?'Current preview pinned. Choose a variant and move the divider to compare.':'Comparison removed.');
  });
  $('split').addEventListener('input',()=>{$('overlay').style.setProperty('--split',$('split').value+'%')});
  function drawComparison(){
    const held=!!pinned;
    $('pin').setAttribute('aria-pressed',String(held));
    $('pin').querySelector('span').textContent=held?'Unpin':'Pin to compare';
    $('compare').hidden=$('overlay').hidden=!held;
    if(!held)return;
    $('baseline').src=K.resolve(pinned).plate;
    $('baseline').alt='Pinned dial · '+summary(pinned);
    $('overlay').style.setProperty('--split',$('split').value+'%');
    const changed=K.diff(pinned,current).values;
    $('changes').textContent=changed.length?changed.map(v=>axes[v.path].title+' · '+label(v.path,v.before)+' → '+label(v.path,v.after)).join('  /  '):'Choose a variant, then drag the divider.';
    const locked=changed.some(v=>current.locks.includes(v.path));
    $('restore').disabled=!changed.length||locked;
    $('restore').title=locked?'Unlock changed properties to restore.':'Restore pinned values and retain current locks.';
    if(locked)$('changes').textContent+=' · Unlock changed properties to restore.';
  }
  button('restore',()=>{
    if(!pinned)return;
    const restore=Object.fromEntries(K.diff(current,pinned).values.map(item=>[item.path,item.after]));
    replace(K.patch(current,restore));
  });
  $('image').onerror=()=>{$('missing').hidden=false};
  $('image').onload=()=>{$('missing').hidden=true};
  function draw(){
    const resolved=K.resolve(current);
    // Keep an edited dial reopenable after a detour through another study.
    if(past.length || future.length) window.history.replaceState(null,'',resolved.href);
    $('undo').disabled=!past.length;
    $('redo').disabled=!future.length;
    if($('image').getAttribute('src')!==resolved.plate)$('image').src=resolved.plate;
    $('image').alt='Volume dial at 65% · '+summary(current);
    drawAxes();drawVariants();drawComparison();
  }
  const dialog=$('panel');
  function openPanel(kind,title,body){
    dialog.dataset.kind=kind;
    $('panelTitle').textContent=title;
    $('body').innerHTML=body;
    dialog.showModal();
    dialog.scrollTop=0;
  }
  button('dismiss',()=>dialog.close());
  dialog.addEventListener('click',e=>{
    if(e.target!==dialog)return;
    const b=dialog.getBoundingClientRect();
    if(e.clientX<b.left||e.clientY<b.top||e.clientX>b.right||e.clientY>b.bottom)dialog.close();
  });
  button('expand',()=>openPanel('large','Volume dial · 65%','<img class="enlarged" src="'+K.resolve(current).plate+'" alt="'+summary(current)+'"><p style="margin-top:12px">'+summary(current)+'</p>'));
  button('inspect',()=>{
    const r=K.resolve(current);
    const modes={input:'Editable',derived:'Derived',fixed:'Fixed',unsupported:'Outside scope'};
    let html='<p>The 13 design dimensions describe this model. Four are editable. A derived property follows the input linked to it.</p>';
    for(const group of new Set(r.properties.map(p=>p.group))){
      html+='<h3>'+group+'</h3><dl>';
      for(const p of r.properties.filter(p=>p.group===group)){
        const key=p.path;
        const term=key?'<button class="jump" data-focus="'+key+'" title="Inspect '+axes[key].label.toLowerCase()+'">'+p.title+'</button>':p.title;
        html+='<div><dt>'+term+'</dt><dd>'+p.text+(key?' <span class="code"> · '+key+'</span>':'')+'</dd><dd class="tag">'+modes[p.mode]+'</dd></div>';
      }
      html+='</dl>';
    }
    html+='<p><a href="catalog.json">Machine-readable catalog</a> &nbsp;·&nbsp; <a href="schema.json">Input schema</a></p>';
    openPanel('model','Design model',html);
    document.querySelectorAll('[data-focus]').forEach(btn=>btn.onclick=()=>{
      dialog.close();const k=btn.dataset.focus;focusOn(k);$(rowId(k)).focus();
    });
  });
  button('shelf',()=>{
    const all=window.referenceShelf;
    openPanel('refs','Instrument recipes','<p>Browse seven wrist cuff studies. Your volume dial stays unchanged.</p>'+
      '<div class="grouped">'+all.map(t=>'<button aria-label="'+t.title+'"><img alt="" src="'+t.file+'"></button>').join('')+'</div>'+
      '<img id="source" alt=""><h3 id="refTitle"></h3><p id="observation"></p><p id="tags"></p>'+
      '<p><a id="compareRecipe" target="_blank" rel="noopener">Compare in the recipe shelf ↗</a></p>');
    const items=[...document.querySelectorAll('.grouped button')];
    function show(i){
      const ref=all[i];
      items.forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)));
      $('compareRecipe').href='../library/references.html?reference='+encodeURIComponent(ref.id);
      $('source').src=ref.file;
      $('source').alt=ref.title;
      $('refTitle').textContent=ref.title;
      $('observation').textContent=ref.caption;
      $('tags').textContent=ref.facets.map(id=>K.catalog.facets.find(f=>f.id===id).title).join(' · ');
    }
    items.forEach((b,i)=>b.onclick=()=>show(i));show(6);
  });
  function parsed(){
    const doc=K.canonical(K.parse($('json').value));
    return doc;
  }
  function errorMessage(e){$('feedback').textContent=e.issue?e.issue.path+' · '+e.message+(e.issue.allowed?' Options include '+e.issue.allowed.join(', ')+'.':''):'Invalid JSON. Check the names, commas and quotation marks.'}
  function invoke(fn){try{fn(parsed())}catch(e){errorMessage(e)}}
  button('spec',()=>{
    openPanel('spec','Specification','<p>Edit or load a complete specification. Apply commits the values and locks together.</p>'+
      '<textarea id="json" aria-label="JSON specification" spellcheck="false" autocapitalize="off"></textarea>'+
      '<p id="feedback" role="status"></p><div class="actions"><input id="loadfile" type="file" accept=".json,application/json" hidden>'+
      '<button id="import">Load file</button><button id="copy">Copy JSON</button><button id="save">Download</button><button id="apply" class="accent">Apply</button></div>'+
      '<p style="margin-top:16px"><a href="schema.json">Schema</a> &nbsp;·&nbsp; <a href="catalog.json">Allowed values</a> &nbsp;·&nbsp; <a href="README.md">CLI guide</a></p>');
    $('json').value=JSON.stringify(current,null,2);
    $('feedback').textContent=K.resolve(current).plate;
    $('json').oninput=()=>invoke(doc=>{$('feedback').textContent=K.resolve(doc).plate});
    button('import',()=>$('loadfile').click());
    $('loadfile').onchange=async e=>{
      const f=e.target.files[0];if(!f)return;
      const area=$('json');
      try{
        const data=await f.text();
        if(area!==$('json'))return;
        area.value=data;
        area.oninput();
      }catch{$('feedback').textContent='Could not read the file.'}
      e.target.value='';
    };
    button('apply',()=>invoke(doc=>{
      for(const k of current.locks)if(doc.values[k]!==current.values[k]){
        $('feedback').textContent='Unlock '+axes[k].label.toLowerCase()+' before changing its value.';return;
      }
      dialog.close();
      if(JSON.stringify(current)!==JSON.stringify(doc)){chooseOpenField(doc);replace(doc)}
    }));
    button('copy',()=>invoke(async doc=>{
      const feedback=$('feedback'),area=$('json');
      try{await navigator.clipboard.writeText(JSON.stringify(doc,null,2));feedback.textContent='Copied.'}
      catch{area.select();feedback.textContent='Use your copy shortcut to copy the selection.'}
    }));
    button('save',()=>invoke(doc=>{
      const link=document.createElement('a');
      link.href=URL.createObjectURL(new Blob([JSON.stringify(doc,null,2)+'\n'],{type:'application/json'}));
      link.download=K.resolve(doc).id+'.json';
      link.hidden=true;
      dialog.append(link);
      link.click();
      link.remove();
      setTimeout(()=>URL.revokeObjectURL(link.href),30000);
    }));
  });
  function start(){
    if(location.hash){
      try {current=K.fromHash(location.hash)}
      catch(e){
        const bad=document.createElement('p');
        bad.setAttribute('role','alert');
        bad.textContent='Cannot open this specification. '+e.message;
        const home=document.createElement('a');
        home.href='index.html';home.textContent='Open the default dial';
        document.querySelector('main').replaceChildren(bad,home);
        document.querySelector('nav.mx-tools').hidden=true;
        return;
      }
    }
    chooseOpenField(current);buildAxes();draw();
    window.addEventListener('hashchange',()=>location.reload());
  }
  start();
})();
