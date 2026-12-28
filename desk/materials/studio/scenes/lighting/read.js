(()=>{
  'use strict';
  const plates=window.StarGlassNotebook;
  const $=q=>document.querySelector(q);
  const known={morning:'dawn',joins:'dawn'};
  const crops={joins:[2,.50,.50],glass:[2.15,.011,.036],bunk:[3.35,.007,.315]};
  const nav=$('#topics'),options=$('#options'),screen=$('#pictures');
  const start=new URLSearchParams(location.hash.slice(1));
  const packed=window.StarGlassEvidence;
  const mood=packed?'':start.get('mood')||'';
  if(mood){
    const href='../index.html#'+encodeURI(mood.replace(/[^\w:,\-.=&]/g,''));
    for(const a of document.querySelectorAll('[data-mx-to="scenes"]'))a.setAttribute('href',href);
  }
  let current,choice,request=0;
  const count=n=>String(n).padStart(2,'0');
  const url=(key,code)=>{
    const state=new URLSearchParams({page:key});
    if(code)state.set('show',code);
    if(mood)state.set('mood',mood);
    return '#'+state;
  };
  plates.forEach(({key,title},i)=>{
    const link=document.createElement('a');
    link.href=url(key);
    const number=document.createElement('span');
    number.textContent=count(i+1);
    link.append(number,title);
    nav.append(link);
  });
  async function figure(key,title,alt,rect){
    const element=document.createElement('figure');
    const img=new Image();
    img.alt=alt;
    const asset=Object.hasOwn(known,key)?known[key]:key;
    img.dataset.experiment=asset;
    img.src=packed?packed[asset]:'evidence/'+asset+'.webp';
    if(rect){
      const [ratio,u,v]=rect;
      img.style.transform='scale('+ratio+') translate('+(-100*u)+'%,'+(-100*v)+'%)';
    }
    element.append(img);
    if(title){
      const label=document.createElement('figcaption');
      label.textContent=title;
      element.append(label);
    }
    await img.decode();
    return element;
  }
  function display(i,index){
    const prev=current;
    current=i;
    choice=index;
    const plate=plates[i];
    const {key,title,label,question,description,lesson,tip,topic,credit,link,choices}=plate;
    const [badge,id,detail,against,other='All test lights']=choices[choice];
    document.title=title+' · Lighting notebook · The Star Glass';
    if(prev!==i){
      for(const [j,tab] of [...nav.children].entries()){
        if(j===i)tab.setAttribute('aria-current','page');
        else tab.removeAttribute('aria-current');
      }
      $('#number').textContent=count(i+1)+' / '+count(plates.length)+'　·　'+title;
      $('#question').textContent=question;
      $('#description').textContent=description;
      $('#lesson').textContent=lesson;
      $('#tip').textContent=tip;
      $('#clock').textContent=label;
      $('#credit').textContent=credit;
      if(!packed){
        $('#visit').href='../index.html#'+link;
        $('#topic').href='../../concepts/index.html#concept='+topic;
      }
      const group=choices.map(([text],j)=>{
        const btn=document.createElement('button');
        btn.textContent=text;
        btn.addEventListener('click',()=>display(i,j));
        return btn;
      });
      options.replaceChildren(...group);
    }
    for(const [j,button] of [...options.children].entries())button.setAttribute('aria-pressed',String(j===choice));
    const hash=url(key,id);
    if(location.hash!==hash)history.replaceState(null,'',hash);
    screen.setAttribute('aria-busy','true');
    const version=++request;
    const views=[];
    if(against)views.push(figure(against,other,title+' · '+other));
    views.push(figure(id,against?badge:null,detail,crops[key]));
    Promise.all(views).then(items=>{
      if(version!==request)return;
      screen.dataset.layout=!against?'single':plate.layout||(key==='library'?'columns':'rows');
      screen.dataset.plate=key;
      screen.replaceChildren(...items);
      $('#caption').textContent=detail;
    }).catch(()=>{
      if(version!==request)return;
      screen.replaceChildren();
      $('#caption').textContent='The local image is missing. Open the complete study to view this experiment.';
    }).finally(()=>{if(version===request)screen.setAttribute('aria-busy','false')});
  }
  function open(){
    const state=new URLSearchParams(location.hash.slice(1));
    const i=Math.max(0,plates.findIndex(item=>item.key===state.get('page')));
    const j=Math.max(0,plates[i].choices.findIndex(row=>row[1]===state.get('show')));
    display(i,j);
  }
  window.addEventListener('hashchange',open);
  open();
})();
