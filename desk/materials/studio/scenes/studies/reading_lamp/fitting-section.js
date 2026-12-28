(() => {
  'use strict';
  const data = window.lampSection;
  if (!data) return;
  const rows = data.rows;
  const at = id => document.getElementById(id);
  const input = at('probe'), chart = at('meridian');
  const end = rows.length - 1;
  input.max = end;
  const x = r => (320 + 100*r[0]).toFixed(2);
  // Remove only the linear slope of the nominal cone. Both axes keep
  // the same scale. The points are mesh intersections in local mm.
  const y = (r,k) => (63 - 100*(r[k] - (51 - .25*(r[0] - 1.6)))).toFixed(3);
  const trace = (points,k) => points.map(r=>x(r)+' '+y(r,k)).join('L');
  for(const [name,outside,inside] of [['wall',2,1],['back',3,2],['blue',4,3],['gold',6,5]]){
    const active = rows.filter(r=>r[outside]!==null);
    const path='M'+trace(active,outside)+'L'+trace([...active].reverse(),inside)+'Z';
    at('section-'+name).setAttribute('d',path);
  }
  at('section-profile').setAttribute('d','M'+trace(rows,4));
  function display(index) {
    input.value = index;
    const r=rows[Number(input.value)];
    const mark = r[5]!==null;
    const mm = n => n.toFixed(3) + ' mm';
    const place = r[0]===0 ? 'Midpoint' : (r[0]>0?'+':'−') + Math.abs(r[0]).toFixed(2) + ' mm';
    at('section-line').setAttribute('d','M'+x(r)+' 1 V163');
    at('station').textContent=place;
    at('peak').textContent=mark?mm(r[6]-r[4]):'—';
    at('vitreous').textContent=mm((mark?r[5]:r[4])-r[3]);
    at('foil').textContent=mm(r[3]-r[2]);
    at('support').textContent=mm(r[2]-r[1]);
    input.setAttribute('aria-valuetext',place + (mark?', under the star':', outside the star'));
  }
  let drag;
  function walk(e) {
    if(e.pointerId!==drag)return;
    const box=chart.getBoundingClientRect();
    display(Math.round((e.clientX-box.left)*end/box.width));
  }
  chart.addEventListener('pointerdown', e=>{
    if(!e.isPrimary || e.button!==0)return;
    chart.setPointerCapture(e.pointerId);
    drag=e.pointerId;
    input.focus({preventScroll:true});
    walk(e);
  });
  chart.addEventListener('pointermove',walk);
  chart.addEventListener('lostpointercapture',()=>{drag=undefined;});
  input.addEventListener('input',()=>display(+input.value));
  display(end/2);
  at('section').hidden=false;
})();
