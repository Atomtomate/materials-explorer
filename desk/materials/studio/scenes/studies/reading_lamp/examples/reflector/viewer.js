(function(){
  'use strict';
  if(!globalThis.lampHead){
    document.documentElement.classList.add('no-comparison');
    return;
  }
  const $=id=>document.getElementById(id);
  const el=(name,value)=>Object.assign(document.createElement(name),value);
  const photo=document.querySelector('.photo');
  const film=document.querySelector('.film');
  const tag=document.querySelectorAll('.tags span');
  const {tests,views,time,diagrams,selected,poses}=globalThis.lampHead;
  const {lampCuts,lampRays,lampRaysPlot,lampDrawing,lampBeam}=globalThis;
  const url=stem=>(stem.endsWith('-revised')?'../../evidence/fitting/':'evidence/')+stem+'.webp';
  const readHash=()=>new URLSearchParams(location.hash.slice(1));
  const code=(group,val)=>group.querySelector('button[value="'+val+'"]');
  const press=(id,val)=>{
    for(const b of $(id).querySelectorAll('button'))b.setAttribute('aria-pressed',String(String(val)===b.value));
  };
  const group=(id,fn)=>$(id).addEventListener('click',e=>{
    const button=e.target.closest('button');
    if(button&&!button.disabled)fn(button.value,button);
  });
  const image=async(stem,alt)=>{
    const im=el('img',{src:url(stem),alt,draggable:false,decoding:'async'});
    await im.decode();
    return im;
  };
  const fill=(out,text)=>{$(out).textContent=text;};
  const hide=(id,on)=>{$(id).hidden=on;};
  const activeStage=(t,want)=>t.records.some(p=>p.stage===want)?want:t.records[0].stage;
  let compare,record,share,focus='all',die='new',ring=19,trace='plain';
  let pose='atlas',power='night',assembly='new',side='right',loading=0,zooming=0,changing=0;

  function write(){
    const hash=new URLSearchParams({test:compare.id,time:record.stage,view:record.view,cut:share});
    // Keep file:// drive roots and the inventory's return query intact.
    if(location.hash!=='#'+hash)history.replaceState(null,'','#'+hash);
  }

  function divide(value,update=true){
    share=Math.min(100,Math.max(0,Math.round(Number(value))));
    const [a,b]=compare.labels;
    const frame=$('frame'),control=$('cut');
    control.value=share;
    control.setAttribute('aria-label','Compare '+a+' at left and '+b+' at right');
    control.setAttribute('aria-valuetext',share+'% '+a+', '+(100-share)+'% '+b);
    frame.style.setProperty('--share',share+'%');
    frame.dataset.limit=share===0||share===100;
    tag[0].hidden=share<21;tag[1].hidden=share>79;
    press('side',share===0||share===100?share:50);
    if(update)write();
  }

  function descriptions(){
    const {stage,view,samples}=record;
    const {question,caption,cue,metrics,notes,labels}={...compare,...compare.views?.[view]};
    const at=v=>typeof v==='string'?v:v[stage];
    fill('question',question);
    fill('result',at(caption));
    fill('cue',at(cue));
    $('notes').href='INVESTIGATION.md#'+notes;
    $('readout').replaceChildren(...(Array.isArray(metrics)?metrics:metrics[stage]).map(([a,b])=>{
      const row=el('div');
      row.append(el('dt',{textContent:a}),el('dd',{textContent:b}));
      return row;
    }));
    const [,w,h,scale,crop]=views[view];
    const gate=scale?scale+'× room':view==='beam'?'From above':'Under-view';
    fill('setup',[time[stage],gate,w+' × '+h+' px'+(crop?' detail':''),samples+'\u00a0samples'].join('   /   '));
    tag[0].textContent=labels[0];tag[1].textContent=labels[1];
    code($('side'),'0').setAttribute('aria-label','Show '+labels[1]+' only');
    code($('side'),'100').setAttribute('aria-label','Show '+labels[0]+' only');
  }

  async function display(){
    const id=++loading;
    const {stage,view,left,right}=record;
    const [,w,h,,crop]=views[view];
    const [x,y,W,H]=crop||[0,0,w,h];
    const frame=$('frame');
    frame.setAttribute('aria-busy','true');
    fill('message','');
    frame.style.aspectRatio=W+'/'+H;
    const limit=Math.round(76*W/H)+'svh';
    frame.style.maxWidth=view==='beam'?'min('+W+'px, '+limit+')':limit;
    frame.style.marginInline='auto';
    descriptions();
    $('enlarge').disabled=true;
    try{
      const names=[left,right];
      const images=await Promise.all(names.map((s,i)=>image(s,compare.labels[i]+' · '+compare.title+' · '+time[stage])));
      if(id!==loading)return;
      const plates=images.map((im,i)=>{
        if(im.naturalWidth!==w||im.naturalHeight!==h)throw Error('Plate size');
        Object.assign(im.style,{width:100*w/W+'%',left:-100*x/W+'%',top:-100*y/H+'%'});
        const wrap=el('div',{className:i?'full':'half'});
        wrap.append(im);
        return wrap;
      });
      photo.replaceChildren(plates[1],plates[0]);
      $('enlarge').disabled=false;
    }catch(error){
      if(id!==loading)return;
      photo.replaceChildren();
      fill('message','The two local plates could not be matched. Check the evidence folder and reopen this comparison.');
    }finally{
      if(id===loading)frame.setAttribute('aria-busy','false');
    }
  }

  function choose(test,when,gate,cut=null,update=true){
    compare=tests.find(t=>t.id===test)||tests[0];
    const chooseTrace=({mesh:'dense',maps:'dense',depth:'dense',ribs:'reed',die:'plain',sweep:'plain',smooth:'plain',blank:'plain'})[compare.id];
    if(chooseTrace&&chooseTrace!==trace){trace=chooseTrace;plot();}
    const stage=activeStage(compare,when);
    const active=compare.records.filter(r=>r.stage===stage);
    record=active.find(p=>p.view===gate)||active[0];
    $('test').value=compare.id;
    const available=new Set(compare.records.filter(p=>p.view===record.view).map(p=>p.stage));
    for(const button of $('time').querySelectorAll('button')){
      button.disabled=!available.has(button.value);
      button.title=button.disabled?'No saved view at this hour':time[button.value];
    }
    press('time',stage);
    const controls=$('view');
    const keepFocus=controls.contains(document.activeElement);
    const cameras=Object.keys(views).filter(view=>active.some(p=>p.view===view));
    controls.replaceChildren(...cameras.map(view=>{
      const b=el('button',{type:'button',value:view,textContent:views[view][0]});
      b.title=({part:'Spun shoulder',whole:'Entire lamp',flare:'Window on the shoulder',bulb:'Glass and socket',
        beam:'The dome above the atlas at midnight',under:'Diagnostic from below at dawn',reading:'Uncropped room'})[view];
      b.setAttribute('aria-label',b.textContent+' · '+b.title);
      return b;
    }));
    press('view',record.view);
    if(keepFocus)code(controls,record.view).focus({preventScroll:true});
    const fallback=record.view==='reading'?88:record.view==='bulb'?78:compare.cut??42;
    divide(cut!==null&&/^\d{1,3}$/.test(String(cut))?cut:fallback,false);
    if(update)write();
    display();
  }
  function restore(){
    const q=readHash();
    choose(q.get('test'),q.get('time'),q.get('view'),q.get('cut'),false);
  }

  function size(reset=true){
    const value=$('size').value;
    const image=$('zoom');
    film.classList.toggle('fit',value==='fit');
    image.style.width=value==='native'?image.naturalWidth+'px':value==='fit'?'':value+'px';
    if(reset){
      const [,w,h,,crop]=views[record.view];
      const cx=crop?(crop[0]+crop[2]*.5)/w:.5,cy=crop?(crop[1]+crop[3]*.5)/h:.5;
      film.scrollLeft=image.clientWidth*cx-film.clientWidth/2;
      film.scrollTop=image.clientHeight*cy-film.clientHeight/2;
    }
  }

  async function zoom(which,reset=false){
    const request=++zooming;
    const stem=record[which];
    const title=compare.labels[which==='left'?0:1]+' · '+time[record.stage];
    side=which;
    press('zoom-side',which);
    film.setAttribute('aria-busy','true');
    const old=[film.scrollLeft,film.scrollTop];
    try{
      const im=await image(stem,title);
      if(request!==zooming)return;
      im.id='zoom';
      film.replaceChildren(im);
      $('native').href=im.src;
      fill('title',title);
      size(reset);
      if(!reset)film.scrollTo(...old);
    }catch(error){
      if(request===zooming)fill('title','Could not open this local plate.');
    }finally{
      if(request===zooming)film.setAttribute('aria-busy','false');
    }
  }

  function section(){
    const [heading,text]=diagrams[die][focus];
    press('focus',focus);press('die',die);
    fill('measure',heading);fill('construction',text);
    const [, ,width]=lampDrawing.views[focus];
    fill('ruler',width+' mm wide');
    $('diagram').innerHTML=lampDrawing.render(lampCuts[die],focus);
  }

  const narrow=matchMedia('(max-width: 620px)');
  function plot(){
    const {svg,counts:[first,next],samples}=lampRaysPlot(lampRays,trace,ring,narrow.matches);
    const snapshots=({dense:'dense',plain:'plain',reed:'flute'})[trace];
    const available=tests.some(t=>t.records.some(r=>r.right==='dawn-part-'+snapshots));
    hide('incidence',!available);hide('hit-count',!available);
    if(available)globalThis.showPanelHits(trace,ring);
    press('ring',ring);press('trace',trace);
    $('chart').innerHTML=svg;
    fill('azimuth',ring+' mm · '+samples.join(' / ')+' samples');
    fill('turns',first+' → '+next+' reversals');
    fill('treatment',code($('trace'),trace).textContent);
    const result={
      dense:'The paths almost coincide. Extra faces refine the existing ribs and keep the way they redirect the window.',
      plain:'The window now moves in one direction across this part of the bell. The small variations in the spinning leave the sweep intact.',
      reed:'Narrow ribs turn the reflection more abruptly over a shorter distance. The count alone cannot tell us how wide each streak looks.'
    };
    fill('reversals',ring===7.5?'Near the foot of the bell, the ribs are shallow. All four versions give a continuous sweep at this height.':result[trace]);
  }

  async function beam(){
    const request=++changing;
    if(pose!=='atlas')assembly='new';
    const old=assembly==='fitting';
    code($('beam-die'),'fitting').disabled=pose!=='atlas';
    press('beam-die',assembly);
    const data=lampBeam[old?'fitting':pose];
    const name=old?'Second fitting':'Spun bell';
    const panel=$('paper').parentElement;
    const stem=[pose,power,'beam',old?'fitting':selected].join('-');
    const state=power==='night'?'On':'Off';
    const angle=poses[pose];
    press('pose',pose);press('power',power);
    panel.setAttribute('aria-busy','true');
    panel.removeAttribute('href');
    $('recipe').href=old?'../fitting/REVIEW.md':'REVIEW.md';
    $('source-settings').download='reading-lamp-'+(old?'fitting-':'spun-')+pose+'.json';
    const parameters={angleDeg:angle,shade:'bell',finish:'brass',reachMm:76};
    $('source-settings').href='data:application/json;charset=utf-8,'+encodeURIComponent(JSON.stringify(parameters,null,2)+'\n');
    fill('target',state+' · '+(angle>0?'+':'')+String(angle).replace('-','−')+'°');
    fill('gain',data.text);
    try{
      const im=await image(stem,name+' above the atlas at midnight, lamp '+state.toLowerCase()+' at '+angle+' degrees.');
      if(request!==changing)return;
      im.id='paper';
      panel.href=im.getAttribute('src');
      $('paper').replaceWith(im);
      $('spot').style.left=data.uv[0]*100+'%';
      $('spot').style.top=data.uv[1]*100+'%';
    }catch(error){
      if(request===changing)fill('gain','The saved lighting test is unavailable.');
    }finally{
      if(request===changing)panel.setAttribute('aria-busy','false');
    }
  }

  const families=[
    ['In the room',['result','above']],
    ['Following a reflection',['die','depth','mesh','maps','satin','blank','buff','ribs','sweep','smooth','neutral']],
    ['Spinning and finishing',['curve','radius','alloy','pressure','amber','turning','arc','polish']],
    ['Under the bell',['seat','disk','return','guard','opal','frost','power','cover','liner']]
  ];
  const listed=new Set();
  const options=[];
  for(const [label,keys] of families){
    const group=el('optgroup',{label});
    for(const id of keys){
      const t=tests.find(row=>row.id===id);
      if(!t)continue;
      group.append(el('option',{value:id,textContent:t.title}));
      listed.add(id);
    }
    if(group.children.length)options.push(group);
  }
  for(const t of tests.filter(t=>!listed.has(t.id)))
    options.push(el('option',{value:t.id,textContent:t.title}));
  $('test').replaceChildren(...options);
  $('test').addEventListener('change',e=>choose(e.target.value,record.stage,record.view));
  group('view',id=>{
    const refocus=['reading','bulb'].some(k=>k===id||k===record.view);
    choose(compare.id,record.stage,id,refocus?null:share);
  });
  group('time',id=>choose(compare.id,id,record.view,share));
  group('side',value=>divide(value));
  $('cut').addEventListener('input',e=>divide(e.target.value));
  $('enlarge').addEventListener('click',()=>{
    $('large').showModal();
    zoom(share>50?'left':'right',true);
  });
  group('zoom-side',v=>zoom(v));
  $('exit').addEventListener('click',()=>$('large').close());
  $('size').addEventListener('change',()=>size());
  $('large').addEventListener('close',()=>{++zooming;});
  $('large').addEventListener('keydown',e=>{
    if(e.key.toLowerCase()==='v'&&e.target.tagName!=='SELECT')zoom(side==='right'?'left':'right');
  });
  group('focus',id=>{focus=id;section();});
  group('die',id=>{die=id;section();});
  group('ring',id=>{ring=Number(id);plot();});
  group('trace',id=>{trace=id;plot();});
  group('pose',id=>{pose=id;beam();});
  group('power',id=>{power=id;beam();});
  group('beam-die',id=>{assembly=id;beam();});
  $('overlay').addEventListener('click',e=>{
    const button=e.currentTarget;
    button.setAttribute('aria-pressed',String(button.getAttribute('aria-pressed')!=='true'));
    globalThis.showPanelHits(trace,ring);
  });
  narrow.addEventListener('change',plot);
  addEventListener('hashchange',()=>{if($('large').open)$('large').close();restore();});
  restore();
  plot();
  if(lampCuts)section();
  else $('diagram').closest('.section').hidden=true;
  if(lampBeam)beam();
  else hide('beam',true);
})();
