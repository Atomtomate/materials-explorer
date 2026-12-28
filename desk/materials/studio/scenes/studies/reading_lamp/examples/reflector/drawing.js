/* Actual lamp cross sections through the shade axis and displaced bulb.
   The same paths feed the small preview, seat details and enlarged view. */
(function(host){
  'use strict';
  const swatches={
    'shade':'#e2af6d','socket':'#66594d','socket.nut':'#c3834d',
    'shade.liner':'#bad0da','globe.neck':'#d6cab7','globe.keeper':'#e09851',
    'globe.envelope':'#8de1e0','bulb':'#f6df98'
  };
  const views={
    all:[-60,-43,120,67],
    lip:[-57.5,2.4,14,7.82],
    land:[-22.66,.84,7.2,4.02],
    lamp:[-26,-8.8,40,22.33],
    neck:[-18.2,-37.4,12,6.7]
  };
  function render(d,focus='all'){
    const [x,y,w,h]=views[focus],k=w/120;
    const path=Object.entries(d.section).map(([id,traces])=>{
      if(id==='bulb'&&traces.length===2)traces=traces.slice().reverse();
      return traces.map((q,i)=>{
      let colour=swatches[id];
      if(id==='bulb'&&traces.length>1)colour=i?'#f6df98':'#b4d7da';
      if(id==='shade'&&i>=2)colour='#8ebadb';
      return '<path fill="'+colour+'" stroke="#111a24" stroke-width="'+(.081*k)+'" d="M'+q.map(([a,b])=>a+','+(-b)).join('L')+'Z"/>';
    }).join('');}).join('');
    const [u,v]=d.offsetMm;
    let guides='<path stroke="#647c95" stroke-width="'+(.068*k)+'" stroke-dasharray="'+k*.89+' '+k*.98+'" d="M0 -52V21 M'+u+' -14V21"/>';
    guides+='<circle cx="'+u+'" cy="'+(-v)+'" r="'+(.49*k)+'" fill="#141f2b" stroke="#f8d093" stroke-width="'+(.11*k)+'"/>';
    return '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="670" role="img" aria-label="Measured section through both optical axes" viewBox="'+[x,y,w,h].join(' ')+'"><rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="#0c141f"/>'+path+guides+'</svg>';
  }
  if(typeof module!=='undefined')module.exports={render,views};
  else host.lampDrawing={render,views};
})(globalThis);
