// The same checks and ordered Concepts IDs appear in the CLI and the printed table.
window.StarGlassMethods=function(remember){
  'use strict';
  const byId=id=>document.getElementById(id);
  const panel=byId('methods'),scores=byId('visual-score'),list=byId('method-list');
  const R=window.StarGlassRegister;
  // Both camera gates are fixed. Use the same source rectangle in each
  // 1664 by 936 room frame, keeping the room's selected lighting.
  const crops={'star-glass':[20,0,640,471],atlas:[860,615,710,321],'reading-lamp':[1300,235,364,527]};
  const pair=byId('method-pair'),missing=byId('method-missing');
  const left=byId('method-original'),right=byId('method-revised');
  const choices=byId('method-choices'),proof=byId('method-proof'),copy=byId('method-copy');
  const images=[...proof.querySelectorAll('img')];
  const enlarge=byId('proof-open'),dialog=byId('proof-dialog'),stage=byId('proof-stage');
  const fit=byId('proof-fit'),actual=byId('proof-size'),switches=byId('proof-sides');
  const buttons=[...switches.children];
  function displaySide(index){
    const {scrollLeft,scrollTop}=stage;
    buttons.forEach((button,i)=>{
      button.setAttribute('aria-pressed',i===index);
      stage.children[i].hidden=i!==index;
    });
    stage.scrollTo(scrollLeft,scrollTop);
  }
  let pan;
  function size(native){
    if(stage.classList.contains('native')){
      if(native)return;
      pan=[stage.scrollLeft,stage.scrollTop];
    }
    stage.classList.toggle('native',native);
    fit.setAttribute('aria-pressed',!native);
    actual.setAttribute('aria-pressed',native);
    if(native)stage.scrollTo(...(pan||[(stage.scrollWidth-stage.clientWidth)/2,(stage.scrollHeight-stage.clientHeight)/2]));
    else stage.scrollTo(0,0);
  }
  enlarge.onclick=()=>{
    // Both originals have decoded. Reuse those two plates in one scroll area.
    stage.replaceChildren(...images.map(img=>img.cloneNode()));
    dialog.style.setProperty('--plate-width',images[0].naturalWidth+'px');
    displaySide(0);
    size(false);
    dialog.showModal();
    buttons[0].focus({preventScroll:true});
  };
  buttons.forEach((button,i)=>button.onclick=()=>displaySide(i));
  switches.onkeydown=e=>{
    if(!['ArrowLeft','ArrowRight'].includes(e.key))return;
    e.preventDefault();
    const i=e.key==='ArrowLeft'?0:1;
    displaySide(i);
    buttons[i].focus({preventScroll:true});
  };
  fit.onclick=()=>size(false);
  actual.onclick=()=>size(true);
  byId('proof-close').onclick=()=>dialog.close();
  dialog.onclose=()=>{
    if(dialog.open)return;
    pan=null;
    stage.classList.remove('native');
    stage.replaceChildren();
    enlarge.focus({preventScroll:true});
  };
  const hasRoom=s=>!!(R.reviews.edition&&!byId('edition').hidden&&crops[s?.id]);
  const supports=(s,id)=>id==='room'?hasRoom(s):!!s.comparisons?.some(test=>test.id===id);
  let frame,time,ticket=0,choice='room';
  function save(hash){
    if(panel.open&&!panel.hidden&&choice)hash.set('method',choice);
  }
  function options(s){
    const studies=s.comparisons||[],room=hasRoom(s);
    if(!supports(s,choice))choice=room?'room':studies[0]?.id;
    copy.hidden=!choice;
    choices.hidden=!studies.length;
    const legend=choices.querySelector('legend');
    if(choices.hidden){choices.replaceChildren(legend);return;}
    const opts=[{id:'room',title:'Room'},...studies];
    choices.style.setProperty('--choices',opts.length);
    choices.style.setProperty('--half',Math.ceil(opts.length/2));
    choices.classList.toggle('many',opts.length>4);
    choices.replaceChildren(legend,...opts.map(({id,title})=>{
      const label=document.createElement('label'),input=document.createElement('input'),text=document.createElement('span');
      input.type='radio';
      input.name='method-view';
      input.value=id;
      input.className='sr';
      input.checked=id===choice;
      input.disabled=id==='room'&&!room;
      if(input.disabled)label.title='The revised room is unavailable.';
      text.textContent=title;
      label.append(input,text);
      return label;
    }));
  }
  choices.onchange=e=>{
    choice=e.target.value;
    compare();
    remember();
  };
  async function showProof(subject,test,token){
    pair.hidden=true;
    if(!proof.hidden&&proof.dataset.study===subject.id&&proof.dataset.comparison===test.id)return;
    proof.hidden=true;
    const sides=[test.left,test.right];
    try{
      await Promise.all(images.map((img,i)=>{
        const side=sides[i],link=img.parentElement;
        link.previousElementSibling.textContent=side.label;
        img.alt=subject.name+' · '+test.title+' · '+side.label;
        link.setAttribute('aria-label',img.alt+' · Open full image in a new tab');
        link.href=side.src;
        img.src=side.src;
        return img.decode();
      }));
      if(token!==ticket)return;
      // Fit both full images into identical boxes, including tall portraits.
      const ratio=Math.min(...images.map(img=>img.naturalWidth/img.naturalHeight));
      proof.style.setProperty('--proof-ratio',ratio);
      proof.style.setProperty('--crop-width',Math.min(520*ratio,...images.map(img=>img.naturalWidth))+'px');
      proof.dataset.study=subject.id;
      proof.dataset.comparison=test.id;
      enlarge.hidden=images[0].naturalWidth!==images[1].naturalWidth||images[0].naturalHeight!==images[1].naturalHeight;
      byId('proof-title').textContent=subject.name+' · '+test.title;
      buttons.forEach((button,i)=>button.textContent=(i?'B · ':'A · ')+sides[i].label);
      byId('method-note').textContent=test.note;
      proof.hidden=false;
    }catch{
      if(token!==ticket)return;
      missing.textContent='Both study images are needed for this comparison.';
      missing.hidden=false;
    }
  }
  function compare(){
    if(dialog.open)dialog.close();
    const token=++ticket;
    const subject=R.study(panel.dataset.study);
    missing.hidden=true;
    if(!panel.open||panel.hidden||!subject){
      proof.hidden=pair.hidden=true;
      return;
    }
    const test=subject.comparisons?.find(o=>o.id===choice);
    if(test)return showProof(subject,test,token);
    proof.hidden=true;
    if(!frame||!hasRoom(subject)){
      pair.hidden=true;
      return;
    }
    const [x,y,w,h]=crops[subject.id];
    pair.style.setProperty('--crop-width',Math.min(w,455*w/h)+'px');
    pair.style.setProperty('--crop-ratio',w+' / '+h);
    pair.style.setProperty('--room-width',1664/w*100+'%');
    pair.style.setProperty('--offset-x',-x/w*100+'%');
    pair.style.setProperty('--offset-y',-y/h*100+'%');
    const light=time+' · Reading lamp '+(frame.endsWith('-on')?'on':'off');
    byId('method-light').textContent=light;
    left.alt=subject.name+', original design. '+light;
    right.alt=subject.name+', revised design. '+light;
    if(pair.dataset.frame===frame&&!pair.hidden)return;
    pair.hidden=true;
    // Keep an old decode from revealing only one half after a quick scrub.
    const source='frames/'+frame+'.webp';
    left.src='../'+source;
    right.src='../edition/'+source;
    Promise.all([left.decode(),right.decode()]).then(()=>{
      if(token!==ticket)return;
      pair.dataset.frame=frame;
      pair.hidden=false;
    },()=>{
      if(token!==ticket)return;
      missing.textContent='Both room images are needed to compare this light.';
      missing.hidden=false;
    });
  }
  panel.addEventListener('toggle',()=>{
    compare();
    remember();
  });
  function updateFrames(key,room){
    frame=key;
    time=room.mood.time;
    if(choice==='room')compare();
  }
  function label(name,value){
    const row=document.createElement(value.proof?'a':'span'),number=document.createElement('b');
    number.textContent=(value.approximate?'≈':'')+value.score+'/'+value.outOf;
    row.append(name,number);
    row.title=name+' · '+value.date;
    if(value.proof){
      row.href=value.proof;
      row.target='_blank';
      row.rel='noopener';
      row.append(' ↗');
      row.setAttribute('aria-label',name+' '+number.textContent+' · Open the reviewed image in a new tab');
      row.title+=' · Open the reviewed image';
    }
    return row;
  }
  function render(active,method){
    const s=R.study(active.study);
    scores.replaceChildren();
    if(active.primary&&s?.reviewVisual)scores.append(label(s.status==='Accepted'?'Revised visual rating':'Draft visual rating',s.reviewVisual));
    if(active.primary&&s?.userVisual)scores.append(label('Earlier user rating',s.userVisual));
    scores.hidden=!scores.childElementCount;
    panel.hidden=!s;
    const open=panel.open;
    if(!s)panel.open=false;
    else if(method!==undefined){
      // Resolve the link against this item's study before any images are read.
      panel.open=supports(s,method);
      if(panel.open)choice=method;
    }
    if(s&&(panel.dataset.study!==s.id||method!==undefined)){
      panel.dataset.study=s.id;
      options(s);
      byId('method-title').textContent='Design methods · '+s.name;
      byId('method-count').textContent=s.methods.length+' visual checks';
      byId('method-brief').textContent=s.takeaway;
      list.replaceChildren(...s.methods.map(m=>{
        const li=document.createElement('li'),a=document.createElement('a'),check=document.createElement('p');
        a.href='../../concepts/index.html#concept='+encodeURIComponent(m.id);
        a.textContent=window.StarGlassData.methods[m.id];
        check.textContent=m.check;
        li.append(a,check);
        return li;
      }));
    }
    // A changed disclosure fires its own toggle event. Avoid a second decode.
    if(panel.open===open)compare();
    if(method!==undefined&&panel.open){
      const target=choices.querySelector('input:checked')||panel.querySelector('summary');
      target.focus({preventScroll:true});
      const reveal=()=>{
        if(!dialog.open&&target.isConnected&&panel.open&&choice===method)panel.scrollIntoView({block:'start'});
      };
      // On reload the browser restores the previous scroll position at load.
      if(document.readyState==='complete')reveal();
      else window.addEventListener('load',()=>requestAnimationFrame(reveal),{once:true});
    }
  }
  return {render,save,updateFrames};
};
