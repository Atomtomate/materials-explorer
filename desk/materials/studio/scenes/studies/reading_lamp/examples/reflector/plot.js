/* The abscissa is a meridian angle about the bell, relative to the eye.
   The ordinate is a mirror direction in that same frame. */
(function(host){
  'use strict';
  function draw(rows,trial,h,small=false){
    const read=name=>rows[name].find(r=>r.height===h);
    const [a,b]=['opal',trial].map(read);
    const [w,H]=small?[530,332]:[840,346];
    const left=small?65:67,top=39,xEnd=w-28,yEnd=H-38;
    const px=x=>left+(x+60)*(xEnd-left)/120;
    const py=y=>yEnd-(y+180)*(yEnd-top)/360;
    const ink='#b5c5d6',gold='#e2af6d',ice='#8edcdb';
    const degrees=k=>String(k).replace('-','−')+'°';
    const text=(x,y,label,anchor='middle')=>'<text x="'+x+'" y="'+y+'" text-anchor="'+anchor+'" fill="'+ink+'">'+label+'</text>';
    let svg='<svg xmlns="http://www.w3.org/2000/svg" width="'+w+'" height="'+H+'" viewBox="0 0 '+w+' '+H+
            '" role="img" aria-label="Reflected azimuth at '+h+' mm. Original '+a.reversals+' reversals. Selected '+b.reversals+' reversals.">';
    svg+=text(left,21,'Reflected azimuth','start');
    function rule(x,y,u,v,main){
      return '<path d="M'+x+','+y+' L'+u+','+v+'" stroke="'+(main?'#516779':'#263442')+'"/>';
    }
    for(const n of [-180,-90,0,90,180]){
      svg+=rule(px(-60),py(n),px(60),py(n),!n);
      svg+=text(left-10,py(n)+5,degrees(n),'end');
    }
    for(const n of [-60,-30,0,30,60]){
      svg+=rule(px(n),py(-180),px(n),py(180),!n);
      svg+=text(px(n),yEnd+25,degrees(n));
    }
    function line(row,stroke,name){
      let point=(v,i)=>px(row.startDeg+i*row.stepDeg).toFixed(2)+','+py(v).toFixed(2);
      let d=row.azimuthDeg.map(point);
      let path='<path class="datum '+name+'" stroke="'+stroke+'" d="M'+d.join('L')+'"/>';
      if(name==='original'){
        const v=row.azimuthDeg;
        for(let i=1;i<v.length-1;i++){
          if((v[i]-v[i-1])*(v[i+1]-v[i])<0){
            let [x,y]=d[i].split(',');
            path+='<circle cx="'+x+'" cy="'+y+'" r="'+(small?3.5:3)+'" fill="'+stroke+'"/>';
          }
        }
      }
      return path;
    }
    svg+=line(a,gold,'original')+line(b,ice,trial)+'</svg>';
    return {svg,counts:[a.reversals,b.reversals],samples:[a.samples,b.samples]};
  }
  if(typeof module!=='undefined')module.exports={draw};
  else host.lampRaysPlot=draw;
})(globalThis);
