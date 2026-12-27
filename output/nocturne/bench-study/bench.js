/* A classic script and relative image links keep every comparison available from disk. */
(() => {
  'use strict';
  const $ = selector => document.querySelector(selector);
  const all = selector => Array.from(document.querySelectorAll(selector));
  const {light, views, settings, editor, sizes, draft, downloads} = window.benchStudy;
  const {shots, shadow:{patches}, reflection} = JSON.parse(downloads['readings.json']);
  function download(link,filename) {
    link.download=filename;
    link.href='data:application/json;charset=utf-8,'+encodeURIComponent(downloads[filename]);
  }
  const args = new URLSearchParams(location.search);
  const state = {
    mode: ['camera', 'shadow'].includes(args.get('compare')) ? args.get('compare') : 'light',
    view: args.get('view') === 'low' ? 'low' : 'high',
    key: args.get('light') === 'right' ? 'right' : 'left',
    detail: false,
    width: [240, 360, 560].includes(+args.get('width')) ? +args.get('width') :
      (innerWidth > 640 ? 560 : innerWidth > 405 ? 360 : 240)
  };
  const viewsInOrder = ['high', 'low'], keys = ['left', 'right'];
  const labels = {high:'High view', low:'Low view', left:'Light from left', right:'Light from right'};
  const probeNames = {left:'Left patch', right:'Right patch', control:'Control'};
  const names = Object.keys(probeNames);
  const change = v => Math.abs(v)<.05 ? 'Unchanged' : Math.abs(v).toFixed(1)+'% '+(v>0?'darker':'brighter');
  const node = (tag, text, cls) => {
    const item = document.createElement(tag);
    if (text !== undefined) item.textContent = text;
    if (cls) item.className = cls;
    return item;
  };
  const camera = v => labels[v]+' · '+views[v].elevationDeg+'°';
  function pressed(el, on) { el.setAttribute('aria-pressed', String(on)); }
  const viewer = $('#viewer');
  let pair, shown = 0;

  function frames() {
    const {view, key, mode} = state;
    if (mode === 'light') return keys.map(k => ({
      id:view+'-'+k, title:labels[k], caption:camera(view)
    }));
    if (mode === 'camera') return viewsInOrder.map(v => ({
      id:v+'-'+key, title:camera(v), caption:labels[key]
    }));
    return ['', '-bare'].map(suffix => ({
      id:'high-'+key+suffix, title:suffix ? 'Bare bench' : 'With cuff', caption:labels[key]
    }));
  }

  function probes(holder, shot) {
    const [w,h] = shot.size;
    names.forEach((name, i) => {
      const [x,y,width,height] = patches[name].rect;
      const rect = node('span',undefined,'probe');
      Object.assign(rect.style, {left:100*x/w+'%', top:100*y/h+'%', width:100*width/w+'%', height:100*height/h+'%'});
      rect.append(node('b',i+1));
      holder.append(rect);
    });
  }

  function showFrame({id,title,caption}, i) {
    const fig = $('#frame').content.firstElementChild.cloneNode(true);
    const get = selector => fig.querySelector(selector);
    const img = get('img');
    img.src = id+'.png';
    img.alt = (id.endsWith('bare') ? 'Bare oak workbench' : 'Brass gauge on a curved leather cuff')+' · '+title+' · '+caption;
    if (state.mode === 'shadow') {
      if (state.detail) probes(get('.marks'),shots['high-'+state.key]);
    } else if (state.detail) {
      // Frame exactly the same part of both source PNGs without resampling the files.
      const {size:[w,h], dial:[x,y,dw,dh]} = shots[id];
      const width = Math.min(w,Math.max(dw*1.95,dh*2.15));
      const height = width*h/w;
      const left = Math.max(0,Math.min(w-width,x+dw/2-width/2));
      const top = Math.max(0,Math.min(h-height,y+dh/2-height/2));
      Object.assign(img.style,{width:100*w/width+'%', left:-100*left/width+'%', top:-100*top/height+'%'});
    }
    get('.letter').textContent = i ? 'B' : 'A';
    get('strong').textContent = title;
    get('.extra').textContent = caption;
    get('a').href = id+'.png';
    get('a').setAttribute('aria-label','Open '+title+' PNG in a new tab');
    get('button').setAttribute('aria-label','Enlarge '+title);
    get('button').onclick = () => enlarge(i);
    return fig;
  }

  function enlarge(i) {
    shown = (i+2)%2;
    const {id,title,caption} = pair[shown];
    $('#viewer-label').textContent = title+' · '+caption;
    $('#large').src = $('#raw').href = id+'.png';
    $('#large').alt = $('#pair').children[shown].querySelector('img').alt;
    if (!viewer.open) viewer.showModal();
  }
  $('#prev').onclick = () => enlarge(shown-1);
  $('#next').onclick = () => enlarge(shown+1);
  $('#close').onclick = () => viewer.close();
  viewer.addEventListener('keydown', event => {
    if (['ArrowLeft','ArrowRight'].includes(event.key)) {
      event.preventDefault();
      enlarge(shown+(event.key === 'ArrowLeft' ? -1 : 1));
    }
  });

  function showSizes() {
    const width = state.width;
    const items = state.mode === 'shadow' ? [pair[0]] : pair;
    const box = $('#samples');
    box.style.setProperty('--width',width+'px');
    all('[data-width]').forEach(b => pressed(b, +b.dataset.width === width));
    const url = new URL(location.href);
    url.search = new URLSearchParams({
      compare:state.mode, view:state.view, light:state.key, width,
      ...(state.mode==='shadow' ? {marks:state.detail?'on':'off'} : {detail:state.detail?'dial':'full'})
    });
    url.hash = '';
    $('#comparison-link').href = url.href;
    const risk = width===240 && items.some(item=>item.id==='low-left');
    $('#size-copy').textContent = risk ? 'With a low camera and light from the left, the glass can reflect a line as bright as the hand. ' : sizes[width];
    if (risk) {
      const link = node('a','Inspect the glare test ↓');
      link.href='#glare';
      link.onclick=()=>{ $('#glare').open=true; };
      $('#size-copy').append(link);
    }
    box.replaceChildren(...items.map(({id,title,caption}) => {
      const {file,height,dialWidth,labelHeight} = shots[id].samples.find(s => s.width === width);
      const fig = node('figure'), wrap = node('div',undefined,'swatch'), img = new Image(width,height);
      img.src = file;
      img.alt = title+' · '+caption+' · '+width+' px cuff width';
      wrap.append(img);
      const cap = node('figcaption');
      cap.append(node('strong',title),node('span','Dial ≈ '+Math.round(dialWidth)+' px wide · letters ≈ '+labelHeight.toFixed(1)+' px tall'));
      fig.append(wrap,cap);
      return fig;
    }));
    updateScroll();
  }
  function updateScroll() {
    const wraps = all('#samples .swatch');
    const wide = wraps.some(w => w.clientWidth < state.width);
    for(const wrap of wraps) {
      wrap.tabIndex = wide ? 0 : -1;
      if (wide) wrap.scrollLeft = (state.width-wrap.clientWidth)/2;
    }
    $('#pixel-note').textContent = 'Each crop shows the full cuff at '+state.width+' CSS pixels wide. '+
      (wide ? 'Scroll across the image to see the ends.' : 'The size refers to the cuff, from buckle to strap tip.');
  }

  function showSensitivity() {
    const shot = shots['low-left'];
    const center = shot.samples.find(s=>s.width===240);
    const {top,bottom} = shot.sensitivity;
    const crops=[['Original',center],['One row above',top],['One row below',bottom]];
    for (const [label,crop] of crops) {
      const fig=node('figure'), wrap=node('div',undefined,'swatch'), cap=node('figcaption');
      const img=new Image(240,crop.height);
      img.src=crop.file;
      img.alt='Low view with light from the left · '+label.toLowerCase();
      wrap.append(img);
      cap.append(node('strong',label),node('span','Detector '+crop.angleDeg+'°'));
      fig.append(wrap,cap);
      $('#sensitivity').append(fig);
    }
    const missed = crops.some(([,crop])=>Math.abs(crop.angleDeg-40.5)>10);
    $('#stress-result').textContent =
      'The detector looks for a bright line extending from the centre of the dial. '+
      (missed?'Here a reflection wins in one crop. ':'These crops give similar readings. ')+
      'This test measures image contrast. Use the saved design for the exact value.';
  }

  function replayFrame(i) {
    all('[data-replay]').forEach((b,index) => pressed(b,i===index));
    const root = draft ? '../../../.qa' : '../../../output';
    $('#command').textContent = 'node composer/bench-trial.cjs --replay '+root+'/nocturne/bench-study/'+pair[i].id+'.json';
  }

  function show() {
    const {mode,view,key} = state;
    const shadow = mode === 'shadow', relight = mode === 'light';
    const choices = relight ? viewsInOrder : keys;
    all('[data-mode]').forEach(b => pressed(b,b.dataset.mode === mode));
    $('#options').setAttribute('aria-label',relight ? 'Fixed camera' : 'Fixed light');
    all('[data-choice]').forEach((b,i) => {
      b.textContent = relight ? labels[choices[i]] : (i ? 'From right' : 'From left');
      pressed(b,choices[i] === (relight ? view : key));
    });
    pressed($('#detail'),state.detail);
    $('#detail span').textContent = shadow ? 'Mark patches' : 'Dial detail';
    pair = frames();
    $('#pair').replaceChildren(...pair.map(showFrame));
    $('#patches').hidden = !shadow;
    $('#patches').replaceChildren(...names.map((p,i) => {
      const item = node('span');
      item.append(node('b',i+1,'tag'),probeNames[p]+' · '+change(patches[p][key].dropPct));
      return item;
    }));
    $('#observe').textContent = shadow ?
      'Both images use the high camera and the same light. '+
      (state.detail ? 'The numbered patches compare the brightness of the wood with and without the cuff.' : 'Turn on “Mark patches” to locate the three measurements below.') :
      relight ? (view === 'high' ?
        'Watch the shadow move from one side of the curved leather to the other. The stitching, wear and four points of contact stay fixed.' :
        'Watch the reflection cross the glass. The pointer stays at 65% even when the light catches the edge of the dial.') :
      'The high view shows the dial face. The low view reveals the space beneath the leather. Both use the same light and camera exposure.';
    const replay = $('#records');
    replay.replaceChildren(...pair.map(({id,title},i) => {
      const link = node('a',(i?'B':'A')+' · '+title+' JSON ↓');
      download(link,id+'.json');
      return link;
    }));
    replayFrame(0);
    showSizes();
  }

  function table(where, headings, data) {
    const t = node('table');
    const head = t.createTHead().insertRow();
    for(const s of headings) {
      const th = node('th',s); th.scope = 'col'; head.append(th);
    }
    const body = t.createTBody();
    for(const [name,...values] of data) {
      const row = body.insertRow(), label = node('th',name);
      label.scope = 'row';
      row.append(label,...values.map(v=>node('td',v)));
    }
    $(where).append(t);
  }
  table('#loss',['Wood','From left','From right'],names.map((p,i) => [
    (i+1)+' · '+probeNames[p],...keys.map(k=>change(patches[p][k].dropPct))
  ]));
  table('#reflection',['Mean absolute change','Glass','Bezel'],viewsInOrder.map(v => [
    labels[v],...['glass','bezel'].map(k=>reflection[v][k].mae.toFixed(1)+' / 255')
  ]));
  const [a,b] = keys.map(k=>light[k]);
  const difference = Math.abs(1-a.greyCard.Y/b.greyCard.Y)*100;
  $('#calibration').textContent = 'An 18% grey card at the centre measured a '+difference.toFixed(4)+
    '% difference in linear luminance. We moved the '+a.kelvin+' K light from left to right and set its power to '+
    (100*b.gain/a.gain).toFixed(3)+'% of the original. The three fill lights stayed fixed.';
  for(const [term,value] of settings) {
    const row = node('div');
    row.append(node('dt',term),node('dd',value));
    $('#settings').append(row);
  }
  $('#edit').href = editor;
  download($('#source-file'),'cuff.json');
  download($('#readings-file'),'readings.json');
  all('[data-replay]').forEach((b,i) => b.onclick = () => replayFrame(i));
  $('#numbers').onclick = () => { $('#readings details').open = true; };
  all('[data-mode]').forEach(b => b.onclick = () => {
    if (b.dataset.mode === state.mode) return;
    state.mode = b.dataset.mode;
    state.detail = state.mode === 'shadow';
    show();
  });
  all('[data-choice]').forEach((b,i) => b.onclick = () => {
    if (state.mode === 'light') state.view = viewsInOrder[i];
    else state.key = keys[i];
    show();
  });
  $('#detail').onclick = () => { state.detail = !state.detail; show(); };
  all('[data-width]').forEach(b => b.onclick = () => { state.width = +b.dataset.width; showSizes(); });
  addEventListener('resize',updateScroll);
  state.detail = state.mode === 'shadow' ? args.get('marks') !== 'off' : args.get('detail') === 'dial';
  showSensitivity();
  show();
})();
