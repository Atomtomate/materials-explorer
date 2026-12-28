'use strict';
// Pairing is part of the evidence. Each row has one intervention at a
// common seed, camera, sample count, mood and exposure.
const selected='ledge';
const seeds=[1827,7319];
const pairs=[];
const tag=(view,bank,mood='dawn',depth=5,seed=1827)=>
  view==='meter'? 'meter-'+bank : [view,bank,mood,depth,seed].join('-');
function field(label,view,left,right,mood='dawn',seed=1827){
  pairs.push({label,from:tag(view,left,mood,5,seed),to:tag(view,right,mood,5,seed),change:'field'});
}
for(const mood of ['day','dawn','night'])
  field('Inlet in '+mood,'harbour','base',selected,mood);
field('Move the billows','harbour','base','layout','day');
field('Reshape the density falloff','harbour','layout','crown','day');
field('Lift two crests','harbour','crown','towers','day');
field('Erode the same crests','harbour','towers','spire','day');
field('Trim the volume boundaries','harbour','spire','tight','day');
field('Move the rear lobes into the sun path','harbour','tight','ledge','day');
field('Trim the volume boundaries in the sky rig','depth','spire','tight','dawn',7319);
pairs.push({label:'Crest transmission alone',from:tag('chord','spire','day',0),
            to:tag('chord','tight','day',0),change:'field'});
field('Above the observatory','west','base',selected,'day');
field('Fill the opening over the harbour','harbour','base','plug');
field('Model 5 · same crests under the stars','watch','spire','tight','night');
field('Model 5 · unoccluded star field','watch','clear','ledge','night');
field('Model 5 · move the shoulder off the arm','watch','tight','ledge','night');
for(const m of ['dawn','night'])
  field('Model 5 · crest and tangent at '+m,'watch','spire','ledge',m);
field('Fill the opening in the sky rig','depth','base','plug');
for(const bank of ['base',selected]) for(const seed of seeds)
  for(const [a,b] of [[4,5],[5,8]]){
    const from=tag('depth',bank,'dawn',a,seed),to=tag('depth',bank,'dawn',b,seed);
    pairs.push({label:'Volume limit '+a+' to '+b+' · '+bank+' · '+seed,from,to,change:'volumeBounces'});
  }
for(const [a,b] of [['clear','base'],['base',selected],['base','plug']]){
  for(const seed of seeds) field('Ripple · '+a+' to '+b+' · '+seed,'ripple',a,b,'dawn',seed);
  field('Direct meter · '+a+' to '+b,'meter',a,b);
}
const tags=[...new Set(pairs.flatMap(p=>[p.from,p.to]))];
module.exports={selected,seeds,pairs,tags,tag};
if(require.main===module){
  const [op,name]=process.argv.slice(2);
  const cost=p=>!p.startsWith('watch-')&&(p.includes('-tight-')||p.includes('-ledge-')||p.startsWith('chord-'));
  if(op==='render')console.log(tags.filter(p=>!p.startsWith('meter-')&&!p.startsWith('watch-')&&!cost(p)&&!p.includes('-plug-')
    &&(!name||p.startsWith(name+'-'))).join(' '));
  else if(op==='slot')console.log(tags.filter(p=>p.includes('-plug-')).join(' '));
  else if(op==='cost')console.log(tags.filter(p=>!p.startsWith('meter-')&&cost(p)).join(' '));
  else if(op==='watch')console.log(tags.filter(p=>p.startsWith('watch-')).join(' '));
  else if(op==='meter')console.log(tags.filter(p=>p.startsWith('meter-')).map(t=>t.slice(6)).join(' '));
  else if(op==='pairs')for(const p of pairs)console.log(p.label,p.from,p.to);
  else console.log(tags.join('\n'));
}
