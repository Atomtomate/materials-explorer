'use strict';
const q = id=>document.getElementById(id);
const lens = {
  lip:{
    title:'Across the upper lip',label:'01  /  Reflection',source:'../plates/flinque.webp',
    initial:'Rounded lip',view:'patch',description:'The lip just below the brass is rounded in the study. A straight polish between two soft turns changes which part of the room it reflects.',
    data:[
      ['vault','Steeper','The bright strip widens. I prefer the original taper where the light passes the top of the 4.',
        'Lip width','0.687 mm, with 27.7% eased at each end.','Brightness reaches 100 out of 255 at nine of 21 positions across the reflection. The original has three.'],
      ['desk','Gentler','This pass leaves almost the same width but reduces the steepest angle. The thin line of light goes soft.',
        'Lip width','0.812 mm, with 28.5% eased at each end.','Peak median brightness drops from 123 to 68 on a 0–255 scale.'],
      ['linen','Widest','The upper edge nearly disappears into the blue, despite the unchanged glass polish. The silver beneath still shows clearly.',
        'Lip width','1.075 mm, with 23% eased at each end.','Peak median brightness drops to 51. The reflection no longer has a bright centre.']
    ]
  },
  figure:{
    label:'02  /  Lettering',title:'At reading distance',source:'../plates/flinque.webp',
    initial:'Recessed fill',view:'patch',
    description:'The top of each ivory mark starts 0.035 mm below the opening. The trials leave that edge in place and raise the centre by 0.024 mm.',
    data:[
      ['meniscus','Rounded','The added curvature makes very little difference in this view. The open blue inside the zero stays clear.',
        'Numeral triangles','71,824 → 538,954 across the ring.','Only 4% of the samples around 40 change by over ten display levels.'],
      ['opal','Paler fill','A paler finish on the same curved top cools the number slightly. It also brings the blue reflection closer to the right edge of the zero.',
        'Material','A polished opaque fill with fine surface variation.','The shape is the same as the rounded version.'],
      ['curved','Refitted','Both the inlay and the recess now follow the crown along every long stroke. Watch the top of the 4.',
        'Maximum spacing','Points spaced at most 0.115 mm apart along every outline.','The close view of 10 shows the largest geometric change.']
    ]
  },
  macro:{
    label:'03  /  Lettering',title:'The edge of the 4',source:'../plates/macro.webp',
    initial:'Recessed fill',view:'macro',
    description:'Look for the thin blue reflection at the tip of the 4. The dark shape behind the number falls on the silver below.',
    data:[
      ['meniscus','Rounded','Rounding the top of the white fill alone keeps the existing straight edge between the corners of the 4.',
        'Rise','0.024 mm over the outer 0.083 mm of the stroke.','The pocket still has its original floor and sides.'],
      ['opal','Paler fill','The new polish makes the edge slightly cooler. The outline retains the same straight sections.',
        'Field width','11.8 mm across the centre.','The bottom of the pocket is 0.115 mm below the face.'],
      ['curved','Refitted','The long diagonal and the stem now bend with the glass. The silver and the engraved lines behind them stay in place.',
        'Shared seating','65,592 matching floor polygons, including the small graduations.','The two sides of the fit share their edge positions.']
    ]
  },
  reflection:{
    label:'05  /  Glass polish',title:'In the reflection',source:'plates/strip-glance.webp',
    initial:'Study polish',view:'glance',
    description:'From slightly below the dial, a warm reflection crosses the machined silver. The glass tint and the surface roughness are the same in both views.',
    data:[
      ['polish','Less ripple','The warm reflection has a cleaner edge just left of the long graduation. The silver cuts underneath still show through.',
        'Bump distance','0.029 mm → 0.0075 mm.','This setting changes the surface normals. The physical thickness, silver cuts and room lighting stay fixed.']
    ]
  },
  one:{
    label:'04  /  Lettering',title:'The upright of the 1',source:'plates/control-one.webp',
    initial:'Original seat',view:'one',
    description:'This angle looks across the longest stroke of the 10. The original opening and fill share a straight chord across the curved face.',
    data:[
      ['refit','New recess','Here only the geometry changes. The recess and its ivory fill now follow the crown along the upright.',
        'Worst error on the 10','The new recess follows the crown within 0.0002 mm.','The middle of the stroke moves six pixels left in this view. The finish stays fixed.'],
      ['curved','Paler fill','This keeps the new recess and adds the paler finish and rounded top.',
        'Worst error along a rim','Across all 36 numbers the largest deviation from the intended curve falls from 88 µm to 0.15 µm.','This measures the mesh against its designed profile. The original parts also touched along that edge.']
    ]
  }
};
const showButtons=[...document.querySelectorAll('button[data-show]')];
const seamButtons=[...document.querySelectorAll('button[data-seam]')];
const seam=q('seam');
function divide(p){
  seam.value=p;
  seam.setAttribute('aria-valuetext',p+'% study, '+(100-p)+'% trial');
  q('bench').style.setProperty('--edge',p+'%');
  q('bench').querySelector('.hairline').hidden=p===0||p===100;
  for(const b of seamButtons)b.setAttribute('aria-pressed',Number(b.dataset.seam)===p);
}
seam.addEventListener('input',()=>divide(Number(seam.value)));
for(const b of seamButtons)b.addEventListener('click',()=>divide(Number(b.dataset.seam)));
function display(side,url,label,view){
  const img=q(side==='left'?'original':'candidate');
  const a=q(side+'-file');
  [img.width,img.height]=view==='patch'?[896,640]:[1188,792];
  img.alt=label+' · '+q('heading').textContent;
  a.href=img.src=url;
  a.textContent=label+' ↗';
}
function select(name,i,reset){
  const panel=lens[name],entry=panel.data[i];
  for(const b of showButtons)b.setAttribute('aria-pressed',b.dataset.show===name);
  if(reset){
    q('heading').textContent=panel.title;
    q('kicker').textContent=panel.label;
    q('observe').textContent=panel.description;
    q('gate').textContent=panel.view==='patch'?'06:15 · 32 samples':'06:15 · 64 samples';
    q('options').replaceChildren(...panel.data.map((d,k)=>{
      const b=document.createElement('button');
      b.textContent=d[1];
      b.onclick=()=>select(name,k,false);
      return b;
    }));
    q('options').hidden=panel.data.length<2;
    display('left',panel.source,panel.initial,panel.view);
    divide(50);
  }
  for(const [k,b] of [...q('options').children].entries())b.setAttribute('aria-pressed',k===i);
  display('right','plates/'+entry[0]+'-'+panel.view+'.webp',entry[1],panel.view);
  for(const [k,id] of ['finding','unit','amount','inspect'].entries())q(id).textContent=entry[k+2];
  if(!reset&&Number(seam.value)===100)divide(0);
}
const finished={
  dial:['../../../../../inventory/proofs/glass-scale-early.webp','precision-dial','First dial','Enamel over silver',1584,1152,
    'The first dial is an archive image. Use Reflection to compare the two glass finishes under matched lighting.'],
  phone:['../../../../../inventory/proofs/glass-scale-early.webp','precision-dial','First dial','Enamel over silver',390,284,
    'Each image spans 390 pixels where space permits. Both use the same browser scaling from the full 18× views.'],
  dawn:['../plates/enamel-dial.webp','precision-dial','Study glass','Finer polish and recut',1584,1152,
    '06:15 with the lamp off. Both views use 64 samples and the same room camera. The two versions differ most at the white number and upper glass edge.'],
  midnight:['midnight/flinque-dial.webp','midnight/precision-dial.webp','Study glass','Finer polish and recut',1584,1152,
    '00:00 with the original lamp on. The pair uses the same camera as First light. Only the glass finish and the fit of the numerals change within this pair.'],
  hours:['plates/precision-phone.webp','midnight/precision-phone.webp','06:15 · Lamp off','00:00 · Lamp on',390,284,
    'The same dial and exposure at 390 pixels. The sky and lamp change together. Both images use the same Lanczos reduction.'],
  angle:['plates/strip-glance.webp','precision-glance','Study glass','Finer polish and recut',1188,792,
    'Both cameras look across the same 21 mm field. The reflection falls across the 40 and the long mark below it.'],
  globe:[null,'precision-whole',null,'Whole instrument',1280,1200,
    'The two stars remain distinct. At this distance the fine silver cuts merge into the blue.'],
  room:[null,'precision-room',null,'06:15 · Lamp off',1664,936,
    'The original press, book, lamp and room remain in place. The globe carries the recut scale.']
};
const compare=q('comparison');
const pick=[...document.querySelectorAll('[data-result]')];
const changeResult=view=>{
  const [before,after,left,right,w,h,caption]=finished[view];
  const single=!before;
  compare.classList.toggle('single',single);
  compare.classList.toggle('phone',w===390);
  compare.style.setProperty('--width',w+'px');
  for(const [i,fig] of [...compare.children].entries()){
    fig.hidden=single&&!i;
    if(fig.hidden)continue;
    const url=i?(after.endsWith('.webp')?after:'plates/'+after+'.webp'):before;
    const img=fig.querySelector('img');
    img.src=fig.querySelector('a').href=url;
    img.width=w;
    img.height=h;
    fig.querySelector('b').textContent=img.alt=i?right:left;
  }
  for(const button of pick)button.setAttribute('aria-pressed',button.dataset.result===view);
  q('caption').textContent=caption;
  q('proof-label').textContent=w.toLocaleString('en-US')+' × '+h.toLocaleString('en-US')+(single?'':' each');
};
for(const button of pick)button.onclick=()=>changeResult(button.dataset.result);
function visit(){
  const target=location.hash.slice(1);
  if(target==='together'||Object.hasOwn(finished,target)){
    if(!q('options').childElementCount)select('lip',0,true);
    if(target!=='together')changeResult(target);
    q('together').scrollIntoView();
    return;
  }
  select(Object.hasOwn(lens,target)?target:'lip',0,true);
}
window.addEventListener('hashchange',visit);
for(const button of showButtons)button.onclick=()=>{
  const mode=button.dataset.show;
  if(location.hash==='#'+mode)visit();
  else location.hash=mode;
};
visit();
