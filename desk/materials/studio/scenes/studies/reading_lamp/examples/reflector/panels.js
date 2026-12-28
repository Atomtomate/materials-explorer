/* Ideal paths projected on actual photographs. Never sampled by the shader. */
(function(host){
  'use strict';
  const geometry={dense:['opal','dense'],plain:['opal','plain'],reed:['opal','reed']};
  const shots={dense:['opal','dense'],plain:['opal','plain'],reed:['sateen','flute']};
  const labels={dense:'More faces',plain:'Smooth die',reed:'Fine ribs'};
  const [x,y,w,h]=[393,529,572,299];
  const mark=(line,kind)=>{
    const d='M'+line.map(p=>p.join(',')).join('L');
    return '<path d="'+d+'" class="under '+kind+'"/><path d="'+d+'" class="'+kind+'"/>';
  };
  function render(frame,data,stem,label,active){
    const im=document.createElement('img');
    im.alt=label+' at dawn, right side of the shoulder';
    im.src='evidence/dawn-part-'+stem+'.webp';
    im.draggable=false;
    im.style.cssText='width:'+160800/w+'%;left:'+(-100*x/w)+'%;top:'+(-100*y/h)+'%';
    const caption=document.createElement('span');
    caption.textContent=label;
    const overlay=document.createElementNS('http://www.w3.org/2000/svg','svg');
    overlay.setAttribute('viewBox',[x,y,w,h].join(' '));
    overlay.setAttribute('aria-hidden','true');
    const light=data.paths.map((list,i)=>list.map(line=>mark(line,i?'narrow':'broad')).join('')).join('');
    overlay.innerHTML=mark(data.guide,'guide')+light;
    overlay.style.display=active?'block':'none';
    frame.replaceChildren(im,overlay,caption);
  }

  function show(trial,height){
    const r=geometry[trial].map(name=>host.lampWindows[name].find(r=>r.height===height));
    const on=document.getElementById('overlay').getAttribute('aria-pressed')==='true';
    const frames=document.querySelectorAll('#incidence .sample');
    r.forEach((v,i)=>render(frames[i],v,shots[trial][i],i?labels[trial]:'Original die',on));
    function sentence(i,light){
      const [a,b]=r.map(data=>data.paths[i].length);
      const n=['zero','one','two','three'];
      if(a===b)return 'Both dies show '+n[a]+' '+(a===1?'stretch':'stretches')+' of the '+light+'.';
      return 'The '+light+' goes from '+n[a]+' '+(a===1?'stretch':'stretches')+' to '+n[b]+'.';
    }
    const text=height===22.5?'Neither light is the first hit along this line. The bright brass still receives light from other directions.':
      sentence(0,'sky light')+' '+sentence(1,'narrow light');
    document.getElementById('hit-count').textContent=text;
    document.getElementById('overlay').textContent=on?'Hide paths':'Show paths';
  }
  host.showPanelHits=show;
})(globalThis);
