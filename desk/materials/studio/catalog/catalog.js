'use strict';
const q=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)],items=window.catalog;
let group='All',active;
const size=b=>b>1048576?(b/1048576).toFixed(1)+' MiB':Math.ceil(b/1024)+' KiB';
function a(link,text){
 const el=document.createElement('a');el.href=link;el.textContent=text;
 if(link.startsWith('http')){el.target='_blank';el.rel='noopener'}
 return el
}
function match(row){
 const text=[row.title,row.kind,row.technique,row.source,row.license,row.id,row.note,row.review.status].join(' ').toLowerCase();
 if(q('#verdict').value&&row.review.status!==q('#verdict').value)return false;
 return (group==='All'||group===row.kind||(group==='Recipes'&&row.license==='Project recipe'))&&q('#find').value.toLowerCase().trim().split(/\s+/).every(t=>text.includes(t))
}
function cards(){
 let rows=items.filter(match);
 q('#count').textContent=rows.length+' of '+items.length+' materials';
 q('#cards').replaceChildren(...rows.map(row=>{
  const card=a('#'+row.id,'');
  card.innerHTML='<img loading="lazy" src="thumbs/'+row.id+'.webp" alt=""><strong>'+row.title+'</strong><small>'+row.review.status+'</small>';
  card.dataset.status=row.review.status;
  card.dataset.id=row.id;card.setAttribute('aria-current',String(row===active));
  card.onclick=e=>{e.preventDefault();select(row.id,true)};
  return card;
 }));
 if(!rows.length)q('#cards').textContent='No samples match. Clear the search or select All.'
}
function map(i){
 const f=active.maps[i];
 const originals=document.querySelector('meta[name=originals]')?.content;
 q('#image').src=f.file;q('#image').alt=active.title+' · '+f.label;
 q('#image').style.objectPosition=active.position==='south'?'50% 100%':active.position==='west'?'7% center':'center';
 q('#control').style.objectPosition=active.id==='service'?'50% 12%':'center';
 q('#open').href=q('#save').href=f.file;
 if(originals&&f.file.startsWith('library/')){
   q('#save').href=originals;q('#save').textContent='Get original files ↓';
 }else q('#save').textContent=active.id==='service'?'Save view ↓':'Save map ↓';
 q('#check').textContent=f.file.split('/').pop()+' · '+f.width+' × '+f.height+' · SHA-256 at review';
 q('#digest').textContent=f.sha256;
 q('#open span').textContent=f.label+' ↗';
 q('#dimensions').textContent=(originals&&f.file.startsWith('library/')?'Original · ':'')+f.width+' × '+f.height+'  ·  '+size(f.bytes)+'  ·  '+f.file.split('.').pop().toUpperCase();
 all('#channels button').forEach((el,k)=>el.setAttribute('aria-pressed',String(i===k)))
}
function select(id,scroll=false){
 const r=items.find(v=>v.id===id)||items[0];active=r;
 if(scroll&&location.hash!=='#'+r.id)location.hash=r.id;
 q('#meta').textContent=r.kind+' / '+r.technique;q('#name').textContent=r.title;
 const {review}=r,ref=items.find(v=>v.id===review.reference);
 q('#control').src=q('#photo').href=review.file;
 q('#control').alt=ref.title+' · comparison detail';
 q('#status').textContent=q('#status').dataset.status=review.status;
 q('#reason').textContent=review.reason;
 q('#credit').textContent=ref.title+' · '+ref.source;
 q('#credit').href='#'+ref.id;
 q('.license').replaceChildren(r.licenseURL?a(r.licenseURL,r.license+' ↗'):r.license);
 q('#description').textContent=r.note;
 q('#encoding').textContent=r.channels||'';
 q('#byline').replaceChildren(a(r.url,r.source+(r.url.startsWith('http')?' ↗':' · source ↗')),'  ·  '+r.scale);
 q('#dependencies').replaceChildren();
 if(r.inputs?.length){
  q('#dependencies').append('Inputs');
  for(const key of r.inputs){const input=items.find(v=>v.id===key);q('#dependencies').append(a('#'+key,input.title))}
 }
 q('#channels').replaceChildren(...r.maps.map((f,i)=>{
  const el=document.createElement('button');el.textContent=f.label;el.onclick=()=>map(i);return el
 }));
 q('#use').href='../index.html#'+(r.scene||'textures');
 if(r.id==='service')q('#dependencies').append(a('../metal-reflections.md','Independent study ↗'),a('../reflectance.md','Calculation ↗'));
 q('#save').textContent=r.id==='service'?'Save view ↓':'Save map ↓';
 q('#use').textContent=r.scene?'See on the cabinet ↗':'Compare textures ↗';
 map(0);
 all('#cards a').forEach(el=>el.setAttribute('aria-current',String(el.dataset.id===r.id)));
 if(scroll&&matchMedia('(max-width:850px)').matches)q('#record').scrollIntoView({block:'start'})
}
q('#find').oninput=cards;
q('#verdict').onchange=cards;
q('#solo').onclick=()=>{
 const hide=q('#photo').hidden=!q('#photo').hidden;
 q('#solo').setAttribute('aria-pressed',String(hide));
 q('#solo').textContent=hide?'Show comparison':'Hide comparison';
 q('.preview').classList.toggle('solo',hide)
};
all('#filters button').forEach(b=>b.onclick=()=>{
 group=b.textContent;all('#filters button').forEach(btn=>btn.setAttribute('aria-pressed',String(btn===b)));cards()
});
window.onhashchange=()=>{
 const id=location.hash.slice(1);
 if(id!=='filters'&&id!==active.id)select(id,true);
};
select(location.hash.slice(1));cards();
if(location.hash&&location.hash!=='#filters'&&matchMedia('(max-width:850px)').matches)q('#record').scrollIntoView({behavior:'instant'})
