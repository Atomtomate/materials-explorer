'use strict';
const byId=id=>document.getElementById(id);
const show=(id,text)=>{byId(id).textContent=text;};
const all=name=>[...document.querySelectorAll('button[data-'+name+']')];
const states={
  empty:['Empty recess','The unfilled 40 cut into the blue glass.','With the ivory removed, the pattern in the silver is visible through the bottom of the pocket. The blue island inside the 0 stays in place.'],
  seated:['Ivory in the pocket','The 40 seated in the blue glass.','The ivory is 80 µm thick. A narrow blue lip rises another 35 µm above its face. Look for that line on the right of the zero.'],
  lifted:['Lifted by 0.18 mm','An intentionally displaced copy of the 40 with the sidewalls exposed.','Here the ivory clears the lip by 65 µm. A second edge appears beside the stem of the 4 and its warm sidewall is exposed. This is a test of the fit.']
};
const labels=['Sloping stroke of 4','Stem of 4','Left side of 0','Right side of 0'];
const profile=window.StarGlassSeat.fit;
const paths=window.StarGlassRays;
const selected={fit:'seated',part:2,locate:false,ray:'703'};
const put=(element,x,y)=>{
  element.style.left=(100*x/1188)+'%';
  element.style.top=(100*y/792)+'%';
};
const press=(attr,value)=>{
  for(const button of all(attr))button.setAttribute('aria-pressed',String(button.dataset[attr]===String(value)));
};
const ns='http://www.w3.org/2000/svg';
function item(name,attrs,text){
  const n=document.createElementNS(ns,name);
  for(const [k,v] of Object.entries(attrs))n.setAttribute(k,v);
  if(text)n.textContent=text;
  byId('drawing').append(n);
}
function label(x,y,t,cls='',anchor='middle'){
  item('text',{x,y,class:cls,'text-anchor':anchor},t);
}
function line(d,stroke='#eeca8f',size=1.6,extra={}){
  item('path',{d,fill:'none',stroke,'stroke-width':size,...extra});
}
function slice(){
  const p=selected.part;
  const state=selected.fit;
  const empty=state==='empty';
  const lifted=state==='lifted';
  const [low,high,cx,w,h,t,d,depth]=profile.widths[p];
  const r=window.StarGlassSeat.datum*1000;
  const datum=r-Math.sqrt(r*r-cx*cx);
  const x=u=>360+(u-cx)*.47;
  const y=v=>120+(v-datum)*.47;
  const pts=(list,lift=0)=>list.map(([u,v])=>x(u).toFixed(2)+' '+y(v-lift).toFixed(2)).join(' L ');
  const path=(coordinates,color)=>item('path',{d:'M '+coordinates+' Z',fill:'url(#'+color+')'});
  const top=120;
  const front=top+(h-(lifted?180:0))*.47;
  const seat=top+d*.47;
  const back=seat+depth*.47;
  const coast=pts(profile.glass);
  const silver=pts(profile.metal);
  byId('drawing').replaceChildren();
  path(silver+' L 5000 620 L -5000 620','silver');
  path(coast+' L '+pts([...profile.metal].reverse()),'glass');
  line('M '+silver,'#d3e2f2',1.8);
  line('M '+coast,'#71a9de',1.6);
  if(!empty){
    for(const shape of profile.ivory)path(pts(shape,lifted?180:0),'ivory');
    label(360,(front+top+(d-(lifted?180:0))*.47)*.5+7,'80 µm','dark inside');
  }
  const value=empty?'115 µm':lifted?'65 µm':'35 µm';
  const edge=x(low);
  const centre=empty?seat:lifted?front+t*.47:front;
  const pos=edge-22;
  const Y=(top+centre)*.5;
  line('M '+(edge-6)+' '+top+' H '+(x(high)+7),'#ffedcd85',1.5,{'stroke-dasharray':'7 5'});
  line('M '+pos+' '+top+' H '+(edge+3)+' M '+pos+' '+centre+' H '+(edge+3)+' M '+(pos+6)+' '+top+' V '+centre);
  line('M '+(pos+6)+' '+Y+' L '+(pos-27)+' '+(Y-43)+' H 32');
  label(32,Y-53,value,'gold','start');
  if(empty)label(360,top+36,'Empty','inside');
  label(360,back-115,'Blue glass');
  label(360,back-78,(depth/1000).toFixed(3)+' mm','dim');
  line('M 543 '+seat+' H 565 M 554 '+seat+' V '+back+' M 543 '+back+' H 565','#a7cbef',1.55);
  label(33,451,'Machined silver','dark','start');
  line('M 565 448 V 438 M 565 443 h 117.5 M 682.5 448 V 438','#1a2c40',2.2);
  label(624,432,'0.25 mm','dim dark');
  show('loc',labels[p]);
  show('summary',labels[p]+'. '+states[state][0]+'. '+(depth/1000).toFixed(3)+' mm of glass remains between the pocket floor and silver.');
  show('width',(w/1000).toFixed(3)+' mm');
  show('under',(depth/1000).toFixed(3)+' mm');
  show('top-label',empty?'White fill':lifted?'Clear of rim':'Below the rim');
  show('top-value',empty?'Absent':lifted?'0.065 mm':'0.035 mm');
  const spot=byId('spot');
  put(spot,...paths.markers[state][p]);
  spot.hidden=!selected.locate;
  byId('locate').setAttribute('aria-pressed',selected.locate);
  press('part',p);
}
function state(name){
  selected.fit=name;
  const [title,alt,observation]=states[name];
  byId('image').src=byId('native').href='plates/reading-'+name+'.webp';
  byId('image').alt=alt;
  show('what',observation);
  show('state',title);
  press('fit',name);
  slice();
}
for(const b of all('fit'))b.onclick=()=>state(b.dataset.fit);
for(const b of all('part'))b.onclick=()=>{
  selected.part=Number(b.dataset.part);
  selected.locate=true;
  slice();
};
byId('locate').onclick=()=>{selected.locate=!selected.locate;slice();};
const dots=byId('map').getContext('2d');
dots.fillStyle='rgba(255,201,102,.93)';
for(const [j,row] of paths.pixels.entries()){
  for(const [i,cell] of [...row].entries()){
    if(paths.labels[Number(cell)]==='return')dots.fillRect(paths.x0+paths.step*i-1,paths.y0+paths.step*j-1,2.4,2.4);
  }
}
function overlay(on){
  byId('map').hidden=!on;
  byId('rays').setAttribute('aria-pressed',on);
  byId('rays').textContent=on?'Hide return paths':'Show return paths';
}
byId('rays').onclick=()=>overlay(byId('map').hidden);
function ray(key){
  selected.ray=key;
  press('ray',key);
  const shot=paths.paths[key];
  const [a,b,c]=shot.coords;
  const length=(u,v)=>Math.hypot(...u.map((e,i)=>e-v[i]));
  const distance=c?(length(a,b)+length(b,c)).toFixed(2):0;
  show('pixel','Pixel '+key+' · row '+shot.row);
  put(byId('probe'),Number(key)+.5,shot.row+.5);
  const front=shot.kind==='front';
  const open=shot.kind==='blue';
  show('description',front?'Direct view of the ivory':open?'A clear path out':'A reflection of the underside');
  show('route',front?'The camera sees the front of the numeral directly. Removing it exposes the glass beneath.':
    'The modelled ray travels '+distance+' mm inside the cobalt. It reflects from the silver and '+
    (open?'reaches the open glass surface. Taking out the number makes little difference here.':'reaches the ivory from below. Removing the number lets more light through here.'));
  show('vacant',shot.empty.toFixed(1));
  show('filled',shot.seated.toFixed(1));
}
for(const b of all('ray'))b.onclick=()=>ray(b.dataset.ray);
function sectionCamera(key){
  const close=key==='cut';
  press('camera',key);
  show('cut-title',close?'Section · 2.16 mm field':'Section · 4.75 mm field');
  byId('cut-image').src=byId('cut-file').href='plates/'+key+'-fired.webp';
  byId('cut-image').alt=close?'The 80 micrometre white inlay above the blue glass and machined silver.':'The upper curve of the zero seen across the cut through the three materials.';
}
for(const button of all('camera'))button.onclick=()=>sectionCamera(button.dataset.camera);
function visit(){
  const name=location.hash.slice(1);
  if(Object.hasOwn(states,name))state(name);
  if(name==='arch'){
    sectionCamera('arch');
    byId('cut').scrollIntoView();
  }
  if(name==='paths'){
    overlay(true);
    byId('light').scrollIntoView();
  }
}
state('seated');
ray('703');
window.addEventListener('hashchange',visit);
visit();
