(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const {views, defaultId} = window.LAMP_STUDY;
  const profile = views.find(v => v.id === 'profile');
  const defaults = profile.frames.find(f => f.id === defaultId).settings;
  const frame = (v, id) => v.frames.find(f => f.id === id);
  const isRoom = v => ['dawn', 'night'].includes(v.id);
  const source = f => 'evidence/' + f.file;
  const pressed = (btn, on) => btn.setAttribute('aria-pressed', String(on));
  const controls = $('values').elements;
  const text = $('editor').querySelector('textarea');
  let view, current, reference, width = 0, cut = 50, guide = false;

  function button(parent, label, value, action) {
    const b = document.createElement('button');
    b.value = value;
    b.textContent = label;
    b.onclick = action;
    parent.append(b);
  }

  for (const v of views) {
    button($('views'), v.label, v.id, () => {
      if (v === view) return;
      const next = frame(v, current.id) || frame(v, defaultId);
      if (isRoom(view) !== isRoom(v)) cut = isRoom(v) ? 88 : 50;
      show(v, next, reference && frame(v, reference.id), Boolean(reference));
    });
  }

  function buildChoices(v) {
    for (const id of ['left', 'right', 'examples']) $(id).replaceChildren();
    const groups = {atlas:'Design', raised:'Angle', dome:'Shade', jade:'Finish', short:'Reach'};
    const studies = v.frames.filter(f => f.diagnostic);
    if (studies.length) groups[studies[0].id] = 'Study';
    $('examples').classList.toggle('paired', v.frames.length > 3);
    $('examples').classList.toggle('poses', v.frames.length === 3);
    for (const f of v.frames) {
      if (v.frames.length > 3 && groups[f.id]) {
        const label = document.createElement('span');
        label.textContent = groups[f.id];
        $('examples').append(label);
      }
      button($('examples'), f.label, f.id, () => select('right', f));
      if (f.diagnostic) {
        const study = $('examples').lastElementChild;
        study.classList.add('diagnostic');
        study.title = 'Inspection only · ' + f.label;
        if (studies.length === 1) study.classList.add('single');
      }
      for (const id of ['left', 'right']) $(id).add(new Option(f.label, f.id));
    }
  }

  function select(side, f) {
    const other = side === 'left' ? current : reference;
    if (f === other) swap();
    else if (side === 'left') show(view, current, f);
    else show(view, f, reference);
  }

  function swap() {
    show(view, reference, current);
  }
  $('swap-sides').onclick = swap;
  for (const side of ['left', 'right']) $(side).onchange = () => select(side, frame(view, $(side).value));
  $('compare').onclick = () => {
    cut = isRoom(view) ? 88 : 50;
    show(view, current, null, !reference);
  };

  function remember() {
    const params = new URLSearchParams({view: view.id, frame: current.id});
    if (reference) {
      params.set('ref', reference.id);
      if (cut !== 50) params.set('cut', cut);
    }
    if (width) params.set('width', width);
    if (guide && current.ray) params.set('aim', '1');
    history.replaceState(null, '', '#' + params);
  }

  function restore() {
    const params = new URLSearchParams(location.hash.slice(1));
    const v = views.find(v => v.id === params.get('view')) || profile;
    const value = Number(params.get('cut') ?? 50);
    cut = Number.isInteger(value) && value >= 0 && value <= 100 ? value : 50;
    width = [240, 360, 560].find(w => w === Number(params.get('width'))) || 0;
    guide = params.get('aim') === '1';
    show(v, frame(v, params.get('frame')) || frame(v, defaultId), frame(v, params.get('ref')));
  }

  // Only the beam plates have measured camera coordinates for the page hit.
  function aim(id, f) {
    const svg = $(id);
    svg.toggleAttribute('hidden', !guide || !f?.ray);
    if (!guide || !f?.ray) return;
    const [[sx, sy], [tx, ty]] = f.ray;
    const line = svg.querySelector('line');
    line.setAttribute('x1', sx * 1500);
    line.setAttribute('y1', sy * 1000);
    line.setAttribute('x2', tx * 1500);
    line.setAttribute('y2', ty * 1000);
    for (const dot of svg.querySelectorAll('circle')) {
      dot.setAttribute('cx', tx * 1500);
      dot.setAttribute('cy', ty * 1000);
    }
  }
  function guides() {
    if (!current.ray) guide = false;
    $('guide').hidden = !current.ray;
    pressed($('guide'), guide);
    $('guide').textContent = guide ? 'Hide aim' : 'Show aim';
    aim('aim', current);
    aim('left-aim', reference);
  }
  $('guide').onclick = () => {
    guide = !guide;
    guides();
    remember();
  };

  function split() {
    $('stage').style.setProperty('--cut', cut + '%');
    $('reveal').value = cut;
    if (reference) {
      $('reveal').setAttribute('aria-valuetext', cut + '% ' + reference.label + ', ' + (100 - cut) + '% ' + current.label);
    }
  }
  $('reveal').oninput = e => {
    cut = Number(e.target.value);
    split();
    remember();
  };

  function show(v, selected, left, compare = !!left) {
    if (v !== view) buildChoices(v);
    view = v;
    current = selected;
    reference = compare && v.frames.length > 1 ?
      [left, frame(v, selected.id === defaultId ? 'original' : defaultId), ...v.frames].find(f => f && f !== selected) : null;
    $('error').hidden = $('unavailable').hidden = true;
    for (const b of $('views').children) pressed(b, v.id === b.value);
    for (const b of $('examples').querySelectorAll('button')) pressed(b, selected.id === b.value);
    $('compare').disabled = v.frames.length < 2;
    pressed($('compare'), !!reference);
    $('examples').hidden = !!reference;
    $('pair').hidden = $('wipe').hidden = !reference;
    $('series').textContent = String(views.indexOf(v) + 1).padStart(2, '0') + ' / ' + String(views.length).padStart(2, '0') + ' · ' + v.label;
    const study = selected.diagnostic ? selected : reference?.diagnostic ? reference : null;
    $('concept').hidden = !study;
    if (study) {
      const method = $('method-' + study.method).querySelector('h3 a');
      $('concept').href = method.href;
      $('concept').querySelector('span').textContent = method.textContent;
    }
    $('description').textContent = reference?.diagnostic ? 'Left · ' + reference.note : v.description;
    $('name').textContent = (reference ? 'Right · ' : '') + selected.label;
    $('note').textContent = selected.note || '';
    $('readings').replaceChildren();
    for (const [label, value] of Object.entries(selected.stats || {})) {
      const dt = document.createElement('dt'), dd = document.createElement('dd');
      dt.textContent = label;
      dd.textContent = value;
      $('readings').append(dt, dd);
    }
    $('edit').hidden = !!selected.diagnostic;
    $('inspection').hidden = !selected.diagnostic;
    $('edit').querySelector('span').textContent = !selected.settings || (study && selected.id === defaultId) ? 'Edit Atlas' : 'Edit settings';
    $('current').src = $('open').href = source(selected);
    $('open').title = 'Open full ' + selected.label + ' render in a new tab';
    $('current').alt = [v.label, selected.label, selected.note].filter(Boolean).join(' · ');
    if (reference) {
      $('reference').src = source(reference);
      $('reference').alt = [v.label, reference.label, reference.note].filter(Boolean).join(' · ');
      $('left').value = reference.id;
      $('right').value = selected.id;
    }
    document.documentElement.style.setProperty('--ratio',
      v.id === 'profile' ? 4 / 3 : isRoom(v) ? 16 / 9 : 3 / 2);
    guides();
    split();
    resize();
    remember();
  }

  for (const id of ['current', 'reference']) $(id).onerror = () => {
    if (id === 'current' || reference) $('unavailable').hidden = false;
  };

  // A requested proof width is meaningful only if the viewport can show it in full.
  function resize() {
    const available = $('mount').clientWidth;
    if (!available || $('large').open) return;
    if (width > available) width = 0;
    for (const b of $('widths').children) {
      b.hidden = Number(b.dataset.width) > available;
      pressed(b, width === Number(b.dataset.width));
    }
    $('stage').style.setProperty('--width', width ? width + 'px' : '100%');
    $('size').textContent = (width || available) + ' px';
  }
  for (const b of $('widths').children) b.onclick = () => {
    width = Number(b.dataset.width);
    resize();
    remember();
  };
  new ResizeObserver(resize).observe($('mount'));

  $('expand').onclick = () => {
    $('large-label').textContent = [view.label, reference?.label, current.label].filter(Boolean).join(' · ');
    $('large').append($('stage'));
    $('large').showModal();
    if (reference) $('reveal').focus();
  };
  $('large').onclose = () => {
    $('mount').prepend($('stage'));
    resize();
  };

  // Keep the draft in the dialog separate from the displayed Cycles render.
  // Match every field, including controls that do not visibly affect a detail.
  function match(values) {
    return [view, profile].flatMap(v => v.frames.map(f => ({v, f}))).find(({f}) =>
      f.settings && Object.keys(defaults).every(k => f.settings[k] === values[k]));
  }

  function draft() {
    const values = {};
    for (const key of Object.keys(defaults)) {
      const input = controls[key];
      values[key] = input.type === 'number' ? input.valueAsNumber : input.value;
    }
    return values;
  }

  // Orthographic construction in millimetres. Origin at the pivot, +Y down
  // on paper. Only centres and the panel axis are measured. Outlines are guides.
  function draw({angleDeg, reachMm, shade, finish}) {
    const angle = angleDeg * Math.PI / 180;
    const c = Math.cos(angle), s = Math.sin(angle);
    const rod = Math.hypot(.54, .84, .22);
    const rx = .54 / rod, ry = .84 / rod;
    const x = -98 * c + 55 * s, y = 98 * s + 55 * c;
    const travel = (270 - y) / (151 * s + 215 * c);
    const hit = x + travel * (-151 * c + 215 * s);
    $('arm').setAttribute('transform', 'rotate(' + -angleDeg + ')');
    $('rod').setAttribute('x2', rx * 106);
    $('rod').setAttribute('y2', ry * 106);
    $('weight').setAttribute('cx', rx * reachMm);
    $('weight').setAttribute('cy', ry * reachMm);
    $('hood').setAttribute('d', {
      bell: 'M-53 8Q-45-2-42-19Q-37-32-14-35H14Q37-32 42-19Q45-2 53 8Z',
      cone: 'M-53 8L-23-33L-14-35H14L23-33L53 8Z',
      dome: 'M-53 8Q-51-28-14-35H14Q51-28 53 8Z'
    }[shade]);
    $('hood').setAttribute('fill', {brass:'#886536', ink:'#213d65', jade:'#196556'}[finish]);
    $('ray').setAttribute('x1', x);
    $('ray').setAttribute('y1', y);
    $('ray').setAttribute('x2', hit);
    $('ray').setAttribute('y2', 270);
    $('spot').setAttribute('cx', hit);
    $('height').textContent = (270 - 91 * s - 37 * c).toFixed(1) + ' mm';
    $('hit').textContent = (526 + hit).toFixed(1) + ', ' + (-67 + travel * 152).toFixed(1) + ' mm';
  }

  function review() {
    const valid = $('values').checkValidity();
    const settings = draft();
    const exact = valid && match(settings);
    document.querySelector('.projection').classList.toggle('invalid', !valid);
    if (valid) draw(settings);
    else $('height').textContent = $('hit').textContent = '—';
    for (const range of $('values').querySelectorAll('[data-for]')) {
      const value = settings[range.dataset.for];
      if (Number.isFinite(value)) range.value = value;
    }
    text.value = valid ? JSON.stringify(settings, null, 2) : '';
    $('copy').disabled = $('download').disabled = !valid;
    $('show').disabled = !exact;
    $('status').textContent = '';
    $('match').textContent = !valid ? 'Enter a number within each range.' :
      exact ? 'Saved render · ' + exact.v.label + ' / ' + exact.f.label :
      'No saved render matches these settings. Save the JSON and render it locally in Blender.';
  }
  function populate(values) {
    for (const [k, value] of Object.entries(values)) controls[k].value = value;
    review();
  }
  function edit(values) {
    populate(values);
    $('editor').showModal();
  }
  $('edit').onclick = () => edit(current.settings || defaults);
  $('reset').onclick = () => populate(defaults);
  $('values').oninput = ({target}) => {
    if (target.dataset.for) controls[target.dataset.for].value = target.value;
    review();
  };
  $('values').onsubmit = e => e.preventDefault();
  $('show').onclick = () => {
    const {v, f} = match(draft());
    $('editor').close();
    show(v, f);
    focusStudy();
  };
  $('copy').onclick = async () => {
    try {
      await navigator.clipboard.writeText(text.value);
      $('status').textContent = 'Settings copied.';
    } catch {
      text.focus();
      text.select();
      $('status').textContent = 'Press Ctrl+C or ⌘C to copy.';
    }
  };
  $('download').onclick = () => {
    const link = document.createElement('a');
    link.href = URL.createObjectURL(new Blob([text.value + '\n'], {type: 'application/json'}));
    link.download = 'reading-lamp-' + (match(draft())?.f.id || 'custom') + '.json';
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 5000);
  };
  $('load').onclick = () => $('file').click();
  $('file').onchange = async () => {
    const file = $('file').files[0];
    if (!file) return;
    $('file').value = '';
    try {
      if (file.size > 16384) throw Error();
      const values = JSON.parse(await file.text());
      if (!values || typeof values !== 'object' || Array.isArray(values)) throw Error();
      for (const [key, value] of Object.entries(values)) {
        if (!Object.hasOwn(defaults, key)) throw Error();
        const input = controls[key];
        if (input.type === 'number') {
          if (!Number.isFinite(value) || value < Number(input.min) || value > Number(input.max)) throw Error();
        } else if (![...input.options].some(o => o.value === value)) throw Error();
      }
      $('error').hidden = true;
      edit({...defaults, ...values});
    } catch {
      $('error').textContent = 'Choose a lamp JSON with valid angle, reach, finish and shade values.';
      $('error').hidden = false;
    }
  };

  function focusStudy() {
    $('title').focus({preventScroll: true});
    $('study').scrollIntoView();
  }
  for (const link of document.querySelectorAll('.plates a, #methods .test')) link.onclick = e => {
    if (!e.metaKey && !e.ctrlKey && !e.shiftKey && !e.altKey) focusStudy();
  };
  window.addEventListener('hashchange', restore);
  restore();
})();
