'use strict';
{
  const data = window.VitreousProfile;
  const trace = document.getElementById('trace');
  const profile = document.getElementById('profile');
  const input = trace.querySelector('input');
  const presets = [...trace.querySelectorAll('button[data-station]')];
  const {rows,stepUm,originUm} = data;
  const width = (rows.length-1)*stepUm;
  const top = Math.max(...rows.map(p=>p[2]))+120;
  const height = top-Math.min(...rows.map(p=>p[0]))+120;
  const thickness = rows.map(r=>r[2]-r[1]);
  const peak = thickness.indexOf(Math.max(...thickness));
  const xy = col=>rows.map((row,i)=>[i*stepUm,top-row[col]].join(','));
  const line = col=>'M'+xy(col).join(' L');
  const area = col=>line(col)+' L'+xy(col-1).reverse().join(' L')+' Z';
  profile.setAttribute('viewBox',[0,0,width,height].join(' '));
  profile.querySelector('#silver-path').setAttribute('d',area(1));
  profile.querySelector('#glass-path').setAttribute('d',area(2));
  profile.querySelector('#polished-edge').setAttribute('d',line(2));
  profile.querySelector('line').setAttribute('y2',height);
  input.max=rows.length-1;
  const index = label=>label==='peak'?peak:Math.round((Number(label)*1000-originUm)/stepUm);
  const mm = n=>(n/1000).toFixed(3).replace('-','−')+' mm';
  function measure(i){
    const [inside,cut,outside] = rows[i];
    const cobalt=mm(outside-cut),metal=mm(cut-inside),z=mm(originUm+i*stepUm);
    profile.querySelector('#cursor').setAttribute('transform','translate('+i*stepUm+',0)');
    const a=top-outside, b=top-cut;
    profile.querySelector('.caliper').setAttribute('d',
      'M -125 '+a+' H 125 M 0 '+a+' V '+b+' M -125 '+b+' H 125');
    trace.querySelector('#glass-mm').value=cobalt;
    trace.querySelector('#metal-mm').value=metal;
    trace.querySelector('#z-mm').value=z;
    input.value=i;
    input.setAttribute('aria-valuetext','Position '+z+', glass '+cobalt+', silver '+metal);
    for(const button of presets)button.setAttribute('aria-pressed',i===index(button.dataset.station));
  }
  input.oninput=()=>measure(Number(input.value));
  for(const button of presets)button.onclick=()=>measure(index(button.dataset.station));
  measure(index('2.1'));
  trace.hidden=false;
}
