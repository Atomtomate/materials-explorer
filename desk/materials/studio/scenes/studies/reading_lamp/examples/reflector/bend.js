/* One line along the narrow light reflected in the brass, room scale 6×. */
(function(host){
  'use strict';
  const latest=host.sweepLight?.broadgold;
  function draw(compare='faircovehand',show=true){
    const labels={cut:'First satin',faircovehand:'Fair curve',arcguard:'Early return',arcgold:'Burnished return',broadgold:'Continuous curve'};
    const frames=document.querySelectorAll('#bend .sample');
    const [x,y,w,h]=[675,585,366,302];
    const heights=[];
    [compare,latest?'broadgold':'arcguard'].forEach((key,i)=>{
      const {rows}=host.bentLight[key]||host.sweepLight[key];
      const peak=rows.reduce((a,b)=>a[1]+a[3]>b[1]+b[3]?a:b);
      const middle=([z,u,v,U,V])=>[(u+U)/2,(v+V)/2];
      const trace='M'+rows.map(line=>middle(line).join(',')).join('L');
      const [u,v]=middle(peak);
      heights.push(latest?(u-middle(rows[0])[0]).toFixed(1):peak[0].toFixed(2));
      const frame=frames[i];
      if(frame.dataset.name!==key){
        const picture=document.createElement('img');
        picture.alt=labels[key]+', right shoulder at dawn';
        picture.draggable=false;
        picture.src='evidence/dawn-part-'+key+'.webp';
        picture.style.cssText='width:'+160800/w+'%;left:'+(-100*x/w)+'%;top:'+(-100*y/h)+'%';
        const overlay=document.createElementNS('http://www.w3.org/2000/svg','svg');
        overlay.setAttribute('viewBox',[x,y,w,h].join(' '));
        overlay.setAttribute('aria-hidden','true');
        overlay.innerHTML='<path class="under" d="'+trace+'"/><path class="broad" d="'+trace+'"/>'+
          '<circle cx="'+u+'" cy="'+v+'" r="5.5" fill="#ffd28a" stroke="#101924" stroke-width="2"/>';
        const title=document.createElement('span');
        title.textContent=labels[key];
        frame.replaceChildren(picture,overlay,title);
        frame.dataset.name=key;
      }
      frame.querySelector('svg').style.display=show?'block':'none';
    });
    document.getElementById('bend-value').textContent=heights.join(' → ')+(latest?' px':' mm');
  }
  function init(){
    if(!host.bentLight)return;
    const panel=document.getElementById('bend');
    const button=document.getElementById('path-view');
    const compare=document.getElementById('curve-view');
    if(latest){
      const option=document.createElement('option');
      option.value='arcgold';
      option.textContent='Burnished return';
      compare.prepend(option);
      compare.value=option.value;
      const brief=panel.querySelector('.key p');
      brief.textContent='Trace the light up from its lower end. The dot marks the point farthest to the right. The numbers show the distance it travels rightwards from the start, in the full 6× image.';
    }
    const replot=()=>draw(compare.value,button.getAttribute('aria-pressed')==='true');
    compare.addEventListener('change',replot);
    button.addEventListener('click',()=>{
      const active=button.getAttribute('aria-pressed')!=='true';
      button.setAttribute('aria-pressed',String(active));
      button.textContent=active?'Hide centreline':'Show centreline';
      replot();
    });
    replot();
    panel.hidden=false;
  }
  init();
})(globalThis);
