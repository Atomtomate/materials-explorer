'use strict';
const q=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)],items=window.catalog;
let group='All',active,channel=0;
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
function fragment(row,index=0){
 const state=new URLSearchParams();
 if(row)state.set('item',row.id);
 if(group!=='All')state.set('kind',group);
 if(q('#find').value)state.set('q',q('#find').value);
 if(q('#verdict').value)state.set('verdict',q('#verdict').value);
 if(index)state.set('map',index);
 if(q('#photo').hidden)state.set('solo',1);
 // Keep old, short #material links when no extra state is needed.
 return row&&state.size===1?'#'+row.id:'#'+state
}
function save(push=false){
 const hash=fragment(active,channel);
 if(hash!==location.hash)history[push?'pushState':'replaceState'](null,'',hash)
}
function cards(row=active,index=channel){
 const rows=items.filter(match);
 all('#filters button').forEach(btn=>btn.setAttribute('aria-pressed',String(btn.textContent===group)));
 q('#clear').hidden=group==='All'&&!q('#verdict').value&&!q('#find').value;
 q('#record').hidden=!rows.length;
 q('#count').textContent=rows.length+' of '+items.length+' materials';
 q('#cards').replaceChildren(...rows.map(row=>{
  const card=a(fragment(row),'');
  card.innerHTML='<img loading="lazy" src="thumbs/'+row.id+'.webp" alt=""><strong>'+row.title+'</strong><small>'+row.review.status+'</small>';
  card.dataset.status=row.review.status;
  card.dataset.id=row.id;card.setAttribute('aria-current',String(row===active));
  card.onclick=e=>{
   if(e.altKey||e.ctrlKey||e.metaKey||e.shiftKey)return;
   e.preventDefault();
   if(active!==row){select(row);save(true)}
   if(matchMedia('(max-width:850px)').matches){
    q('#record').focus({preventScroll:true});
    q('#record').scrollIntoView({block:'start'})
   }
  };
  return card;
 }));
 if(!rows.length){
  active=null;channel=0;
  const message=document.createElement('p');
  message.className='empty';
  message.textContent='No materials match. Change your search or clear the filters.';
  q('#cards').append(message);
  return
 }
 const next=rows.includes(row)?row:rows[0];
 if(next!==active||index!==channel)select(next,next===row?index:0);
 const card=q('#cards [aria-current=true]'),list=q('#cards');
 const offset=card.getBoundingClientRect().top-list.getBoundingClientRect().top;
 if(offset<0||offset+card.offsetHeight>list.clientHeight)list.scrollTop+=offset-3
}
function map(i){
 channel=active.maps[i]?i:0;i=channel;
 const f=active.maps[i];
 const originals=document.querySelector('meta[name=originals]')?.content;
 q('#image').src=f.file;q('#image').alt=active.title+' · '+f.label;
 q('#image').style.objectPosition=active.position==='south'?'50% 100%':active.position==='west'?'7% center':'center';
 q('#control').style.objectPosition=active.id==='service'?'50% 12%':'center';
 q('#open').href=q('#save').href=f.file;
 if(originals&&f.file.startsWith('library/')){
   q('#save').href=originals;q('#save').textContent='Get original files ↓';
 }else q('#save').textContent=active.id==='service'?'Save view ↓':'Save map ↓';
 const check=f.unreviewedAtIndex?'SHA-256 at indexing · Unreviewed at that time':'SHA-256 at indexing';
 q('#check').textContent=f.file.split('/').pop()+' · '+f.width+' × '+f.height+' · '+check;
 q('#digest').textContent=f.sha256;
 q('#open span').textContent=f.label+' ↗';
 q('#dimensions').textContent=(originals&&f.file.startsWith('library/')?'Original · ':'')+f.width+' × '+f.height+'  ·  '+size(f.bytes)+'  ·  '+f.file.split('.').pop().toUpperCase();
 all('#channels button').forEach((el,k)=>el.setAttribute('aria-pressed',String(i===k)))
}
function select(r,index=0){
 active=r;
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
  const el=document.createElement('button');el.textContent=f.label;el.onclick=()=>{map(i);save()};return el
 }));
 q('#use').href='../studies.html#'+(r.scene||'textures');
 if(r.id==='service')q('#dependencies').append(a('../metal-reflections.md','Independent study ↗'),a('../reflectance.md','Calculation ↗'));
 q('#save').textContent=r.id==='service'?'Save view ↓':'Save map ↓';
 q('#use').textContent=r.scene?'See on the cabinet ↗':'Compare textures ↗';
 map(index);
 all('#cards a').forEach(el=>el.setAttribute('aria-current',String(el.dataset.id===r.id)));
}
function comparison(hide){
 q('#photo').hidden=hide;
 q('#solo').setAttribute('aria-pressed',String(hide));
 q('#solo').textContent=hide?'Show comparison':'Hide comparison';
 q('.preview').classList.toggle('solo',hide)
}
function restore(){
 const raw=location.hash.slice(1);
 if(raw==='filters'&&active)return;
 const state=new URLSearchParams(raw);
 const id=state.get('item')||raw;
 group=all('#filters button').find(b=>b.textContent===state.get('kind'))?.textContent||'All';
 q('#find').value=(state.get('q')||'').slice(0,160);
 q('#verdict').value=state.get('verdict')||'';
 if(q('#verdict').selectedIndex<0)q('#verdict').selectedIndex=0;
 comparison(state.get('solo')==='1');
 const row=items.find(v=>v.id===id);
 cards(row||items[0],Number(state.get('map')));
 if(row&&active&&matchMedia('(max-width:850px)').matches)q('#record').scrollIntoView({block:'start'})
}
q('#find').oninput=()=>{cards();save()};
q('#verdict').onchange=()=>{cards();save(true)};
q('#solo').onclick=()=>{comparison(!q('#photo').hidden);cards();save()};
all('#filters button').forEach(b=>b.onclick=()=>{group=b.textContent;cards();save(true)});
q('#clear').onclick=()=>{
 group='All';q('#verdict').value='';q('#find').value='';
 cards();save(true);q('#find').focus()
};
q('#back').onclick=e=>{
 e.preventDefault();
 q('#find').focus({preventScroll:true});
 q('.browser').scrollIntoView({block:'start'})
};
window.addEventListener('hashchange',restore);
restore();
