'use strict';
// A single frame enters the FIFO at a time. The commands printed here only
// name cases. Pass a subset to harbour.py for a short replay.
const names=[];
for (const mood of ['day','dawn','night']) {
  for (const medium of ['open','original','wind']) {
    names.push([mood,medium,'inlet',mood==='day'?'off':'on',1827].join('-'));
    if(mood!=='day' && medium!=='open') names.push([mood,medium,'inlet','off',1827].join('-'));
  }
}
for(const mood of ['day','dawn'])for(const seed of [1827,3929])for(const crop of ['float','scope'])
  for (const medium of ['open','original','wind'])
    names.push([mood,medium,crop,mood==='day'?'off':'on',seed].join('-'));
// The native night switch gave only three pixels per band. Test the same
// angular crop at fourfold scale and switch Beam in the selected T1 field.
for(const seed of [1827,3929]){
  for(const medium of ['open','original','wind'])
    names.push(['night',medium,'scope','on',seed].join('-'));
  names.push(['night','wind','scope','off',seed].join('-'));
}
if(require.main===module) console.log(names.join('\n'));
module.exports=names;
