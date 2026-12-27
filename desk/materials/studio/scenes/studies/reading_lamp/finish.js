(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const el = (tag, text, cls) => {
    const node = document.createElement(tag);
    if (text) node.textContent = text;
    if (cls) node.className = cls;
    return node;
  };
  if (!window.LAMP_FINISH) {
    $('message').textContent = 'This comparison needs finish-data.js in the same folder.';
    return;
  }
  const {frames, finishes, lights, samples, findings, camera, focus:origin = [.58,.56]} = window.LAMP_FINISH;
  const usable = frames.filter(f => !f.linkOnly);
  const clamp = (x,lo,hi) => Math.min(hi,Math.max(lo,x));
  const press = (node,on) => node.setAttribute('aria-pressed',String(on));
  const stage = $('window');
  const capture = $('capture');
  const label = f => finishes.find(v => v.id === f.finish).label + ' · ' + lights.find(v => v.id === f.light).label;
  const samplesFor = f => f.samples ?? samples;
  const attr = (name, value) => {
    if (value) capture.append(el('dt',name),el('dd',value));
  };
  let width, height, group, pair, scale, cut, focus, projection, drag, ready = false;
  const layouts = {
    light:{title:'Fixed light',values:lights,variable:'finish',options:finishes,defaults:['current','coined']},
    finish:{title:'Fixed finish',values:finishes,variable:'light',options:lights,defaults:['dawn','rake']}
  };

  // A pair always holds one factor fixed. With a sparse set of trials,
  // offer only groups that contain at least two aligned photographs.
  const groups = [];
  for (const [key,layout] of Object.entries(layouts)) {
    for (const constant of layout.values) {
      const trials = layout.options.map(option => ({...option,
        frame:usable.find(f => f[key] === constant.id && f[layout.variable] === option.id)
      })).filter(row => row.frame);
      if (trials.length > 1) groups.push({key,constant,trials,...layout});
    }
  }

  function remember() {
    const params = new URLSearchParams({[group.key]:group.constant.id,left:pair[0].id,right:pair[1].id});
    if (cut !== 50) params.set('cut',cut);
    if (scale) params.set('zoom',scale * 100);
    if (focus.some((v,i) => v !== origin[i])) params.set('at',focus.map(v => +v.toFixed(7)).join(','));
    history.replaceState(null,'','#' + params);
  }

  function restore() {
    const params = new URLSearchParams(location.hash.slice(1));
    const selected = groups.find(g => params.get(g.key) === g.constant.id) ||
      groups.find(g => g.key === 'light' && g.constant.id === 'dawn') || groups[0];
    const point = (params.get('at') || '').split(',').map(Number);
    focus = point.length === 2 && point.every(v => v >= 0 && v <= 1) ? point : [...origin];
    scale = ({100:1,200:2})[Number(params.get('zoom'))] || 0;
    cut = Math.round(clamp(Number(params.get('cut') ?? 50),0,100));
    if (!Number.isFinite(cut)) cut = 50;
    show(selected,['left','right'].map(key => params.get(key)),true);
  }

  function show(next, wanted = [], restoring = false) {
    group = next;
    if (!restoring) cut = 50;
    const find = id => group.trials.find(t => t.id === id);
    const first = find(wanted[0]) || find(group.defaults[0]) || group.trials[0];
    const second = [find(wanted[1]),find(group.defaults[1]),...group.trials].find(t => t && t !== first);
    pair = [first,second];
    for (const button of $('axis').querySelectorAll('button')) {
      press(button,button.dataset.fixed === group.key);
      button.disabled = !groups.some(g => g.key === button.dataset.fixed);
    }
    $('held-title').textContent = group.title;
    $('held-note').textContent = group.constant.note || '';
    $('held-note').hidden = !group.constant.note;
    const available = groups.filter(g => g.key === group.key);
    if ($('fixed').dataset.axis !== group.key) {
      $('fixed').dataset.axis = group.key;
      $('fixed').replaceChildren();
      for (const g of available) {
        const button = el('button',g.constant.label);
        button.dataset.id = g.constant.id;
        button.onclick = () => show(g,pair.map(p => p.id));
        $('fixed').append(button);
      }
    }
    for (const button of $('fixed').children) press(button,button.dataset.id === group.constant.id);
    capture.replaceChildren();
    attr('Camera',camera || '18× room camera');
    attr('Resolution',width + ' × ' + height + ' px');
    attr(group.title,group.constant.label);
    if(group.constant.note) {
      const description=el('dd',group.constant.note,'context');
      capture.append(description);
    }
    for (const [i,id] of ['left','right'].entries()) {
      const trial = pair[i];
      const letter = i ? 'B' : 'A';
      const frame = trial.frame;
      const image = $(i ? 'after' : 'before');
      image.src = frame.file;
      image.alt = label(frame);
      $(id).replaceChildren(...group.trials.map(t => new Option(t.label,t.id)));
      $(id).value = trial.id;
      $(id).setAttribute('aria-label',(i ? 'B · Right ' : 'A · Left ') + group.variable);
      $(id+'-plate').replaceChildren(el('span',letter,'letter'),trial.label);
      const note = frame.note || trial.note || '';
      $(id+'-note').textContent = note;
      $(id+'-note').hidden = !note;
      const link = $(id+'-open');
      link.href = frame.file;
      link.textContent = 'Open ' + letter + ' ↗';
      link.setAttribute('aria-label','Open ' + label(frame) + ' at native size');
      const count = samplesFor(frame);
      attr(letter + ' · ' + trial.label,count ? count + ' samples' : '');
    }
    split();
    layout();
    remember();
  }

  function split() {
    $('cut').value = cut;
    $('cut').setAttribute('aria-valuetext',cut + '% ' + pair[0].label + ', ' + (100-cut) + '% ' + pair[1].label);
    stage.style.setProperty('--position',cut + '%');
    $('rule').hidden = cut === 0 || cut === 100;
    press($('left-plate'),cut === 100);
    press($('right-plate'),cut === 0);
    $('instruction').textContent = cut === 0 || cut === 100 ?
      'Select the highlighted image label to restore the divider.' :
      scale ? 'Drag the divider to compare. Drag either image or use the arrow keys to pan both.' :
      'Drag the divider or use its arrow keys. Select an image label to see it in full.';
  }

  function buildTiles() {
    for (const f of frames) {
      const a = el('a');
      a.href = f.file;
      a.target = '_blank';
      a.rel = 'noopener';
      if (f.linkOnly) {
        a.textContent = label(f) + ' ↗';
        $('other').append(a);
        $('other').hidden = false;
        continue;
      }
      const crop = el('span',null,'detail');
      const img = new Image();
      img.src = f.file;
      img.alt = '';
      crop.append(img);
      a.append(crop,label(f) + ' ↗');
      if (samplesFor(f)) a.append(el('small',samplesFor(f) + ' samples'));
      a.title = f.note || label(f);
      $('tiles').insertBefore(a,$('bench'));
    }
  }

  // Integer offsets keep the same source pixel beneath both layers.
  // The linked detail strip always uses a one-to-one projection.
  function layout() {
    if (!ready) return;
    const w = $('well').clientWidth, h = $('well').clientHeight;
    if (!w || !h) return;
    const k = scale || Math.min(w/width,h/height);
    const iw = Math.round(width*k), ih = Math.round(height*k);
    const vw = Math.min(w,iw), vh = Math.min(h,ih);
    const px = Math.round(focus[0]*width), py = Math.round(focus[1]*height);
    const dx = Math.round(clamp(px*k - Math.floor(vw/2),0,iw-vw));
    const dy = Math.round(clamp(py*k - Math.floor(vh/2),0,ih-vh));
    const canPan = !!scale && (vw < iw || vh < ih);
    projection = {k,dx,dy,vw,vh,canPan};
    stage.style.width = vw + 'px';
    stage.style.height = vh + 'px';
    for (const [name,n] of Object.entries({'picture-w':iw,'picture-h':ih,'offset-x':-dx,'offset-y':-dy})) {
      stage.style.setProperty('--'+name,n+'px');
    }
    stage.classList.toggle('pannable',canPan);
    $('move').tabIndex = canPan ? 0 : -1;
    for (const b of $('scales').children) press(b,Number(b.dataset.scale) === scale);
    const crop = $('tiles').querySelector('.detail');
    const cw = Math.min(width,crop.clientWidth), ch = Math.min(height,crop.clientHeight);
    $('tiles').style.setProperty('--crop-x',-Math.round(clamp(px-cw/2,0,width-cw))+'px');
    $('tiles').style.setProperty('--crop-y',-Math.round(clamp(py-ch/2,0,height-ch))+'px');
  }

  function pan(x,y) {
    const {k,vw,vh} = projection;
    focus = [x,y].map((p,i) => {
      const size = i ? height : width;
      const half = (i ? vh : vw)/(2*k);
      if (half*2 >= size) return focus[i];
      return clamp(Math.round(p/k),Math.floor(half),size-Math.floor(half))/size;
    });
    layout();
  }

  function wire() {
    for (const button of $('axis').querySelectorAll('button')) button.onclick = () => {
      const possible = groups.filter(g => g.key === button.dataset.fixed);
      if (possible.includes(group)) return;
      const selected = pair.map(p => possible.find(g => g.constant.id === p.id)).find(Boolean);
      show(selected || possible[0]);
    };
    for (const [i,id] of ['left','right'].entries()) {
      $(id).onchange = () => {
        const ids = pair.map(t => t.id);
        if ($(id).value === ids[1-i]) ids.reverse();
        else ids[i] = $(id).value;
        show(group,ids);
      };
      $(id+'-plate').onclick = () => {
        const edge = i ? 0 : 100;
        cut = cut === edge ? 50 : edge;
        split();
        remember();
      };
    }
    $('reverse').onclick = () => show(group,[pair[1].id,pair[0].id],true);
    $('cut').oninput = () => {
      cut = $('cut').valueAsNumber;
      split();
      remember();
    };
    for (const button of $('scales').children) button.onclick = () => {
      scale = Number(button.dataset.scale);
      split();
      layout();
      remember();
    };
    $('move').onpointerdown = e => {
      if (!projection.canPan || !e.isPrimary || e.button !== 0) return;
      $('move').setPointerCapture(e.pointerId);
      const {dx,dy,vw,vh} = projection;
      drag = {id:e.pointerId,x:dx+Math.floor(vw/2)+e.clientX,y:dy+Math.floor(vh/2)+e.clientY};
    };
    $('move').onpointermove = e => {
      if (drag?.id === e.pointerId) pan(drag.x-e.clientX,drag.y-e.clientY);
    };
    $('move').onlostpointercapture = () => {
      drag = null;
      remember();
    };
    $('move').onkeydown = e => {
      const step = {ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[e.key];
      if (!step || !projection.canPan) return;
      e.preventDefault();
      const {dx,dy,vw,vh} = projection;
      const length = e.shiftKey ? 80 : 16;
      pan(dx+Math.floor(vw/2)+step[0]*length,dy+Math.floor(vh/2)+step[1]*length);
      remember();
    };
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
      if ($('screen').open) $('screen').close();
      else expand(true);
    };
    $('screen').onclose = () => expand(false);
    const resize = new ResizeObserver(layout);
    resize.observe($('well'));
    resize.observe($('tiles'));
    window.addEventListener('hashchange',restore);
  }

  async function load() {
    try {
      if (!groups.length) throw Error('No matched pairs.');
      const images = await Promise.all(usable.map(async frame => {
        const image = new Image();
        image.src = frame.file;
        await image.decode();
        return image;
      }));
      width = images[0].naturalWidth;
      height = images[0].naturalHeight;
      if (images.some(img => img.naturalWidth !== width || img.naturalHeight !== height)) {
        throw Error('The saved frames are different sizes.');
      }
      document.documentElement.style.setProperty('--aspect',width/height);
      $('summary').textContent = findings || '';
      $('summary').hidden = !findings;
      $('message').hidden = true;
      stage.hidden = false;
      buildTiles();
      wire();
      ready = true;
      const sequence=location.hash==='#sequence';
      restore();
      if(sequence)$('sequence').scrollIntoView();
    } catch (error) {
      $('message').hidden = false;
      $('message').textContent = 'Cannot open the comparison. Check the local files and matching image dimensions.';
      console.error(error);
    }
  }
  load();
})();
