'use strict';
(()=>{
  const $=s=>document.querySelector(s);
  function node(tag,cls='',text='') {
    const n=document.createElement(tag);
    if(cls) n.className=cls;
    if(text) n.textContent=text;
    return n;
  }
  function link(label,url) {
    const a=node('a','',label);
    a.setAttribute('href',url);
    return a;
  }
  function button(label,fn,cls='') {
    const b=node('button',cls,label);
    b.type='button';
    b.addEventListener('click',fn);
    return b;
  }
  function markSamples(art,site) {
    const ns='http://www.w3.org/2000/svg';
    for (const link of art.querySelectorAll('a')) {
      const [w,h,d]=link.closest('.receivers')?site.other:[...site.size,site.d];
      const svg=document.createElementNS(ns,'svg');
      svg.setAttribute('viewBox','0 0 '+w+' '+h);
      svg.setAttribute('aria-hidden','true');
      for (const layer of ['outline','marks']) {
        const g=document.createElementNS(ns,'g');
        g.setAttribute('class',layer);
        if(d){
          const line=document.createElementNS(ns,'path');
          line.setAttribute('d',d);
          g.append(line);
        }
        for(const [x,y,r] of site.circles||[]) {
          const circle=document.createElementNS(ns,'circle');
          circle.setAttribute('cx',x);
          circle.setAttribute('cy',y);
          circle.setAttribute('r',r);
          g.append(circle);
        }
        svg.append(g);
      }
      link.append(svg);
    }
  }
  function picture(path,alt) {
    const a=link('','../'+path);
    a.target='_blank';
    a.rel='noopener';
    a.setAttribute('aria-label','Open full size. '+alt);
    const img=node('img');
    img.src='../'+path;
    img.alt=alt;
    a.append(img);
    return a;
  }
  function figure([caption,file,description],letter) {
    const fig=node('figure'),cap=node('figcaption');
    cap.append(node('b','',letter),document.createTextNode(caption));
    fig.append(cap,picture(file,description));
    return fig;
  }
  function table(o) {
    const t=node('table'),h=t.createTHead().insertRow();
    const c=t.createCaption();
    c.textContent='Measurements for '+o.subject;
    c.className='sr';
    for (const [i,v] of ['Reading','A','B'].entries()) {
      const col=node('th','',v);
      col.scope='col';
      if(i)col.setAttribute('aria-label',[o.above[0],o.below[0]][i-1]);
      h.append(col);
    }
    const b=t.createTBody();
    for(const [text,x,y] of o.readings) {
      const row=b.insertRow(), label=node('th','',text);
      label.scope='row';
      row.append(label,node('td','',x),node('td','',y));
    }
    return t;
  }

  const modal=$('#plateOverlay'),reveal=$('#reveal'),comparison=$('#comparison');
  function show(v) {
    reveal.value=v;
    reveal.setAttribute('aria-valuetext',v+'% of A, '+(100-v)+'% of B');
    comparison.style.setProperty('--divide',v+'%');
  }
  function overlay(o) {
    $('#compareTitle').textContent=o.subject;
    for(const [letter,desc] of [['A',o.above],['B',o.below]]) {
      $('#image'+letter).src='../'+desc[1];
      $('#image'+letter).alt=desc[2];
      $('#only'+letter).textContent=letter+' · '+desc[0];
    }
    show(50);
    modal.showModal();
    reveal.focus({preventScroll:true});
  }
  reveal.addEventListener('input',()=>show(+reveal.value));
  $('#onlyA').addEventListener('click',()=>show(100));
  $('#onlyB').addEventListener('click',()=>show(0));
  $('#half').addEventListener('click',()=>show(50));
  $('#close').addEventListener('click',()=>modal.close());
  modal.addEventListener('click',e=>{if(e.target===modal)modal.close();});
  $('#print').addEventListener('click',()=>window.print());

  const pages=observations.map((o,i)=>{
    const seq=String(i+1).padStart(2,'0');
    const entry=link('','#'+o.key);
    entry.append(node('span','num',seq),node('span','',o.name));
    $('#topics').append(entry);
    const page=node('article',o.portrait?'portrait':'landscape');
    const lead=node('div','lead');
    const title=node('h2','',o.title);
    title.id='subject-'+o.key;
    page.setAttribute('aria-labelledby',title.id);
    lead.append(node('div','eyebrow','T'+(i+1)+'   /   '+o.subject),title,node('p','finding',o.finding));
    const art=node('section','art');
    art.setAttribute('aria-label','Matched views');
    const pair=node('div','pair');
    pair.append(figure(o.above,'A'),figure(o.below,'B'));
    art.append(pair);
    if(o.secondary) {
      const receivers=node('div','receivers');
      for(const row of o.secondary) receivers.append(picture(...row));
      art.append(node('p','receiverTitle','Receiver under A and B'),receivers);
    }
    const caption=node('div','caption');
    const marks=sites[o.key];
    markSamples(art,marks);
    const cue=node('p','cue',o.cue),actions=node('div','actions');
    cue.setAttribute('aria-live','polite');
    const toggle=button('Mark samples',()=>{
      const active=art.classList.toggle('marked');
      toggle.setAttribute('aria-pressed',String(active));
      toggle.textContent=active?'Hide marks':'Mark samples';
      cue.textContent=active?marks.caption:o.cue;
    },'markToggle');
    toggle.setAttribute('aria-pressed','false');
    actions.append(toggle,button('Overlay A / B',()=>overlay(o),'overlay'));
    caption.append(cue,actions);
    art.append(caption);
    const facts=node('section','facts');
    facts.setAttribute('aria-label','Evidence and limits');
    facts.append(table(o),node('p','meta',o.scope+' · '+o.samples));
    const detail=node('details');
    detail.append(node('summary','','How we measured it'),node('p','',o.method));
    const refs=node('div','refs');
    refs.append(link('Study notes',o.record),link('Analysis',o.evidence),
      link('Replay guide','AGENT-GUIDE.md#'+o.recipe));
    detail.append(refs);
    const limit=node('p','limit');
    limit.append(node('strong','','Limit  '),document.createTextNode(o.limit));
    facts.append(limit,detail);
    const follow=node('section','follow');
    follow.append(node('h3','','Next comparison'),node('p','',o.next));
    const next=observations[(i+1)%observations.length];
    const advance=link(i===observations.length-1?'Back to mist ↑':next.name+' →','#'+next.key);
    advance.addEventListener('click',()=>window.scrollTo(0,0));
    follow.append(advance);
    page.append(lead,art,facts,follow);
    $('main').append(page);
    return {entry,page};
  });
  function select() {
    const i=Math.max(0,observations.findIndex(o=>location.hash==='#'+o.key));
    if(modal.open)modal.close();
    pages.forEach(({page,entry},k)=>{
      page.hidden=k!==i;
      if(k===i)entry.setAttribute('aria-current','page');
      else entry.removeAttribute('aria-current');
    });
    $('#announcer').textContent=observations[i].title;
    for(const a of document.querySelectorAll('#experiment,a[data-mx-to="harbourBook"]')){
      a.hash='study='+observations[i].key;
    }
    document.title=observations[i].name+' · Light at the Tide Gate';
  }
  window.addEventListener('hashchange',select);
  select();
})();
