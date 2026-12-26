'use strict';
(() => {
  const {fidelity,native,resolved,editorLinks} = window.studyEvidence;
  const $ = (selector,root=document) => root.querySelector(selector);
  const all = selector => [...document.querySelectorAll(selector)];
  const settings = {window:'Window bench',platform:'Railway platform'};
  const lights = {window:'Cool daylight',platform:'Warm steam'};
  const descriptions = {
    window:'On the oak bench, next to the window.',
    platform:'Two brackets hold the panel on the iron rail.'
  };
  const names = Object.keys(settings);
  const query = new URLSearchParams(location.search);
  const modes = ['workflow','setting','light','design'];
  let mode = modes.includes(query.get('compare')) ? query.get('compare') : 'workflow';
  let setting = names.includes(query.get('setting')) ? query.get('setting') : 'platform';
  let light = names.includes(query.get('light')) ? query.get('light') : setting;
  let detail = 'dial', frames = [], reference = setting;
  const modal = $('#viewer');
  const press = (button,on) => button.setAttribute('aria-pressed',String(on));

  function nativeView(place,rig,title,subtitle,variant=false) {
    const id = variant ? 'ruby-'+place : 'native-'+place+(place===rig ? '' : '-'+rig);
    return {title,subtitle,file:id+'.png',report:native[id],kind:'native',rig};
  }
  function comparison() {
    reference = mode==='setting' ? light : setting;
    const a = native['native-'+setting];
    switch(mode) {
      case 'workflow':
        return {
          frames:[
            nativeView(setting,setting,'Native 3D',descriptions[setting]),
            {title:'AI refinement',subtitle:'The original preview guided this image edit.',file:'ai-'+setting+'.png',kind:'ai',rig:setting}
          ],
          text:'Both scenes look plausible. The native build keeps the 65% reading and 75% amber lamp power in the design. The AI edit redraws small markings and changes the apparent brightness of the lens.'
        };
      case 'setting':
        return {
          frames:names.map(place=>nativeView(place,light,settings[place],descriptions[place])),
          text:`The same ${a.panel.pieces} panel parts move between supports under the ${lights[light].toLowerCase()} preset. The camera and both instrument mounts stay fixed. Local lights such as the railway lanterns stay with their setting.`
        };
      case 'light':
        return {
          frames:names.map(rig=>nativeView(setting,rig,lights[rig],rig==='window' ?
            'Soft window light with clear air.' : 'The backlight catches the suspended mist.')),
          text:'Only the light and air preset changes in the design. Reflections, contrast and apparent brightness shift even though the lamp still receives 75% power.'
        };
      case 'design':
        return {
          frames:[
            nativeView(setting,setting,'Brass & amber','65% reading · 75% lamp power'),
            nativeView(setting,setting,'Copper & ruby','38% reading · 35% lamp power',true)
          ],
          text:'A separate editable design changes four values — shared alloy, gauge reading, lens colour and lamp power. Both housings inherit the new finish. The original 22 locks stay intact in the master.'
        };
    }
  }

  function show() {
    const view = comparison();
    frames = view.frames;
    for (const b of all('[data-mode]')) press(b,b.dataset.mode===mode);
    const placement = mode==='setting';
    $('#sets').setAttribute('aria-label',placement ? 'Light and air' : 'Setting');
    for (const b of all('[data-set]')) {
      press(b,b.dataset.set===(placement ? light : setting));
      b.textContent = (placement ? lights : settings)[b.dataset.set];
    }
    frames.forEach((frame,i)=>{
      const el = $(i===0 ? '#a' : '#b');
      const img = $('img',el);
      img.src = frame.file;
      img.alt = frame.title+' · '+frame.subtitle;
      $('.full',el).setAttribute('aria-label','Enlarge '+frame.title);
      $('h2',el).textContent = frame.title;
      $('p',el).textContent = frame.subtitle;
      $('a',el).href = frame.file;
      $('a',el).setAttribute('aria-label','Download '+frame.title+' PNG');
    });
    $('#take').textContent = view.text;
    values();
    inspect();
  }

  function values() {
    const records=frames.map(f=>{
      if(f.kind==='ai')return null;
      const doc=resolved[(f.file.startsWith('ruby-')?'ruby-':'')+f.rig];
      const v=doc.values;
      return [
        ['Placement',settings[f.report.setting]],['Reading',v['gauge.reading']+'%'],
        ['Shared alloy',v['materials.alloy']],['Lens',v['lamp.lens']],
        ['Lamp power',Math.round(100*v['lamp.power'])+'%'],['Wear',v['materials.wear']],
        ['Roughness',v['materials.roughness']],['Light preset',v['environment.id']],
        ['Azimuth',v['light.azimuthDeg']+'°'],['Elevation',v['light.elevationDeg']+'°'],
        ['Key power',v['light.power']],['Source size',v['light.sizeMm']+' mm'],
        ['Temperature',v['light.kelvin']+' K'],['Fill',v['light.fill']],
        ['Haze density',v['medium.density']],['Locked fields',doc.locks.length],
        ['Render seed',f.report.seed]
      ];
    });
    $('#settings caption').textContent=records[1] ?
      'Values after inheritance. A diamond marks a difference. Placement is set separately from the design.' :
      'These values drove the 3D render. The AI edit used the flat preview as a reference.';
    const columns=all('#settings thead th');
    frames.forEach((f,i)=>columns[i+1].textContent=f.title);
    const body=$('#settings tbody');
    body.replaceChildren();
    records[0].forEach(([name,a],i)=>{
      const row=body.insertRow(),label=document.createElement('th');
      label.scope='row';
      label.textContent=name;
      row.append(label);
      row.insertCell().textContent=a;
      if(records[1]){
        const b=records[1][i][1],cell=row.insertCell();
        cell.textContent=a===b ? b : '◇ '+b;
        if(a!==b)cell.className='delta';
      }else if(!i){
        const note=row.insertCell();
        note.rowSpan=records[0].length;
        note.textContent='The image contains no editable settings. Inspect the dial and lamp below to see how closely they match the original.';
      }
    });
  }

  // The viewer never writes pixels. Project source millimetres onto the common
  // perspective camera at the approximate depth of the inspected face.
  function viewport(frame,rect,z) {
    const [x,y,w,h] = rect;
    const cx = x+w/2, cy = y+h/2;
    const stats = fidelity[reference];
    if (frame.kind==='source') return [cx,cy,w,stats.source.width];
    if (frame.kind==='ai') {
      const m = stats.registration.map;
      return [cx*m.sx+m.tx,cy*m.sy+m.ty,w*m.sx,stats.output.width];
    }
    const r = frame.report;
    const c = r.contextCamera;
    const scale = r.width/c.spanAtMountMm * c.originMm[2]/(c.originMm[2]-z)
                * r.assemblyCamera.spanMm/stats.source.width;
    return [r.width/2+(cx-stats.source.width/2)*scale,
            r.height/2+(cy-stats.source.height/2)*scale,w*scale,r.width];
  }
  function inspect() {
    const stats = fidelity[reference];
    const {pointer,optic} = stats;
    const hue = side=>optic[side].warmHueDeg.toFixed(1)+'°';
    const value = side=>optic[side].ringLuma.toFixed(1);
    const angle = side=>pointer[side].degrees.toFixed(1)+'°';
    const observations = {
      dial:`The pointer reads about ${angle('source')} clockwise from vertical in the source and ${angle('output')} in the AI edit. The gap is below the roughly 1° measurement uncertainty. Check how the small numbers were redrawn.`,
      lamp:`The lamp stays amber. Its measured hue shifts from ${hue('source')} to ${hue('output')}. Brightness in the coloured ring moves from ${value('source')} to ${value('output')} on a 0–255 scale. Pixels alone cannot verify a power setting.`,
      station:'Both versions retain the words STATION 3A. Compare the letter shapes, spacing and the tiny fasteners at each end of the plate.',
      screw:'The screw centres help align the two images. Compare the slot angle and the way the light catches the edge of the washer.',
      panel:'The outline and overall layout survive the AI edit. Use the other views to check small details before treating the image as a design reference.'
    };
    const altNotes = {
      dial:'The two native renders use the same mounted gauge. The 65% reading corresponds to 40.5° clockwise from vertical.',
      lamp:'The same amber glass and 75% power can look very different under another light. The design file records both values.',
      station:'The text, spacing and plate geometry are unchanged. Compare the shadows beneath the brass edge.',
      screw:'The fastener is the same piece of geometry. Only highlights and shadows change.',
      panel:'The face is unchanged. The wider camera introduces perspective, so the two native views have a slightly different projection from the flat source.'
    };
    const designNotes = {
      dial:'The two saved readings position the pointer at 40.5° clockwise and 32.4° counterclockwise from vertical.',
      lamp:'The new lens and its 35% power are explicit design values. The native renderer computes their appearance under the same lighting.',
      station:'The engraved letters remain in place. The plate trim follows the shared alloy.',
      screw:'The slot keeps the same orientation as the shared finish changes.',
      panel:'Both assemblies use the same sockets and placement. The copper and ruby version is a separate, unlocked file.'
    };
    for(const b of all('[data-detail]')) press(b,b.dataset.detail===detail);
    const [ratio,pad,z] = {dial:[1.38,1.42,8],lamp:[1.38,1.45,11],
      station:[3.35,1.14,0],screw:[1.38,1,1],panel:[2,1.06,0]}[detail];
    const rect = detail==='screw' ? [78,65,84,72] : stats.regions[detail].source;
    const crops = $('#crops');
    crops.style.setProperty('--ratio',ratio);
    crops.classList.toggle('wide',ratio>=2);
    const original = {file:reference+'.webp',kind:'source',title:'Source · '+lights[reference].toLowerCase()};
    [original,...frames].forEach((frame,i)=>{
      const target = crops.children[i], img = $('img',target);
      const [x,y,w,full] = viewport(frame,rect,z);
      const width = w*pad;
      img.src = frame.file;
      img.alt = frame.title+' · '+detail;
      img.style.width = 100*full/width+'%';
      img.style.left = 50-100*x/width+'%';
      img.style.top = 50-100*y*ratio/width+'%';
      $('figcaption',target).textContent = frame.title;
    });
    $('#observation').textContent = (mode==='workflow' ? observations : mode==='design' ? designNotes : altNotes)[detail];
    const records = names.map(k=>native['native-'+k]);
    const max = Math.max(...records.flatMap(r=>r.contacts.flatMap(c=>[c.panelDistanceMm,c.seatDistanceMm])));
    $('#mounts').textContent = `The four baseline builds share a geometry fingerprint across ${records[0].panel.vertices.toLocaleString('en-US')} evaluated panel vertices. The largest distance at the ${records[0].contacts.length} bench and ${records[1].contacts.length} rail contact probes was ${max.toFixed(6)} mm. Both packed scenes reopened with the original JSON.`;
    $('#accuracy').textContent = `Four screw centres align the ${settings[reference].toLowerCase()} source to the AI edit, with ${stats.registration.rmsPx.toFixed(2)} px fit error. Pointer angle and ring brightness are estimates from those images. The native views use the known camera and physical dimensions. All close-ups display the original files.`;
  }

  function enlarge(index) {
    const frame = frames[index];
    $('#viewer-title').textContent = frame.title;
    $('#enlarged').src = $('#raw').href = frame.file;
    $('#enlarged').alt = frame.title+' · '+frame.subtitle;
    [$('#left'),$('#right')].forEach((b,i)=>{
      b.textContent = frames[i].title;
      press(b,index===i);
    });
    if(!modal.open)modal.showModal();
  }
  for(const b of all('[data-mode]')) b.onclick = ()=>{
    if (mode!=='setting') light=setting;
    mode=b.dataset.mode;
    show();
  };
  for(const b of all('[data-set]')) b.onclick = ()=>{
    if(mode==='setting') light=b.dataset.set;
    else setting=b.dataset.set;
    show();
  };
  for(const b of all('[data-detail]')) b.onclick=()=>{detail=b.dataset.detail;inspect()};
  all('.full').forEach((b,i)=>b.onclick=()=>enlarge(i));
  $('#left').onclick=()=>enlarge(0);
  $('#right').onclick=()=>enlarge(1);
  $('#close').onclick=()=>modal.close();
  modal.onkeydown=e=>{
    if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
      e.preventDefault();
      enlarge(e.key==='ArrowLeft'?0:1);
    }
  };
  modal.onclick=e=>{
    if(e.target!==modal)return;
    const r=modal.getBoundingClientRect();
    if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)modal.close();
  };
  // The standalone archive has no dependency on a copy of the Studio.
  if(editorLinks) all('.assets article').forEach((el,i)=>{
    const links=document.createElement('div');
    links.className='links edit';
    for (const prefix of ['', 'ruby-']) {
      const a=document.createElement('a');
      a.href=editorLinks[prefix+names[i]];
      a.textContent=prefix ? 'Edit ruby version ↗' : 'Open master ↗';
      a.target='_blank';
      a.rel='noopener';
      links.append(a);
    }
    $('.links',el).after(links);
  });
  show();
})();
