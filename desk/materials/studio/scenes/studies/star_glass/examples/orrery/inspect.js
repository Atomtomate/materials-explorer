(() => {
  'use strict';
  const evidence=window.starEvidence;
  const frames=window.orbitPhotos.frames;
  const $=id=>document.getElementById(id);
  const items=attr=>Array.from(document.querySelectorAll('[data-'+attr+']'));
  const mark=(attr,key)=>{
    for(const node of items(attr))node.setAttribute('aria-pressed',String(node.getAttribute('data-'+attr)===key));
  };
  const photos=name=>evidence[name+'-0615-off-fan'];
  let image='almanac',spot='panel';
  const panel=photos('no-vault'),linked=photos('almanac');
  const descriptions={
    held:['Original pair','The original light fills the bead. Choose Linked or select a point to inspect the smaller emitter and its folded mirror.'],
    almanac:['Linked stars',panel?'Choose a point, then switch the overhead panel off and on. Only this light changes.':'Select a point to see where a ray goes inside the bead. The eye, room and exposure stay fixed.'],
    'no-vault':['One panel off','Only the large overhead panel is off in this diagnostic. The hidden source inside the star is still on. The whole instrument receives less light.']
  };
  const reading={
    core:'The mirror returns this ray to the hot core.',
    panel:'This path misses the small core and points towards the overhead light.',
    both:'The path crosses the core and also reaches the panel.',
    between:'The gap in the upper fan lies in the shadow of the lip.'
  };
  function cut(name){
    const src=window.starSections[name],s=$('path-plate');
    s.replaceChildren();
    s.setAttribute('data-point',name);
    const desc={
      core:'The reflected ray crosses the hidden white core. It misses the large panel.',
      panel:'This section lies outside the luminous volume. The mirror also points through a second sky light here. Only the overhead panel is switched in the test.',
      both:'The reflected ray crosses the core and continues towards the room lights. Both can add brightness.',
      between:'A metal shade intercepts the return '+(src.stop||0).toFixed(2)+' mm beyond the exit. It leaves a dark gap between the rays.'
    }[name];
    s.setAttribute('aria-label','A measured section through the selected ray. '+desc);
    const caption=$('path-caption');
    caption.textContent=desc+' The section is '+Math.abs(src.offset).toFixed(2)+' mm from the centre of the bead.';
    const node=(kind,attrs={},text=null)=>{
      const elem=document.createElementNS(s.namespaceURI,kind);
      for(const [a,b] of Object.entries(attrs))elem.setAttribute(a,b);
      if(text!==null)elem.textContent=text;
      s.append(elem);
      return elem;
    };
    const screen=([x,y])=>[141+19.5*x,142-19.5*y];
    const command=points=>'M'+points.map(pair=>pair.join(',')).join('L');
    const fill={glass:['#102c4a','#80b6db'],halo:['#205885','#5495be'],core:['#fff8df','#fff8df'],mirror:['#dd9b47','#ffe0a6']};
    for(const [key,[body,edge]] of Object.entries(fill)){
      const section=src.layers[key];
      if(!section)continue;
      node('path',{'data-layer':key,d:section.map(path=>command(path.map(screen))+'Z').join(' '),
                    fill:body,stroke:edge,'stroke-width':key==='mirror'?0.8:1.3,'fill-rule':'evenodd'});
    }
    const coords=src.local.map(screen);
    for(let i=0;i<2;i++){
      const colour=i?'#ffcd82':'#c6ebff';
      const [a,b]=coords.slice(i,i+2);
      const angle=Math.atan2(b[1]-a[1],b[0]-a[0])*180/Math.PI;
      const at=a.map((c,k)=>c+(b[k]-c)*.64);
      node('path',{d:command([a,b]),fill:'none',stroke:'#0b1722','stroke-width':4});
      node('path',{d:command([a,b]),fill:'none',stroke:colour,'stroke-width':2.1});
      node('path',{d:'M-5,-4L6,0L-5,4Z',fill:colour,stroke:'#101720','stroke-width':.55,
        transform:'translate('+at.join(' ')+') rotate('+angle+')'});
    }
    const label=(x,y,n)=>{
      const gold=n>1;
      node('circle',{cx:x,cy:y,r:10,fill:gold?'#fbd295':'#d0ecff',stroke:'#07101c','stroke-width':1});
      node('text',{x,y:y+5,'font-size':15,'font-weight':600,fill:'#07101c','text-anchor':'middle'},String(n));
    };
    const names=['From eye','Mirror','Exit face'];
    coords.forEach(([x,y],i)=>{
      const yy=y+(i===1?22:-18);
      const xx=x+(i===1?0:i===0?-10:11);
      node('path',{d:command([[x,y],[xx,yy]]),fill:'none',stroke:'#dddfdb'});
      node('circle',{cx:x,cy:y,r:3.3,fill:'#fdf2d8',stroke:'#101720','stroke-width':1.4});
      label(xx,yy,i+1);
      const row=90+i*37;
      label(300,row,i+1);
      node('text',{x:320,y:row+6,'font-size':19,fill:'#e5edf6'},names[i]);
    });
    node('text',{x:289,y:45,'font-size':15,'letter-spacing':'1.4',fill:'#adc1d2'},'RAY TRACE');
    node('path',{d:'M290,222V231M290,227H368M368,222V231',stroke:'#adc1d2','stroke-width':1.4});
    node('text',{x:290,y:252,'font-size':17,fill:'#c0d0e0'},'4 mm');
  }
  function showFan(){
    const view=photos(image),old=image==='held';
    const [title,note]=descriptions[image];
    mark('fan',image);
    mark('spot',spot);
    $('inside').src=view.file;
    $('inside-link').href=view.file;
    $('inside').alt='The blue star at 18×. '+title+'.';
    $('inside-title').textContent=title;
    $('inside-note').textContent=note;
    const focus=spot==='none'?[528,464]:linked.choices[spot].location;
    $('patch-locus').textContent=spot==='none'?'Centre':'x '+focus[0]+' · y '+focus[1];
    for(const crop of items('fan-patch')){
      const frame=photos(crop.dataset.fanPatch);
      crop.hidden=!frame;
      if(!frame)continue;
      const img=crop.querySelector('img');
      crop.href=img.src=frame.file;
      img.style.transform='translate('+(-focus[0]-.5)+'px,'+(-focus[1]-.5)+'px)';
    }
    const ring=$('sight');
    $('fan-find').hidden=old;
    ring.hidden=old||spot==='none';
    $('inner-plate').hidden=ring.hidden;
    if(!ring.hidden)cut(spot);
    const info=$('inside-score');
    if(ring.hidden){
      info.textContent='Each marker locates a 5 × 5 pixel sample. The positions come from the shape of the optics. Open the full image for the unmarked view.';
    }else{
      const a=linked.choices[spot],b=panel?panel.choices[spot]:photos('held').choices[spot];
      const [x,y]=a.location;
      ring.style.left=100*(x+.5)/view.width+'%';
      ring.style.top=100*(y+.5)/view.height+'%';
      info.textContent=reading[spot]+' The median of the 5 × 5 patch is '+Math.round(a.luma)+ (panel?' with the panel on and '+Math.round(b.luma)+' with it off, out of 255.':' out of 255. The same spot in the original measures '+Math.round(b.luma)+'.');
    }
  }
  if(linked&&photos('held')){
    document.querySelector('[data-fan="no-vault"]').hidden=!panel;
    document.querySelector('.patches').classList.toggle('paired',!panel);
    $('fan').hidden=false;
    $('show-fan').hidden=false;
    for(const button of items('fan'))button.onclick=()=>{image=button.dataset.fan;showFan();};
    for(const button of items('spot'))button.onclick=()=>{spot=button.dataset.spot;if(image==='held' && spot!=='none')image='almanac';showFan();};
    showFan();
  }
  if(panel&&panel.edge){
    const trace=panel.edge;
    const plot=$('edge-profile'),range=$('edge-distance');
    const on='#92dcff',off='#ffd18a',labels='#c2d1e5';
    const scale=i=>43+i*7.48,level=y=>145-y*.50;
    const element=(type,props,text='')=>{
      const el=document.createElementNS(plot.namespaceURI,type);
      for(const [k,v] of Object.entries(props))el.setAttribute(k,v);
      if(text!=='')el.textContent=text;
      plot.append(el);
      return el;
    };
    for(const n of [0,128,255]){
      const y=level(n);
      element('path',{d:'M43,'+y+'H417',stroke:'#324358'});
      element('text',{x:35,y:y+5,'font-size':15,'text-anchor':'end',fill:labels},String(n));
    }
    const edgeX=scale(24.5);
    element('path',{d:'M'+edgeX+',12V148',stroke:'#d7dbe6','stroke-width':1.4,'stroke-dasharray':'4 4'});
    for(const [x,anchor,title] of [[43,'start','Above'],[edgeX,'middle','Edge'],[417,'end','Below']]){
      element('text',{x,y:169,'text-anchor':anchor,fill:labels,'font-size':16},title);
    }
    for(const [v,c] of [[trace.lit,on],[trace.dark,off]]){
      const shape=v.map((n,k)=>[scale(k),level(n)].join(',')).join(' ');
      element('polyline',{points:shape,fill:'none',stroke:c,'stroke-width':2.6,'stroke-linejoin':'round'});
    }
    const mark=(v,c,site,name,key)=>{
      const link=$(site),img=link.querySelector('img'),spot=link.querySelector('span');
      img.src=link.href=photos(name).file;
      const dot=element('circle',{r:5.2,stroke:'#0b1425','stroke-width':1.8,fill:c});
      return (id,delta)=>{
        dot.setAttribute('cx',scale(id));dot.setAttribute('cy',level(v[id]));
        $(key).textContent=Math.round(v[id]);
        // The middle column is x625. The two endpoints are (615,499) and (635,505).
        const dy=trace.first[0]+delta-502;
        const slope=(trace.first.at(-1)-trace.first[0])/(trace.columns.at(-1)-trace.columns[0]);
        spot.style.transform='translate(-11px,'+(dy-.8)+'px) rotate('+Math.atan(slope)+'rad)';
      };
    };
    const a=mark(trace.lit,on,'edge-light','almanac','edge-lit');
    const b=mark(trace.dark,off,'edge-dark','no-vault','edge-dim');
    function read(){
      const delta=Number(range.value),i=trace.offset.indexOf(delta);
      a(i,delta);b(i,delta);
      const where=delta===0?'First row inside':delta<0?(-delta)+' px above':delta+' px below';
      $('edge-value').textContent=where;
      range.setAttribute('aria-valuetext',where+'. Panel on '+Math.round(trace.lit[i])+', off '+Math.round(trace.dark[i])+'.');
    }
    range.addEventListener('input',read);
    $('edge').hidden=false;
    $('edge-link').hidden=false;
    read();
  }
  let light='0615-off',view='pair',endSize='native',endFocus='end';
  const originalTitle=$('tip-title').textContent,originalText=$('tip-text').textContent;
  const trial=()=>evidence['terminal-'+light+'-'+view];
  function showTip(){
    const b=trial(),a=frames['almanac-'+light+'-'+view];
    mark('terminal',view);
    mark('end-light',light);
    const size=view==='pair'?'native':endSize;
    $('terminal-size').hidden=view==='pair';
    mark('end-size',size);
    const phone=size==='390',glint=view==='pair'&&endFocus!=='end';
    const upper=endFocus==='return';
    const levels=upper?(light==='0000-on'?[17,79]:[48,97]):(light==='0000-on'?[46,28]:[116,72]);
    $('tip-title').textContent=glint?(upper?'A second image of the light':'A glint from the old link'):originalTitle;
    $('tip-text').textContent=glint?'Look between the marks. A cut at the right edge of the crystal acts as a mirror. The changed fitting brings the little blue light into view higher up and takes the bridge out of view below.':originalText;
    $('terminal-focus').hidden=view!=='pair';
    $('ghost-proof').hidden=!glint;
    mark('end-focus',endFocus);
    document.querySelector('.tip-layout').classList.toggle('phone',phone);
    const c=[482,262.625];
    for(const [role,data] of [['fixed',a],['turned',b]]){
      const site=$('tip-'+role),photo=site.querySelector('img');
      site.href=photo.src=data.file;
      photo.alt=(role==='fixed'?'Original fitting. ':'Angled fitting. ')+(glint?'Shoulder of the crystal beyond the last point.':'Last blue point beside the reflected panel.');
      const marker=site.querySelector('.tip-mark');
      marker.hidden=!glint;
      if(glint){
        // A 6x display enlargement. No change to illumination or contrast.
        const row=upper?670.5:698.5;
        photo.style.width=(data.width*6)+'px';
        photo.style.height=(data.height*6)+'px';
        photo.style.transform='translate(-7992px,'+(-6*row)+'px)';
        marker.style.transform='translate('+(upper?39:9)+'px,-1px)';
        continue;
      }
      if(phone){
        photo.style.removeProperty('width');
        photo.style.removeProperty('height');
        photo.style.removeProperty('transform');
        continue;
      }
      photo.style.width=data.width+'px';
      photo.style.height=data.height+'px';
      const [dx,dy]=c.map((component,i)=>(data.rect[i]-component)*data.factor);
      photo.style.transform='translate('+dx+'px,'+dy+'px)';
    }
    const before=b.original[size].separation,after=b.terminal[size].separation;
    const note=phone?'Measured at 390 px. The views fit narrower screens.':'Native crops, one source pixel per CSS pixel.';
    const short=b.span.terminal[size][0],long=b.span.original[size][0];
    const distance=span=>span.toFixed(span<10?2:1);
    $('end-score').textContent=note+' The dip in brightness between the point and the reflected patch changes from '+Math.round(before)+' to '+Math.round(after)+' levels out of 255. The last span shortens from '+distance(long)+' to '+distance(short)+'\u00a0px.';
    if(glint){
      $('end-score').textContent='At this pixel the original brightness changes from '+levels[0]+' to '+levels[1]+' out of 255. This is a sixfold enlargement of the 6× frames at their original contrast.';
    }
    $('tip-choice').href='data:application/json;charset=utf-8,'+encodeURIComponent(JSON.stringify(b.defaults['star-glass'],null,2)+'\n');
  }
  if(trial()){
    $('terminal').hidden=false;
    $('show-tip').hidden=false;
    $('terminal-light').hidden=!evidence['terminal-0000-on-pair'];
    for(const button of items('terminal'))button.onclick=()=>{view=button.dataset.terminal;showTip();};
    for(const button of items('end-light'))button.onclick=()=>{light=button.getAttribute('data-end-light');showTip();};
    for(const button of items('end-focus'))button.onclick=()=>{endFocus=button.dataset.endFocus;showTip();};
    for(const button of items('end-size'))button.onclick=()=>{endSize=button.getAttribute('data-end-size');showTip();};
    showTip();
  }
  const density=key=>{
    mark('density',key);
    for(const choice of ['pair','fan']){
      const a=$('density-'+choice);
      const ref=choice==='pair'?frames[key+'-0615-off-pair']:photos(key);
      a.href=a.querySelector('img').src=ref.file;
    }
    const selected=key==='almanac';
    $('density-title').textContent=selected?'Look at the lower rays':'A broad luminous centre';
    $('density-result').textContent=selected
      ?'The lower fan survives. Inside the glass ball, the bright areas in the native photographs overlap by 94.7%. The narrowest upper rays change more than the broad lower reflection.'
      :'The old light stays nearly white in the middle even at higher resolution. The bright areas inside the glass ball overlap by 97.7%.';
  };
  if(linked&&photos('held')){
    for(const button of items('density'))button.onclick=()=>density(button.dataset.density);
    density('almanac');
  }
  const inlet=window.starInlet;
  if(inlet){
    const stages={
      all:{cx:-1.9,cy:7.55,scale:20,bar:5,title:'From the dish to the glass',
        text:'The pale blue fibre runs from a plug in the dish to a socket beneath the light. The centre of the bead is 15 mm from the foot. The new angle moves it 3.92 mm, with the original inlet still in place.'},
      foot:{cx:0,cy:.06,scale:123,bar:1,title:'Where the fibre enters the plug',
        text:'The end of the fibre sits inside the blue plug. Its shortest measured engagement increases from 0.019 to 0.034 mm as the face turns. The angled stem still clears the opening in the dish by at least 0.47 mm. This models an embedded end. Bond strength remains untested.'},
      cup:{cx:0,cy:-.24,scale:102,bar:1,title:'The socket under the light',
        text:'The metal cup flares around the glass. The stem reaches into the glass through its centre. Both move together. The smaller blue and white shapes are the two luminous layers. This closer view centres on the bead in each fitting.'}
    };
    const colours={dish:['#172943','#7e97b4'],inlet:['#245782','#69a4cd'],glass:['#102e4c','#8abde1'],
      veil:['#2873a1','#6fc6ef'],centre:['#f5f6e5','#fff'],stem:['#8bcdf3','#b7e5ff'],cup:['#857764','#e6d7b4']};
    const draw=(key,id)=>{
      const svg=$(key+'-plot'),opt=stages[id],data=inlet[key];
      const add=(name,attrs,content=null)=>{
        const el=document.createElementNS(svg.namespaceURI,name);
        for(const [a,b] of Object.entries(attrs))el.setAttribute(a,b);
        if(content!==null)el.textContent=content;
        svg.append(el);
      };
      const cx=opt.cx+(id==='cup'?data.centre[0]:0),cy=opt.cy+(id==='cup'?data.centre[1]:0);
      const project=([x,y])=>[(150+(x-cx)*opt.scale).toFixed(3),(185-(y-cy)*opt.scale).toFixed(3)];
      svg.setAttribute('aria-label',(key==='angled'?'Angled end. ':'Original end. ')+opt.title+'. Scale bar '+opt.bar+' mm.');
      svg.setAttribute('data-inlet-view',id);
      svg.replaceChildren();
      for(const row of key==='angled'?[...inlet.straight.pieces.slice(0,2),...data.pieces]:data.pieces){
        if(id==='cup' && ['dish','inlet'].includes(row.role))continue;
        if(id==='foot' && !['dish','inlet','stem'].includes(row.role))continue;
        const [fill,stroke]=colours[row.role];
        const d=row.loops.map(loop=>'M'+loop.map(project).join('L')+'Z').join(' ');
        add('path',{d,fill,stroke,'fill-rule':'evenodd','stroke-width':id==='all'?0.95:1.75,
          'stroke-linejoin':'round','data-inlet-part':row.role});
      }
      add('rect',{x:0,y:370,width:300,height:60,fill:'#091523'});
      const end=40+opt.bar*opt.scale;
      add('path',{d:'M40 391v18m0 -9H'+end+'m0 -9v18',stroke:'#c3d7e8','stroke-width':2,fill:'none'});
      add('text',{x:248,y:408,fill:'#e5edf6','font-size':24,'text-anchor':'middle'},opt.bar+' mm');
    };
    const select=id=>{
      mark('inlet',id);
      for(const key of ['straight','angled'])draw(key,id);
      $('inlet-title').textContent=stages[id].title;
      $('inlet-text').textContent=stages[id].text;
    };
    $('inlet').hidden=false;
    $('inlet-photo').hidden=!trial();
    for(const button of items('inlet'))button.onclick=()=>select(button.dataset.inlet);
    select('all');
  }
  if(window.StarGlassSeat){
    // Use the uncut flinqué control. The earlier inspection also contains a
    // recut, whose contact surfaces are deliberately different.
    const reference=window.StarGlassSeat.control,root=$('number-shape');
    let which='2',fill='seated';
    const name=['Slope of 4','Stem of 4','Left of 0','Right of 0'];
    const s=0.395,radius=window.StarGlassSeat.datum*1000;
    const node=(tag,attrs,txt='')=>{
      const n=document.createElementNS(root.namespaceURI,tag);
      for(const [k,v] of Object.entries(attrs))n.setAttribute(k,v);
      n.textContent=txt;
      root.append(n);
    };
    function section(){
      root.replaceChildren();
      const p=Number(which),live=fill==='seated';
      const [,,cx,,height,thick,bed,blue]=reference.widths[p];
      const origin=radius-Math.sqrt(radius*radius-cx*cx);
      const x=u=>270+(u-cx)*s,y=v=>43+(v-origin)*s;
      const pts=row=>row.map(([u,v])=>x(u).toFixed(2)+','+y(v).toFixed(2)).join(' ');
      const line=(d,stroke,w=1.5)=>node('path',{d,stroke,'stroke-width':w,fill:'none'});
      const label=(x,y,text,fill='#dceaff',size=21)=>node('text',{x,y,fill,'font-size':size,'text-anchor':'middle'},text);
      const profiles=pts(reference.glass),metal=pts(reference.metal);
      node('path',{d:'M'+metal+'L3400 375H-4400Z',fill:'#b1c3d6','data-zone':'silver'});
      node('path',{d:'M'+profiles+'L'+pts([...reference.metal].reverse())+'Z',fill:'#124078','data-zone':'blue'});
      line('M'+metal,'#f9fcff',1.8);
      line('M'+profiles,'#8bc9fc',1.4);
      if(live){
        for(const loop of reference.ivory)node('polygon',{points:pts(loop),fill:'#f8e9d2','data-zone':'ivory'});
      }
      label(270,27,name[p]+'    /    '+(live?'Seated':'Empty'), '#c9dbeb',20);
      line('M260 '+(43+bed*s)+'h20m-10 0V'+(43+(bed+blue)*s)+'m-10 0h20','#c5dcf3');
      // Keep the text clear of the vertical dimension line.
      node('rect',{x:152,y:142,width:236,height:57,fill:'#124078'});
      label(270,162,'Cobalt glass','#d5ecff',21);
      label(270,190,(blue/1000).toFixed(3)+' mm','#fff3dc',24);
      label(270,308,'Machined silver','#101c2d');
      if(live)label(270,43+(height+thick/2)*s+7,'Enamel','#282117',19);
      const x0=33,x1=33+200*s;
      line('M'+x0+' 204v14m0 -7H'+x1+'m0 -7v14','#e6f4ff',1.9);
      label((x0+x1)/2,239,'0.2 mm','#dfecff',18);
      const result=(live?'The white fill is '+Math.round(thick)+' µm thick. Its face sits '+Math.round(height)+' µm below the local surface.':'The empty floor is '+Math.round(bed)+' µm below the local surface.')+
        ' At the middle of this stroke, '+(blue/1000).toFixed(3)+' mm of blue glass separates the floor from the silver.';
      $('number-read').textContent=result;
      root.setAttribute('aria-label',name[p]+'. '+result);
      mark('stroke',which);mark('letter',fill);
    }
    for(const node of items('stroke'))node.onclick=()=>{which=node.dataset.stroke;section();};
    for(const node of items('letter'))node.onclick=()=>{fill=node.dataset.letter;section();};
    $('numerals').hidden=false;
    section();
  }
  function show(){
    const key=location.hash.slice(1);
    if(key==='shoulder'&&trial()){
      $('terminal').open=true;
      view='pair';endFocus='return';
      if(evidence['terminal-0000-on-pair'])light='0000-on';
      showTip();$('terminal').scrollIntoView();
      return;
    }
    if(key==='terminal'&&trial()&&endFocus!=='end'){endFocus='end';showTip();}
    if(!['fan','terminal','inlet','density','edge','numerals'].includes(key))return;
    if(key==='density'||key==='edge')$('fan').open=true;
    if($(key).hidden)return;
    $(key).open=true;
    $(key).scrollIntoView();
  }
  addEventListener('hashchange',show);
  show();
})();
