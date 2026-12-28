/* Compare captured plates. Optical models below the picture never recolour a plate. */
(() => {
  'use strict';
  const $ = sel=>document.querySelector(sel);
  const el = (tag, cls, ...children)=>{
    const node=document.createElement(tag);
    if (cls) node.className=cls;
    node.append(...children);
    return node;
  };
  const button = (label, action)=>{
    const b=el('button','',label);
    b.type='button';
    b.onclick=action;
    return b;
  };
  const mark = (node,on)=>node.setAttribute('aria-pressed',String(on));
  const link = (href,label,cls='')=>{
    const a=el('a',cls,label);
    a.href=href;
    return a;
  };
  const icon = name=>{
    const ns='http://www.w3.org/2000/svg';
    const svg=document.createElementNS(ns,'svg'), use=document.createElementNS(ns,'use');
    svg.setAttribute('aria-hidden','true');
    use.setAttribute('href','#'+name);
    svg.append(use);
    return svg;
  };
  const {sections,studies,references,future,cases}=BenchGuide;
  const gate=k=>'../../scenes/tide_gate/index.html#'+cases[k].hash;
  const {frames,device,size,seed,version}=BenchEvidence;
  const {bench}=DesignConcepts;
  const ids = Object.keys(studies);
  const portable = !!globalThis.PortablePlates;
  const source = k=>globalThis.PortablePlates?.[k]||'plates/'+k+'.webp';
  const sequence = id=>String(ids.indexOf(id)+1).padStart(2,'0');
  const route = id=>'#study='+id;
  const title = id=>bench[id][0];
  const jump=$('#jump'), field=$('#field'), cut=$('#cut');
  const modes=[...document.querySelectorAll('#modes button')];
  let viewing, extra, inspect=false, meter=false, ticket=0, mode='split', point=null;
  const at = delta=>ids[(ids.indexOf(viewing)+ids.length+delta)%ids.length];

  function outbound(k) {
    const {url,title}=references[k];
    const a=link(url,title);
    a.target='_blank';
    a.rel='noopener noreferrer';
    a.append(icon('open'));
    return a;
  }

  function table(heads,rows) {
    const t=el('table'), body=el('tbody');
    t.append(el('thead','',el('tr','',...heads.map(key=>{
      const th=el('th','',key);
      th.scope='col';
      return th;
    }))),body);
    for(const cells of rows) body.append(el('tr','',...cells.map(c=>el('td','',c))));
    return t;
  }

  function contents() {
    jump.add(new Option('Study table','#view=table'));
    for (const [section,{title:name}] of Object.entries(sections)) {
      const topics=ids.filter(id=>studies[id].section===section);
      const group=el('optgroup');
      group.label=name;
      $('#chapters').append(el('h2','',name));
      const rows=topics.map(id=>{
        const entry=studies[id];
        const a=link(route(id),title(id));
        a.prepend(el('span','',sequence(id)));
        $('#chapters').append(a);
        group.append(new Option(sequence(id)+'  '+title(id),route(id)));
        const item=link(route(id),title(id));
        const img=new Image();
        img.loading='lazy';
        img.alt='';
        img.src=source(bench[id][5]);
        item.prepend(img);
        item.append(el('span','tag',entry.kind));
        return [item,entry.change,entry.result];
      });
      jump.append(group);
      $('#catalogue').append(el('h2','',name),table(['Study','Variable','Observation'],rows));
      const open=future.filter(q=>studies[q.via].section===section);
      if (open.length) $('#questions').append(el('h2','',name));
      for (const q of open) {
        const nav=el('nav','',link(route(q.via),'Start with '+title(q.via),'related'),...q.refs.map(outbound));
        if(!portable && q.application)
          nav.append(link(gate(q.application),'Field test · '+cases[q.application].title,'related'));
        nav.setAttribute('aria-label',q.name);
        $('#questions').append(el('article','',
          el('div','',el('h3','',q.name),el('p','',q.question)),
          el('div','',el('p','',q.trial),nav)));
      }
    }
    jump.add(new Option('Open experiments','#view=next'));
    jump.onchange=()=>{location.hash=jump.value;};
    if (portable) {
      $('#home').href='#view=table';
      for(const id of ['book','library','methods','notes','concept','harbour','fieldcase']) {
        const a=$('#'+id);
        if (a) a.hidden=true;
      }
    }
  }

  function divide() {
    field.style.setProperty('--cut',cut.value+'%');
    const [, ,left,right]=bench[viewing];
    cut.setAttribute('aria-valuetext',cut.value+'% '+left+', '+(100-cut.value)+'% '+right);
    $('.left').hidden=+cut.value<9;
    $('.right').hidden=+cut.value>91;
  }

  function lens() {
    const [u,v]=point||studies[viewing].focus;
    const gain=inspect ? 2.25 : 1;
    field.style.setProperty('--lens',gain);
    // Keep the chosen point on screen even when the target is close to an edge.
    const origin=x=>Math.min(1,Math.max(0,(gain*x-.5)/(gain-1)));
    field.style.setProperty('--focus',inspect ? [u,v].map(v=>100*origin(v)+'%').join(' ') : '50% 50%');
    $('#marks').hidden=!meter;
    mark($('#points'),meter);
    mark($('#zoom'),inspect);
    $('#zoom').title=inspect?'See the entire frame':'Enlarge the region of interest';
    $('#points').title=meter?'Hide the reading positions':'Mark reading positions';
    $('#regions').hidden=!meter;
    $('#regions').querySelectorAll('button').forEach(b=>mark(b,inspect && point===b.coords));
  }

  function meterLocations(points) {
    const region=$('#regions');
    region.replaceChildren(el('span','','Inspect a reading'));
    $('#marks').replaceChildren();
    for (const [i,[name,x,y]] of points.entries()) {
      const above = y>.815 || (y>.23 && i%2===1);
      const badge=el('span',above?'above':'',el('b','',String(i+1)));
      badge.style.left=100*x+'%';
      badge.style.top=100*y+'%';
      $('#marks').append(badge);
      const b=button((i+1)+' · '+name,()=>{
        if (point===b.coords && inspect) {
          inspect=false;
          point=null;
        } else {
          point=b.coords;
          inspect=true;
        }
        lens();
      });
      b.coords=[x,y];
      region.append(b);
    }
  }

  async function show(next='split',variant) {
    if (!viewing) return;
    const id=viewing, entry=studies[id], current=++ticket;
    const [label,subject,left,right,a,b]=bench[id];
    mode=next;
    extra=variant;
    modes.forEach(b=>mark(b,b.dataset.mode===mode));
    $('#other').querySelectorAll('button').forEach(b=>mark(b,b.dataset.frame===extra));
    field.dataset.mode=mode;
    $('#hint').hidden=mode!=='split';
    $('#look').textContent=extra ? entry.extra.find(x=>x[0]===variant)[1]+' · '+entry.watch : entry.watch;
    field.setAttribute('aria-busy','true');
    $('#problem').hidden=true;
    async function setImage(parent,frame,caption) {
      const box=$('#'+parent);
      let img=box.firstElementChild;
      if (!img || img.dataset.frame!==frame) {
        img=new Image();
        img.dataset.frame=frame;
        img.src=source(frame);
        img.draggable=false;
        box.replaceChildren(img);
      }
      img.alt=subject+' · '+caption+'. '+label+'.';
      await img.decode();
    }
    try {
      await Promise.all([setImage('a',variant||a,variant?entry.extra.find(x=>x[0]===variant)[1]:left),
                         setImage('b',b,right)]);
    } catch {
      if(current===ticket) $('#problem').hidden=false;
    } finally {
      if(current===ticket) field.setAttribute('aria-busy','false');
    }
  }

  function plot(id) {
    const host=$('#plot');
    const clock=id==='afterglow';
    const use={absorption:'window',water:'water',extinction:'sink'}[id];
    host.hidden=!clock&&!use;
    host.replaceChildren();
    if (host.hidden) return;
    const options=[
      ['window','Standard window glass'],['lowiron','Low-iron glass'],
      ['opal','Globe tint'],['water','Pure water'],['sink','Neutral extinction']
    ];
    const materials=el('select');
    materials.setAttribute('aria-label','Material in the path model');
    options.forEach(([key,name])=>materials.add(new Option(name,key)));
    if (!clock) materials.value=use;
    const heading=el('div','control-title',el('h2','',clock?'A decay clock':'How much direct light gets through?'));
    if (!clock) heading.append(materials);
    const range=el('input');
    range.type='range';
    range.id='travel';
    const selection=el('output');
    selection.htmlFor.add(range.id);
    const label=el('label','',clock?'Time since switch-off':'Distance in the medium');
    label.htmlFor=range.id;
    const stops=el('div','stops'), bars=el('div','signals'), note=el('p','note');
    host.append(el('p','eyebrow','Calculated model'),heading,el('div','chart-layout',
      el('div','scale',el('div','length-row',label,selection),range,stops),bars),note);
    function setup() {
      const key=materials.value;
      const p=clock ? {} : frames[key].parameters;
      const mm=['window','lowiron','opal'].includes(key);
      const unit=clock?' s':mm?' mm':' m';
      const factor=mm ? .001 : 1;
      const paths=clock?[0,4,8,12,24]:[0,...p.pathMm.map(v=>mm?v:v/1000)];
      const list=clock?['Stored']:p.nm?p.nm.map(n=>n+' nm'):key==='sink'?['Direct']:['Red','Green','Blue'];
      const scale=clock?frames.release.parameters.response[2]:1;
      range.min=0;
      range.max=clock?28:key==='water'?12:key==='sink'?2:key==='opal'?40:80;
      range.step=clock ? .1 : mm ? 1 : key==='water' ? .05 : .01;
      range.value=clock?12:paths[2];
      const readings=list.map((name,i)=>{
        const signal=el('b'),out=el('output');
        out.htmlFor.add(range.id);
        if (list.length>1) signal.style.background=['#f69d89','#96dbad','#93bdfb'][i];
        const row=el('div','signal-row',name,el('span','track',signal),out);
        return {signal,out,row};
      });
      bars.replaceChildren(...readings.map(o=>o.row));
      const format=x=>String(Number((+x).toFixed(2)))+unit;
      stops.replaceChildren(...paths.map(v=>button(format(v),()=>{range.value=v;update();})));
      function update() {
        const x=+range.value;
        selection.value=format(x);
        range.setAttribute('aria-valuetext',format(x));
        [...stops.children].forEach((b,i)=>mark(b,Math.abs(x-paths[i])<1e-6));
        readings.forEach(({signal,out},i)=>{
          const fraction=clock ? 2**(-x/4) : Math.exp(-p.coefficient[i]*x*factor);
          signal.style.width=100*fraction+'%';
          out.value=clock?(scale*fraction).toFixed(3):BenchMeters.pct(fraction);
        });
      }
      note.textContent=clock?
        'The programmed source starts at '+scale.toFixed(1)+' units and halves every four seconds. The two renders above stay at 0 and 12 seconds.':
        'Direct fraction = exp(−aL). The coefficient'+(list.length>1?'s are ':' is ')+
        p.coefficient.slice(0,list.length).map(n=>Number(n.toPrecision(4))).join(', ')+
        ' m⁻¹. This model leaves out surface reflections and light scattered back into the view. The plates above stay fixed.';
      range.oninput=update;
      update();
    }
    materials.onchange=setup;
    setup();
  }

  function loadStudy(id) {
    const [, ,left,right,a,b]=bench[id], entry=studies[id];
    const sample=BenchMeters.read(id);
    const section=sections[entry.section];
    $('#number').textContent=sequence(id)+' / '+section.title;
    $('#status').textContent=entry.kind;
    $('#heading').textContent=entry.title;
    $('#lead').textContent=entry.summary;
    for (const [index,letter,caption] of [[0,'A',left],[2,'B',right]]) {
      const prefix=el('b','',letter);
      prefix.setAttribute('aria-hidden','true');
      modes[index].replaceChildren(prefix,caption);
    }
    const other=$('#other');
    other.replaceChildren();
    if (entry.extra?.length) {
      other.append(el('span','','Also inspect'));
      for (const [tag,caption] of entry.extra) {
        const option=button(caption,()=>show('extra',tag));
        option.dataset.frame=tag;
        other.append(option);
      }
    }
    $('#result').textContent=entry.result;
    $('#change').textContent=entry.change;
    $('#held').textContent=entry.held;
    $('#units').textContent=sample.unit;
    $('#meter').replaceChildren(table(sample.heads,sample.rows));
    $('#basis').textContent=sample.note;
    $('#method').textContent=sample.method;
    $('#protocol').open=false;
    const source=frames[a];
    $('#tech').textContent='Blender '+version+' · Cycles on '+device.device+' with '+device.backend+
      '. The source is '+size.join(' × ')+' at '+source.samples+' samples per pixel and seed '+seed+
      '. Exposure '+source.exposure+' EV. The displayed plates use denoising and AgX with medium high contrast.';
    $('#limit').textContent=entry.limit;
    $('#proposal').textContent=entry.next;
    $('#refs').replaceChildren(...entry.refs.map(key=>
      el('div','',outbound(key),el('p','',references[key].note))));
    if (!portable) {
      $('#notes').href=section.file;
      const holder=$('#fieldcase').parentElement;
      const original=$('#fieldcase');
      original.href=gate(entry.field);
      original.textContent=cases[entry.field].title;
      original.title=cases[entry.field].note;
      const links=entry.cases.slice(1).map(key=>{
        const anchor=link(gate(key),cases[key].title,'more');
        anchor.title=cases[key].note;
        return anchor;
      });
      holder.replaceChildren(el('span','eyebrow','At the Tide Gate'),original,...links);
      $('#concept').href='../index.html#concept='+id+'&collection=transport';
    }
    $('#connect').replaceChildren(el('span','eyebrow','Related'),
      ...entry.links.map(k=>link(route(k),title(k))));
    for (const [num,key] of [[-1,'previous'],[1,'next']]) {
      const node=$('#'+key);
      node.href=route(at(num));
      node.title=title(at(num));
      node.setAttribute('aria-label',(num<0?'Previous study, ':'Next study, ')+title(at(num)));
    }
    const go=$('#continuation');
    go.href=route(at(1));
    go.replaceChildren(title(at(1)),icon('arrow'));
    $('#cut').value=['emission','bloom'].includes(id)?'39':'50';
    inspect=meter=false;
    point=null;
    meterLocations(sample.points);
    lens();
    divide();
    plot(id);
    show();
  }

  function render(focus=false) {
    const query=new URLSearchParams(location.hash.slice(1));
    const view=query.get('view');
    const page=view==='table'?'table':view==='next'?'future':'active';
    const id=query.get('study');
    viewing=page==='active'?(ids.includes(id)?id:'emission'):null;
    const hash=viewing?route(viewing):'#view='+view;
    jump.value=hash;
    for (const item of ['table','future','active']) $('#'+item).hidden=item!==page;
    document.querySelectorAll('.contents a, #all').forEach(node=>{
      if(node.hash===hash) node.setAttribute('aria-current','page');
      else node.removeAttribute('aria-current');
    });
    if (viewing) loadStudy(viewing);
    const heading=$('#'+page+' h1');
    $('#workspace').setAttribute('aria-labelledby',heading.id);
    document.title=heading.textContent+' · Materials Explorer';
    $('.layout').hidden=false;
    if (focus) {
      window.scrollTo({top:0,behavior:'instant'});
      heading.focus({preventScroll:true});
    }
  }

  contents();
  cut.oninput=divide;
  modes.forEach(b=>b.onclick=()=>show(b.dataset.mode));
  $('#points').onclick=()=>{meter=!meter;lens();};
  $('#zoom').onclick=()=>{inspect=!inspect;point=null;lens();};
  window.addEventListener('keydown',event=>{
    if (!viewing || event.isComposing || event.altKey || event.ctrlKey || event.metaKey ||
        event.target.closest('input,select,textarea,[contenteditable=true]')) return;
    const next={a:'a',c:'split',b:'b'}[event.key.toLowerCase()];
    if (next) {
      event.preventDefault();
      show(next);
    }
  });
  window.addEventListener('hashchange',()=>render(true));
  render();
})();
