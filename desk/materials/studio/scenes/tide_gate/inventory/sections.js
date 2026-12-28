// Measurements of the actual workshop file. Keep construction and visual scores separate.
(() => {
  'use strict';
  const data=window.TideInventory.sections;
  const $=id=>document.getElementById(id);
  const el=(name,value,cls)=>{
    const node=document.createElement(name);
    if(value!==undefined)node.textContent=value;
    if(cls)node.className=cls;
    return node;
  };
  const labels={cups:'Polar cups',bonnet:'Finial',ticks:'Marks',equator:'Equator',gear:'Rear rails',feed:'Feed pipe',reader:'Enclosed mantle'};
  const byStudy={pivots:['cups','bonnet','ticks','equator','gear'],valve:['feed'],reader:['reader']};
  function control(label,active,fn){
    const b=el('button',label);
    b.type='button';
    b.setAttribute('aria-pressed',String(active));
    b.onclick=fn;
    return b;
  }
  const span=(pair,n=2)=>pair.map(x=>x.toFixed(n)).join('–');
  const box=$('sections'), plot=$('measure-plot');
  function row(name,values,scale,prec=2){
    const line=el('div',undefined,'readout');
    line.append(el('span',name));
    for (const [j,entry] of values.entries()) {
      const col=el('span',undefined,'measure-cell');
      const [x,text]=Array.isArray(entry)?entry:[entry,entry.toFixed(prec)];
      const bar=el('i');
      bar.style.width=Math.max(0,Math.min(100,x*100/scale))+'%';
      bar.className=values.length===2 && !j?'original-value':'fitted-value';
      bar.setAttribute('aria-hidden','true');
      col.append(bar,el('b',text));
      line.append(col);
    }
    plot.append(line);
  }
  function chart(title,description,head){
    $('measure-title').textContent=title;
    $('measure-note').textContent=description;
    const line=el('div',undefined,'readout scale-heading');
    for (const h of head) line.append(el('span',h));
    plot.append(line);
  }
  function draw(key,side='upper'){
    box.querySelector('.eyebrow').textContent=key==='reader'?'Lamp experiment  /  Geometry':'Saved model  /  Geometry';
    $('sections').querySelector('a').href='INVESTIGATION.md#'+(key==='reader'?'enclosed-mantle':'hidden-joints');
    plot.replaceChildren();
    const d=data[key];
    if(key==='reader'){
      chart('Where is the light source?',
        'In the enclosed lamp experiment, the ceramic mantle originally stood outside the glass. The corrected mantle sits inside it in the '+d.objects+'-object assembly. Day and Dawn compare guards around a glowing opal. Mantle compares the two light sources inside the same guard.',
        ['Geometry','Early','Aligned']);
      const metric=(name,a,b)=>{
        const line=el('div',undefined,'readout');
        line.append(el('span',name),el('span',String(a),'measure-cell'),el('span',String(b),'measure-cell'));
        plot.append(line);
      };
      metric('Offset (mm)',d.before.offsetMm.toFixed(2),d.after.offsetMm.toFixed(2));
      metric('Points inside',d.before.vertices-d.before.outside,d.after.vertices-d.after.outside);
      metric('Points outside',d.before.outside,d.after.outside);
      metric('Glass crossings',d.before.opalCrossings,d.after.opalCrossings);
    }
    if(key==='cups'){
      const mode=el('div',undefined,'cup-selector');
      mode.setAttribute('role','group');
      mode.setAttribute('aria-label','Polar seat');
      for(const [name,value] of [['Upper cup','upper'],['Lower cup','lower']]){
        mode.append(control(name,value===side,()=>draw(key,value)));
      }
      plot.append(mode);
      chart('Gap between cup and glass',
        'Each radius has '+d.around+' readings parallel to the polar axis. The bars show the median gap on the same 0–11 mm scale. The numbers give the full range in millimetres. A small allowance remains for the curved liner.',
        ['Radius','Original','Lined cup']);
      for(const r of d[side])row(r.radiusMm+' mm',[[r.medianMm[0],span(r.original)],[r.medianMm[1],span(r.fitted)]],11);
    }
    if(key==='bonnet'){
      chart('From the cap to the needle',
        'Four successive joints overlap along the centre axis. The adjoining surfaces also cross at each joint. These are solid modelling allowances. The highest point sits at '+d.tipHeightMm+' mm above mean water.',
        ['Joint','Overlap (mm)']);
      const names=['Cap and enamel','Enamel and neck','Neck and ball','Ball and needle'];
      d.joints.forEach((v,i)=>row(names[i],[v.axialOverlapMm],13));
    }
    if(key==='ticks'){
      chart('Each mark meets its track',
        'Both bows carry 96 marks in three lengths. At the eight corners of each raised mark, the test compares the metal with the actual blue track. The table shows the smallest penetration and the least visible relief in millimetres.',
        ['Bow','Entry','Relief']);
      row('Front',[d.front.shortestEntryMm,d.front.leastRaisedMm],1,3);
      row('Inclined',[d.inclined.shortestEntryMm,d.inclined.leastRaisedMm],1,3);
    }
    if(key==='gear'){
      chart('Where the rear rails finish',
        'Nine samples on each end face give the depth inside its pivot. The bars show the shallowest point and the labels give the full range. All '+d.bridged+' pegs cross both rail surfaces.',
        ['Rail end','Depth (mm)']);
      for(const item of d.ends)row((item.rail.includes('Burnished')?'Gold':'Brass')+' · '+item.side,
        [[item.insertionMm[0],span(item.insertionMm)]],17);
    }
    if(key==='equator'){
      chart('Space between the two wires',
        'The test follows '+d.fitted.samples+' radii around the inclined ring and excludes the sixteen connecting beads. The clear slot is wider in the fitted pair. Check how it reads against the star in the full view.',
        ['Wires','Median gap (mm)']);
      row('Original',[d.original.medianMm],2.2,3);
      row('Fitted',[d.fitted.medianMm],2.2,3);
    }
    if(key==='feed'){
      chart('One joint, three pipe ends',
        'The gauge has '+d.inlet.vertices+' sides. All attempts have a nominal radius of 9 mm. The graph shows the largest difference between the two edges over 720 directions. The last revision is in the saved workshop file. The close views above predate this change.',
        ['Pipe end','Mismatch (mm)']);
      for(const [name,id] of [['Original','original'],['First fit','earlier'],['Workshop','fitted']]){
        const v=d[id]; row(name+' · '+v.vertices+' sides',[v.edgeDifferenceMm],.25,4);
      }
    }
  }
  window.showTideSections=(selection,study,choose)=>{
    const keys=byStudy[study]||[];
    box.hidden=!keys.length;
    if(box.hidden)return;
    const key=keys.includes(selection)?selection:keys[0];
    box.open=study!=='reader' && keys.includes(selection);
    box.querySelector('summary').textContent=study==='reader'?'Check the separate mantle experiment':'Check the hidden joints';
    $('section-buttons').replaceChildren(...keys.map(k=>control(labels[k],k===key,()=>choose(k))));
    $('section-buttons').hidden=keys.length<2;
    draw(key);
  };
})();
