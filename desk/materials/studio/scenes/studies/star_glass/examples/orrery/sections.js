(() => {
  'use strict';
  const $ = id=>document.getElementById(id);
  const calibration=window.orrerySections;
  const dataset=window.orreryLink;
  const root=$('workings');
  if(!root || !dataset || !calibration)return;
  const ns='http://www.w3.org/2000/svg';
  const drawing=$('section-drawing');
  const views={
    body:{
      data:calibration,
      origin:[0,-3.52],scale:24.7,pitch:2,bar:4,
      name:'A mirror in the deeper star',
      info:'A section through the middle of the guard at 166°. The two feet are to either side of this plane. Follow the metal down into the socket and the narrow stem.',
      parts:['bead','shade','core','halo','reflector','seat','socket','stem']
    },
    rolled:{
      section:'body',
      origin:[0,-3.52],scale:24.7,pitch:2,bar:4,
      name:'Five folds in blue',
      info:'The five folds and the rolled margin guide light back from the mirror. This section passes through the guard at 166°. The two feet are to either side of this plane.',
      parts:['bead','shade','core','halo','reflector','cold','socket','stem']
    },
    span:{
      origin:[0,-2.16],scale:32.6,pitch:1,bar:2,
      name:'From one light to the next',
      info:'Look along the first two lights in the upper group. A formed strip climbs from one socket to the other. The fibres below the sockets continue down to the dish.',
      parts:['tip','tipglow','tipcore','cup','tie','fibre']
    },
    join:{
      section:'span',
      origin:[-5.28,.72],scale:112,pitch:.25,bar:.5,
      name:'One end of the bridge',
      info:'The root sits inside the wall of the cup. A narrow air gap keeps the edge of the metal away from the luminous glass. Follow the fibre in from below.',
      parts:['tip','tipglow','tipcore','cup','tie','fibre']
    },
    foot:{
      origin:[-6.32,1.27],scale:103,pitch:.5,bar:1,
      name:'One of two bent feet',
      info:'Turn the section to 112° through the first foot. It goes from the stepped seat into the underside of the steel shade. There is air between that shade and the ball.',
      parts:['bead','shade','foot','cold','socket']
    },
    bead:{
      origin:[0,0],scale:176,pitch:.25,bar:.5,
      name:'Division fifteen on the wire',
      info:'The curved wire passes through the hollow glass. Two small gold collars hold it at its ends. The narrow dark gaps on either side of the wire are air.',
      parts:['sleeve','collar','guide']
    }
  };
  const roles={
    cold:['Blued seat','#4b7991','The cold star keeps its four turned sectors. Each one has a dark finish and two narrow gold lands. The section groups the metal as one part.'],
    cup:['Socket','#e1b779','The bell of the ferrule supports the lower part of the glass ball. Its cylindrical throat grips the drawn fibre. Each link seats in the wider outside wall.'],
    tip:['Glass tip','#b4663f','The glass surrounds a luminous core. The left tip is about 2.47 mm across and the right one 3.08 mm. Each sits in its own metal cup.'],
    tipglow:['Outer glow','#f39a4c','A graded luminous volume inside the glass extends to 65 percent of its radius.'],
    tipcore:['Hot centre','#fff8dc','The centre has a radius of 28.8 percent of its glass body. The metal does not touch the light source.'],
    tie:['Bridge','#f6d255','This strip meets both cups. A crown and polished slopes bring out the metal under different angles. The eight bridges and eight tips each clear the glass by at least 0.098 mm.'],
    fibre:['Feed','#80d8f0','Each drawn fibre rises from a flared aperture in the rear dish. It enters the narrow end of the cup and seats against the glass.'],
    bead:['Host glass','#275d84','The outer sphere is 11.90 mm in diameter. The reflector, light and halo fit inside this glass.'],
    shade:['Shade','#8499b4','The front guard clears the glass by at least 0.286 mm. Its curved edge cuts across only one side of the deeper star.'],
    core:['Hot centre','#fff7db','The luminous volume has a radius of 0.585 mm. Its centre sits 0.28 mm behind the centre of the ball.'],
    halo:['Outer glow','#80cbe3','A second emitting volume of radius 1.88 mm softens the transition into the clear glass.'],
    reflector:['Folded foil','#efbd56','A 0.145 mm axial separation divides the two surfaces of the pressed foil. The central bore is 0.71 mm across.'],
    seat:['Gold seat','#d2a460','Four turned sectors seat the sphere. The upper step carries the shade on two of these sectors.'],
    socket:['Socket','#9b6b46','The socket extends 11.82 mm behind the centre of the sphere. The neck and shoulder surround it.'],
    stem:['Rear feed','#725243','The stem enters the socket from the back and continues down to a boss on the pierced plate.'],
    foot:['Bent foot','#fee1a0','Its lower face enters the step by 0.020 mm. The top enters the underside of the shade. These two contacts are the only ones on this foot.'],
    sleeve:['Glass marker','#dd9b47','The 2.17 mm glass body has a 0.730 mm bore. At this division the glass clears the curved lead by at least 0.0479 mm.'],
    collar:['End collars','#f5d894','Each collar grips the wire. The projecting lip holds the end face of the glass, which does not touch the wire directly.'],
    guide:['Curved wire','#73c1e3','The 0.58 mm wire runs through all five large divisions. The twenty smaller lights are set directly into it.']
  };
  const path=(tag,attrs,text='')=>{
    const el=document.createElementNS(ns,tag);
    for(const [name,value] of Object.entries(attrs))el.setAttribute(name,String(value));
    if(text)el.textContent=text;
    drawing.append(el);
    return el;
  };
  let key='body';
  let active='';
  function choose(name=''){
    active=active===name?'':name;
    $('section-copy').textContent=active?roles[active][2]:views[key].info;
    for(const item of root.querySelectorAll('[data-role]')){
      const chosen=item.dataset.role===active;
      if(item.tagName.toLowerCase()==='button')item.setAttribute('aria-pressed',String(chosen));
      else item.style.opacity=(active && !chosen)?'.26':'1';
    }
    $('show-all').disabled=!active;
  }
  function show(view){
    key=view;
    const frame=views[view];
    const [ox,oy]=frame.origin;
    const project=([x,y])=>[(320+(x-ox)*frame.scale).toFixed(3),(268-(y-oy)*frame.scale).toFixed(3)];
    drawing.replaceChildren();
    path('title',{},frame.name);
    path('desc',{},frame.info);
    const step=frame.pitch*frame.scale;
    const [u,v]=project([0,0]);
    for(let i=Number(u)%step;i<640;i+=step)path('path',{d:'M'+i+' 0V536',class:'gridline'});
    for(let i=Number(v)%step;i<536;i+=step)path('path',{d:'M0 '+i+'H640',class:'gridline'});
    for(const part of (frame.data||dataset).sections[frame.section||view].pieces){
      const shape=part.loops.map(loop=>'M'+loop.map(q=>project(q).join(' ')).join('L')+'Z').join(' ');
      const node=path('path',{d:shape,'fill-rule':'evenodd','data-role':part.role,
                              fill:roles[part.role][1],class:'member'});
      node.addEventListener('click',()=>choose(part.role));
    }
    path('path',{d:'M26 50V25M19 33L26 25L33 33',class:'measure-line'});
    path('text',{x:45,y:43,class:'measure-text'},key==='bead'?'FRONT SIDE':'TOWARDS THE EYE');
    const start=27;
    const end=start+frame.scale*frame.bar;
    path('path',{d:'M'+start+' 501V515M'+start+' 508H'+end+'M'+end+' 501V515',class:'measure-line'});
    path('text',{x:start,y:491,class:'measure-text'},frame.bar+' mm');
    $('section-trial').textContent='Measured sections  /  '+(frame.data?'Shaded pair':'Printed record');
    $('section-heading').textContent=frame.name;
    const legend=$('piece-list');
    legend.replaceChildren();
    for(const role of frame.parts){
      const el=document.createElement('button');
      el.textContent=roles[role][0];
      el.dataset.role=role;
      el.style.setProperty('--swatch',roles[role][1]);
      el.onclick=()=>choose(role);
      legend.append(el);
    }
    for(const el of root.querySelectorAll('[data-section]'))el.setAttribute('aria-pressed',String(el.dataset.section===view));
    choose();
  }
  $('show-all').onclick=()=>choose();
  for(const el of root.querySelectorAll('[data-section]'))el.onclick=()=>show(el.dataset.section);
  show('rolled');
  const reveal=()=>{
    const part=location.hash.slice(1);
    if(part==='workings'||Object.hasOwn(views,part)){
      if(part!=='workings')show(part);
      root.open=true;
      root.scrollIntoView();
    }
  };
  root.hidden=false;
  $('show-cut').hidden=false;
  $('show-cut').onclick=()=>{root.open=true;};
  window.addEventListener('hashchange',reveal);
  reveal();
})();
