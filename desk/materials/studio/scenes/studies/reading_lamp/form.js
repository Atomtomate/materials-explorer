(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const el = (tag, text, cls) => {
    const node = document.createElement(tag);
    if (text) node.textContent = text;
    if (cls) node.className = cls;
    return node;
  };
  if (!window.LAMP_FORM) {
    $('message').textContent = 'The comparison needs form-data.js in this folder.';
    return;
  }
  const {views, sources, macros = [], enamel, optics} = window.LAMP_FORM;
  const clamp = (x, min, max) => Math.max(min, Math.min(max, x));
  const integer = n => n.toLocaleString('en-US');
  const label = id => el('span',id.toUpperCase(),'letter');
  const press = (node, state) => node.setAttribute('aria-pressed',String(state));
  const src = f => 'evidence/' + f.file;
  const stage = $('window');
  let view, frames, pair, scale, cut, focus, picking, drag;
  let width, height, ready = false, ticket = 0, projection;

  function list(target, values) {
    target.replaceChildren();
    for (const [name,value] of Object.entries(values)) {
      if (value !== null && value !== undefined && value !== '') {
        target.append(el('dt',name),el('dd',String(value)));
      }
    }
  }

  for (const v of views) {
    const button = el('button',v.label);
    button.dataset.view = v.id;
    button.onclick = () => {
      if (view === v) return;
      focus = [...(v.focus || [.5,.5])];
      openView(v);
    };
    $('cameras').append(button);
  }

  for (const source of sources) {
    const link = el('a',source.label);
    link.href = source.href;
    if (/^https?:/i.test(source.href)) {
      link.target = '_blank';
      link.rel = 'noopener';
    }
    $('links').append(link);
  }

  // These are independently rendered camera fields. Never enlarge a crop
  // from the comparison to stand in for one of the macro plates.
  const macroDialog = $('macro-screen'), macroStage = $('macro-stage');
  $('macros').hidden = $('macro-jump').hidden = !macros.length;
  $('macro-jump').onclick = () => {
    $('macro-title').focus({preventScroll:true});
    $('macros').scrollIntoView();
  };
  for (const m of macros) {
    const item = el('article');
    const button = el('button');
    button.dataset.macro = m.id;
    button.setAttribute('aria-haspopup','dialog');
    button.setAttribute('aria-label','View ' + m.label + ' at native size');
    const image = new Image();
    image.alt = m.label;
    image.src = src(m);
    // Choose a 1, 2 or 5 unit interval no wider than a quarter of the field.
    const decade = 10 ** Math.floor(Math.log10(m.span/4));
    const length = [5,2,1].find(n => n*decade <= m.span/4)*decade;
    const measure = el('span',null,'measure');
    const bar = el('i');
    bar.style.width = 100*length/m.span + '%';
    measure.append(bar,+length.toPrecision(3) + ' mm',el('small',m.span + ' mm field'));
    button.append(image,measure);
    item.append(button,el('h3',m.label),el('p',m.note,'finding'));
    $('gallery').append(item);
    button.onclick = async () => {
      await image.decode();
      const {naturalWidth:w,naturalHeight:h} = image;
      const full = image.cloneNode();
      full.width = w;
      full.height = h;
      full.draggable = false;
      await full.decode();
      macroStage.replaceChildren(full);
      $('macro-name').textContent = m.label;
      $('macro-scale').textContent = w + ' × ' + h + ' px · ' + m.span + ' mm field · 100%';
      $('macro-target').textContent = 'Target XYZ · ' + m.target.map(n => +n.toFixed(3)).join(', ') + ' mm';
      $('macro-file').href = src(m);
      macroDialog.style.setProperty('--natural-width',w+2+'px');
      macroDialog.showModal();
      macroStage.scrollTo((w-macroStage.clientWidth)/2,(h-macroStage.clientHeight)/2);
      macroStage.focus();
    };
  }
  let grab;
  macroStage.onpointerdown = e => {
    if (e.pointerType !== 'mouse' || e.button !== 0 || e.target === macroStage) return;
    macroStage.setPointerCapture(e.pointerId);
    grab = [macroStage.scrollLeft+e.clientX,macroStage.scrollTop+e.clientY];
  };
  macroStage.onpointermove = e => {
    if (grab) macroStage.scrollTo(grab[0]-e.clientX,grab[1]-e.clientY);
  };
  macroStage.onlostpointercapture = () => { grab = null; };

  function plate(file, subject, caption) {
    const link = el('a');
    link.href = src({file});
    link.target = '_blank';
    link.rel = 'noopener';
    const image = new Image();
    image.alt = subject;
    image.src = src({file});
    const arrow = el('span',' ↗');
    arrow.setAttribute('aria-hidden','true');
    link.append(image, caption, arrow);
    return link;
  }

  function comparisons(section, pairs, left, right) {
    const container = section.querySelector('.pairs');
    for (const pair of pairs) {
      const row = el('article');
      const photos = el('div',null,'treatments');
      photos.append(plate(pair.control,pair.label,left),plate(pair.trial,pair.label,right));
      row.append(el('h3',pair.label),photos,el('p',pair.note,'finding'));
      container.append(row);
    }
    section.hidden = false;
  }
  if (enamel) {
    comparisons($('enamel'),enamel.pairs,'Smooth control','Fired enamel');
    $('bolt').prepend(plate(enamel.bolt.file,'Miniature stop screws','Open detail'));
    $('bolt').querySelector('.finding').textContent = enamel.bolt.note;
  }
  if (optics?.length) comparisons($('optics'),optics,'Amber base','Pale enamel');

  function remember() {
    const params = new URLSearchParams({view:view.id,pair});
    if (cut !== 50) params.set('cut',cut);
    if (scale) params.set('zoom',scale * 100);
    if (focus.some((v,i) => v !== (view.focus || [.5,.5])[i])) {
      params.set('at',focus.map(v => +v.toFixed(6)).join(','));
    }
    history.replaceState(null,'','#' + params);
  }

  function restore() {
    const params = new URLSearchParams(location.hash.slice(1));
    const v = views.find(row => row.id === params.get('view')) || views[0];
    const request = (params.get('pair') || '').toLowerCase();
    pair = /^[abc]{2}$/.test(request) && request[0] !== request[1] ? request : 'ac';
    scale = ({100:1,200:2})[Number(params.get('zoom'))] || 0;
    cut = Math.round(clamp(Number(params.get('cut') ?? 50),0,100));
    if (!Number.isFinite(cut)) cut = 50;
    const at = (params.get('at') || '').split(',').map(Number);
    focus = at.length === 2 && at.every(x => x >= 0 && x <= 1) ? at : [...(v.focus || [.5,.5])];
    openView(v);
  }

  function buildDetails() {
    $('strip').replaceChildren();
    for (const f of view.frames) {
      const row = el('article');
      const crop = el('a',null,'sample');
      crop.href = src(f);
      crop.target = '_blank';
      crop.rel = 'noopener';
      crop.title = 'Open the full ' + f.label + ' render in a new tab';
      const image = new Image();
      image.src = src(f);
      image.alt = f.label + ' detail';
      crop.append(image);
      const name = el('h3');
      const link = crop.cloneNode(false);
      link.removeAttribute('class');
      link.append(label(f.id),f.label);
      name.append(link);
      row.append(crop,name,el('p',integer(f.triangles) + ' triangles','count'),el('p',f.note,'finding'));
      if (f.stats) {
        const data = el('dl');
        list(data,f.stats);
        row.append(data);
      }
      $('strip').append(row);
    }
    list($('capture'),{
      Camera:view.camera, Lighting:view.light, Samples:view.samples,
      Resolution:width + ' × ' + height + ' px'
    });
    $('series-title').textContent = view.label + ' · Blender Cycles';
    $('observation').textContent = view.description;
  }

  // Decode the entire set before showing a pair. A delayed image cannot land
  // on the other camera if the user switches views while the files load.
  async function openView(v) {
    const serial = ++ticket;
    view = v;
    picking = drag = null;
    ready = false;
    frames = Object.fromEntries(view.frames.map(f => [f.id,f]));
    $('message').hidden = false;
    $('message').textContent = 'Loading ' + v.label + '…';
    $('result').hidden = $('details').hidden = true;
    stage.hidden = true;
    for (const b of $('cameras').children) press(b,b.dataset.view === v.id);
    try {
      const images = await Promise.all(v.frames.map(async f => {
        const img = new Image();
        img.src = src(f);
        await img.decode();
        return img;
      }));
      if (ticket !== serial) return;
      width = images[0].naturalWidth;
      height = images[0].naturalHeight;
      if (images.some(img => img.naturalWidth !== width || img.naturalHeight !== height)) {
        throw Error('Image sizes differ.');
      }
      document.documentElement.style.setProperty('--aspect',width / height);
      $('message').hidden = true;
      $('result').hidden = $('details').hidden = stage.hidden = false;
      buildDetails();
      ready = true;
      compare();
    } catch (error) {
      if (ticket !== serial) return;
      $('message').textContent = 'Cannot open this comparison. Check the three local images and their dimensions.';
      console.error(error);
    }
  }

  function compare() {
    if (!ready) return;
    const key = [...pair].sort().join('');
    for (const b of $('pairs').children) press(b,b.dataset.pair === key);
    for (const [id,img,button] of [[pair[0],'before','left-plate'],[pair[1],'after','right-plate']]) {
      const f = frames[id];
      $(img).src = src(f);
      $(img).alt = view.label + ' · ' + f.label + '. ' + f.note;
      $(button).replaceChildren(label(id),f.label);
    }
    const ab = 'A and B sample the same profile. B adds ' + integer(frames.b.triangles - frames.a.triangles) + ' triangles and keeps the finish fixed.';
    const bc = 'B and C share the same ' + integer(frames.b.triangles) + '-triangle mesh. C changes the material.';
    $('question').textContent = {ab:'Mesh density',bc:'Material response',ac:'Two changes to the lamp'}[key];
    $('summary').textContent = {
      ab, bc, ac:'A samples the new profile at the earlier mesh density. C uses a denser mesh and new materials. A/B isolates the mesh and B/C isolates the finish.'
    }[key];
    split();
    layout();
    remember();
  }

  function split() {
    $('cut').value = cut;
    $('cut').setAttribute('aria-valuetext',cut + '% ' + frames[pair[0]].label + ', ' + (100-cut) + '% ' + frames[pair[1]].label);
    stage.style.setProperty('--position',cut + '%');
    $('rule').hidden = cut === 0 || cut === 100;
    press($('left-plate'),cut === 100);
    press($('right-plate'),cut === 0);
  }

  // Both layers use one transform. At 100% a source pixel occupies one CSS
  // pixel. The small crops always use integer offsets at that same scale.
  function layout() {
    if (!ready) return;
    const w = $('well').clientWidth, h = $('well').clientHeight;
    if (!w || !h) return;
    const k = scale || Math.min(w/width,h/height);
    const vw = Math.min(w,Math.round(width*k)), vh = Math.min(h,Math.round(height*k));
    const px = Math.round(focus[0]*width), py = Math.round(focus[1]*height);
    const dx = Math.round(clamp(px*k - vw/2,0,Math.max(0,width*k-vw)));
    const dy = Math.round(clamp(py*k - vh/2,0,Math.max(0,height*k-vh)));
    const canPan = !!scale && (vw < width*k || vh < height*k);
    stage.style.width = vw + 'px';
    stage.style.height = vh + 'px';
    stage.style.setProperty('--picture-w', Math.round(width*k) + 'px');
    stage.style.setProperty('--picture-h', Math.round(height*k) + 'px');
    stage.style.setProperty('--offset-x', -dx + 'px');
    stage.style.setProperty('--offset-y', -dy + 'px');
    stage.classList.toggle('pannable',canPan);
    stage.classList.toggle('picking',!!picking);
    $('move').tabIndex = canPan || picking ? 0 : -1;
    $('move').setAttribute('aria-label',picking ? 'Choose a detail with the arrow keys. Press Enter to confirm.' : 'Pan both images with the arrow keys');
    for (const b of $('scales').children) press(b,Number(b.dataset.scale) === scale);
    const crop = $('strip').querySelector('.sample');
    const cw = Math.min(width,crop.clientWidth), ch = Math.min(height,crop.clientHeight);
    const x = Math.round(clamp(px-cw/2,0,width-cw));
    const y = Math.round(clamp(py-ch/2,0,height-ch));
    projection = {k,dx,dy,vw,vh,canPan,x,y,cw,ch};
    $('strip').style.setProperty('--patch-x',-x + 'px');
    $('strip').style.setProperty('--patch-y',-y + 'px');
    $('location').textContent = 'Same ' + cw + ' × ' + ch + ' px crop at 100% · top left (' + x + ', ' + y + ')';
    $('target').hidden = !picking;
    if (picking) Object.assign($('target').style,{
      left:(x*k-dx)+'px',top:(y*k-dy)+'px',width:(cw*k)+'px',height:(ch*k)+'px'
    });
    $('instruction').textContent = picking ? 'Tap a detail or move the box with the arrow keys. Enter confirms and Esc cancels.' :
      cut === 0 || cut === 100 ? 'Select the highlighted image label to restore the divider.' :
      canPan ? 'Drag the image to pan both sides. Drag the divider to compare.' :
      'Drag the divider or use its arrow keys. Select an image label to see it in full.';
  }

  for (const b of $('pairs').children) b.onclick = () => {
    pair = b.dataset.pair;
    cut = 50;
    compare();
  };
  $('reverse').onclick = () => {
    pair = pair[1] + pair[0];
    compare();
  };
  $('cut').oninput = () => {
    cut = $('cut').valueAsNumber;
    split();
    remember();
  };
  for (const [id,edge] of [['left-plate',100],['right-plate',0]]) $(id).onclick = () => {
    if (!ready) return;
    cut = cut === edge ? 50 : edge;
    split();
    remember();
  };
  for (const b of $('scales').children) b.onclick = () => {
    if (picking) finishPick(false);
    scale = Number(b.dataset.scale);
    layout();
    remember();
  };

  function setFocus(point) {
    const {k,vw,vh,cw,ch} = projection;
    const visible = picking ? [cw,ch] : [vw/k,vh/k];
    focus = point.map((v,i) => {
      const size = i ? height : width;
      if (visible[i] >= size) return focus[i];
      // Canonicalise half-pixel centres before serialising the normalised
      // point. A rounded URL must reopen on the same row at 200%.
      return Math.round(clamp(v,visible[i]/2,size-visible[i]/2))/size;
    });
    layout();
  }

  function updateFocus(e) {
    const {k,dx,dy,vw,vh} = projection;
    if (picking) {
      const rect = stage.getBoundingClientRect();
      setFocus([(dx+e.clientX-rect.left)/k,(dy+e.clientY-rect.top)/k]);
    } else {
      setFocus([(vw/2+drag.dx+drag.x-e.clientX)/k,(vh/2+drag.dy+drag.y-e.clientY)/k]);
    }
  }

  $('move').onpointerdown = e => {
    if ((!projection.canPan && !picking) || !e.isPrimary || e.button !== 0) return;
    $('move').setPointerCapture(e.pointerId);
    drag = {id:e.pointerId,x:e.clientX,y:e.clientY,dx:projection.dx,dy:projection.dy};
    if (picking) updateFocus(e);
  };
  $('move').onpointermove = e => {
    if (drag?.id === e.pointerId) updateFocus(e);
  };
  $('move').onpointerup = e => {
    if (drag?.id !== e.pointerId) return;
    drag = null;
    if (picking) finishPick(true);
    else remember();
  };
  $('move').onpointercancel = () => { drag = null; };
  $('move').onkeydown = e => {
    if (picking && e.key === 'Enter') {
      finishPick(true);
      return;
    }
    const step = {ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[e.key];
    if (!step || (!picking && !projection.canPan)) return;
    e.preventDefault();
    const {k,dx,dy,vw,vh,x,y,cw,ch} = projection;
    const centre = picking ? [x+Math.floor(cw/2),y+Math.floor(ch/2)] : [(dx+vw/2)/k,(dy+vh/2)/k];
    setFocus(step.map((dir,i) => centre[i] + dir * (e.shiftKey ? 75 : 12)));
    if (!picking) remember();
  };

  $('choose').onclick = () => {
    picking = {scale,focus};
    scale = 0;
    layout();
    $('viewer').scrollIntoView();
    $('move').focus({preventScroll:true});
  };
  function finishPick(accept) {
    if (!accept) focus = picking.focus;
    scale = picking.scale;
    picking = null;
    layout();
    remember();
    if (accept) {
      $('detail-title').focus({preventScroll:true});
      $('details').scrollIntoView();
    }
  }
  document.addEventListener('keydown',e => {
    if (picking && e.key === 'Escape') finishPick(false);
  });

  function expand(on) {
    const dialog = $('screen');
    (on ? dialog : $('dock')).append($('viewer'));
    const action = on ? 'Close comparison' : 'Expand comparison';
    $('enlarge').title = action;
    $('enlarge').setAttribute('aria-label',action);
    $('enlarge').querySelector('use').setAttribute('href',on ? '#close-icon' : '#expand-icon');
    if (on) dialog.showModal();
    layout();
    $('enlarge').focus({preventScroll:true});
  }
  $('enlarge').onclick = () => {
    if (picking) finishPick(false);
    if ($('screen').open) $('screen').close();
    else expand(true);
  };
  $('screen').onclose = () => expand(false);

  const resize = new ResizeObserver(layout);
  resize.observe($('well'));
  resize.observe($('strip'));
  window.addEventListener('hashchange',restore);
  restore();
})();
