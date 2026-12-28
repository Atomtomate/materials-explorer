// Classic script so that local files work without a server or fetch().
(() => {
  'use strict';
  const byId = id => document.getElementById(id);
  const el = (tag, text) => Object.assign(document.createElement(tag), {textContent: text});
  const image = key => 'plates/' + key + '.webp';
  const jsonURL = text => 'data:application/json;charset=utf-8,' + encodeURIComponent(text + '\n');
  const title = s => s[0].toUpperCase() + s.slice(1);
  const degrees = value => value.toFixed(1) + '°';
  const base = {readingDeg:34.6, scale:'ink', cut:'table'};
  const views = {
    transit: {
      label: 'Transit', name: 'Transit · 34.6°', settings: base,
      observe: 'Find the vermilion pointer on the lower rail. The zero stroke above it sits between 34° and 35°. The sixth line on the sliding scale gives the fraction.'
    },
    west: {
      label: 'West · 0°', name: 'West limit · 0°', settings: {...base, readingDeg:0},
      observe: 'At the start of travel the two zeros line up. Compare with the east limit to see how the carriage follows the arc while the two stars stay fixed.'
    },
    east: {
      label: 'East · 50°', name: 'East limit · 50°', settings: {...base, readingDeg:50},
      observe: 'The index has travelled 50° from the west limit. Follow the carriage around to the right of the globe and check the gap to the outer fittings.'
    },
    brass: {
      label: 'Brass scale', name: 'Brass scale · 34.6°', settings: {...base, scale:'brass'},
      observe: 'Compare with Transit to isolate the finish. Watch the highlight along the scale and check which degree marks remain visible as it brightens.'
    },
    prism: {
      label: 'Prism cut', name: 'Prism cut · 34.6°', settings: {...base, cut:'prism'},
      observe: 'Compare with Transit to see how the facets break up reflections. Follow the dotted path between the same two stars through both cuts.'
    },
    original: {
      label: 'Original', name: 'Original instrument',
      observe: 'The first design has fine crossed rings, a cut globe and an axial vernier knob. Compare with Transit at the press neck and along the lower edge of the scale.'
    }
  };
  const keys = Object.keys(views);
  let current = 'transit';
  const against = byId('against');
  const compare = byId('compare');
  const steps = document.querySelectorAll('[data-size]');
  const choices = keys.map(key => {
    const {label} = views[key];
    const button = el('button', key === 'transit' ? views[key].name : label);
    button.dataset.view = key;
    const thumb = document.createElement('span');
    thumb.append(Object.assign(new Image(), {src:image(key), alt:''}));
    button.prepend(thumb);
    button.onclick = () => select(key);
    byId('presets').append(button);
    against.add(new Option(label,key));
    return button;
  });
  against.value = 'original';

  function divider(id, value, label) {
    const stage = byId(id);
    stage.append(byId('wipe').content.cloneNode(true));
    const input = stage.querySelector('input');
    input.value = value;
    input.setAttribute('aria-label', label);
    input.oninput = () => {
      stage.style.setProperty('--cut', input.value + '%');
      input.setAttribute('aria-valuetext', input.value + '% from the left');
    };
    input.oninput();
    return input;
  }
  divider('room-view', 24, 'Reveal the original room on the left');

  // Field widths in mm at the target, matching bench() in render.py.
  const whole = {plate:'transit', span:425};
  const zoomSequences = {
    bearing: [
      {...whole, name:'The left bearing',
        note:'Follow the blue arc to the winding head. The four inner rings meet at the same tilted axis.'},
      {plate:'crown', span:162, name:'The winding head',
        note:'Look along the ridges of the brass grip, then follow the spindle into the dark bearing face.'},
      {plate:'collet', span:54, name:'The jewel seat',
        note:'Follow the brass lip around the red stone. Compare the narrow reflection on its edge with the darker metal below.'}
    ],
    vernier: [
      {...whole, name:'The sliding scale',
        note:'Find the short ivory strip below the sloping dark ring. The vermilion pointer travels with this strip.'},
      {plate:'vernier', span:100, name:'The carriage',
        note:'The two screw heads sit outside the graduated insert. Follow its top edge along the fixed ring.'},
      {plate:'dial', span:25, name:'Where the scales meet',
        note:'Follow one division across the narrow gap between the ivory insert and the dark scale. Compare the polished edges with the flat faces.'}
    ],
    glass: [
      {...whole, name:'The twin stars',
        note:'Start with the bright pair inside the globe. The dotted transit connects them behind the moving scale.'},
      {plate:'crystal', span:330, name:'The cut glass',
        note:'Trace the star field from the clear centre toward the angled cuts. Look for changes in colour and direction along the shoulder.'},
      {plate:'opal', span:54, name:'The luminous bead',
        note:'Follow the light from the core of one star to its coloured edge. Look for reflections along the rim of the glass.'}
    ]
  };
  let sequence = 'bearing', distance = 2;
  const sequences = document.querySelectorAll('[data-sequence]');
  const distances = ['Whole','Detail','Macro'].map((label,i) => {
    const button = document.createElement('button');
    button.dataset.distance = i;
    button.append(Object.assign(new Image(), {alt:'', loading:'lazy'}), el('span',label), el('small',''));
    button.onclick = () => { distance=i; showZoom(); };
    byId('zoom-steps').append(button);
    return button;
  });
  function showZoom() {
    const frames = zoomSequences[sequence];
    for (const button of sequences) button.setAttribute('aria-pressed',button.dataset.sequence === sequence);
    distances.forEach((button,i) => {
      button.setAttribute('aria-pressed',i === distance);
      button.querySelector('img').src = image(frames[i].plate);
      button.querySelector('small').textContent = frames[i].span + ' mm';
    });
    const frame = frames[distance];
    const link = byId('zoom-plate');
    const picture = link.querySelector('img');
    picture.src = link.href = image(frame.plate);
    picture.alt = frame.name;
    byId('zoom-size').textContent = '';
    picture.onload = () => {
      const density = (picture.naturalWidth / frame.span).toFixed(1);
      byId('zoom-size').textContent = picture.naturalWidth + ' × ' + picture.naturalHeight + ' · ' + density + ' px/mm';
    };
    byId('zoom-name').textContent = frame.name;
    byId('zoom-note').textContent = frame.note;
  }
  for (const button of sequences) button.onclick = () => { sequence=button.dataset.sequence; showZoom(); };
  showZoom();

  function showFinishTrials(pairs) {
    const stage = byId('finish-view');
    // Keep the handle clear of the 40° numeral even on a narrow phone.
    const cut = divider('finish-view', 64, 'Reveal A on the left');
    const modes = document.querySelectorAll('[data-finish-mode]');
    const sides = [stage.querySelector('.left'), stage.querySelector('img:not(.left)')];
    const buttons = pairs.map(({name}, i) => {
      const button = el('button',name);
      button.dataset.finish = i;
      button.onclick = () => showPair(i);
      byId('finish-choices').append(button);
      return button;
    });

    function showPair(index) {
      const pair = pairs[index];
      buttons.forEach((button,i) => button.setAttribute('aria-pressed',i === index));
      byId('finish-title').textContent = pair.title;
      byId('finish-method').textContent = pair.method;
      byId('finish-note').textContent = pair.note;
      byId('finish-light').hidden = !pair.lighting;
      byId('finish-spec').textContent = [
        pair.width + ' × ' + pair.height + ' px',
        pair.samples && pair.samples + ' samples',
        pair.sharedSeed && 'same seed'
      ].filter(Boolean).join(' · ');
      for (const [i,side] of ['control','revised'].entries()) {
        const link = byId('finish-' + side);
        const label = (i === 0 ? 'A · ' : 'B · ') + pair.labels[i];
        link.querySelector('span').textContent = label;
        link.setAttribute('aria-label','Open full image ' + label);
        sides[i].src = link.href = pair[side];
        sides[i].alt = pair.title + ' · ' + label;
      }
    }

    // Hide the unused side in single-image mode without losing the divider position.
    for (const button of modes) button.onclick = () => {
      const mode = button.dataset.finishMode;
      for (const other of modes) other.setAttribute('aria-pressed',button === other);
      cut.parentElement.hidden = mode !== 'split';
      sides[0].hidden = mode === 'revised';
      sides[1].hidden = mode === 'control';
      sides[0].classList.toggle('left',mode === 'split');
    };
    showPair(0);
  }
  if (window.FINISH_TRIALS?.length) showFinishTrials(window.FINISH_TRIALS);
  else byId('finish').hidden = true;

  // The same native pair drives the two full-frame links and the aligned wipe.
  function showPhysicalTrials(pairs) {
    const plates = byId('physical-plates');
    const stage = byId('physical-view');
    const cut = divider('physical-view', 50, 'Reveal the control on the left');
    const chooser = byId('physical-choices');
    const choices = pairs.map(({name}, index) => {
      const button = el('button',name);
      button.dataset.physical = index;
      button.onclick = () => showPair(index);
      chooser.append(button);
      return button;
    });

    function showPair(index) {
      const pair = pairs[index];
      choices.forEach((button,i) => button.setAttribute('aria-pressed', i === index));
      byId('physical-title').textContent = pair.title;
      byId('physical-spec').textContent = pair.width + ' × ' + pair.height + ' px · ' + pair.samples + ' samples per image';
      byId('physical-method').textContent = pair.method;
      byId('physical-finding').textContent = pair.finding;
      plates.style.setProperty('--native', pair.width + 'px');
      plates.style.setProperty('--ratio', pair.width / pair.height);
      stage.style.aspectRatio = pair.width + ' / ' + pair.height;
      for (const [i,side] of ['control','revised'].entries()) {
        const link = byId('physical-' + side);
        link.href = pair[side];
        link.querySelector('.count').textContent = pair.counts[i].toLocaleString('en-US') + ' triangles';
        const picture = link.querySelector('img');
        picture.width = pair.width;
        picture.height = pair.height;
        picture.src = pair[side];
        picture.alt = pair.title + ' · ' + title(side);
        const overlay = stage.querySelector(i === 0 ? '.left' : 'img:not(.left)');
        overlay.src = pair[side];
        overlay.alt = picture.alt;
      }
      cut.value = 50;
      cut.oninput();
    }

    function layout(split) {
      byId('paired').setAttribute('aria-pressed', !split);
      byId('split-pair').setAttribute('aria-pressed', split);
      stage.hidden = !split;
    }
    byId('paired').onclick = () => layout(false);
    byId('split-pair').onclick = () => layout(true);
    layout(matchMedia('(max-width: 640px)').matches);
    showPair(0);
  }
  if (window.PHYSICAL_TRIALS?.length) showPhysicalTrials(window.PHYSICAL_TRIALS);
  else byId('physical').hidden = true;

  const methodCut = divider('method-view', 44, 'Reveal the untreated sample on the left');
  const trials = {
    facets: {
      title:'Give the glass a shoulder',
      ids:'height · specular',
      text:'The clear table ends in two staggered rows of cut planes. On the right, light catches the narrow bevels and the shaded facets go deep blue. Follow the edge past the upper hoop and check that both stars remain visible.',
      control:'Smooth shoulders'
    },
    quiet: {
      title:'Open a gap above 50°',
      ids:'hierarchy · noise',
      text:'Look just above the 50–60° marks. A patch of white dust crowded the small gold figure on the right. Only the flecks inside that pocket were removed. The other stars, chart lines and reflections keep their positions.',
      control:'Crowded field'
    },
    wear: {
      title:'Follow the grip',
      ids:'wear · roughness',
      text:'The brass on the left has a uniform finish. On the right the crests pick up more light, with softer, darker metal in the grooves. Follow the winding head to the three jaws around the garnet.',
      control:'Uniform gilt'
    }
  };
  let method = 'facets', angle = 'transit';
  const trialButtons = document.querySelectorAll('[data-trial]');
  const angleButtons = document.querySelectorAll('[data-angle]');
  function trial() {
    const subject = method==='wear' ? 'crown' : angle;
    const pair = trials[method];
    const stem = 'method-'+subject;
    byId('angle').hidden = method==='wear';
    byId('method-view').style.aspectRatio = {transit:'1', detail:'396/324', crown:'3/2'}[subject];
    byId('control').src = byId('raw').href = image(stem+'-without-'+method);
    byId('treated').src = byId('finished').href = image(stem);
    byId('control').alt = pair.control;
    byId('treated').alt = pair.title;
    byId('trial-title').textContent = pair.title;
    byId('trial-finding').textContent = pair.text;
    byId('trial-ids').textContent = 'Concepts · '+pair.ids;
    byId('trial-spec').textContent = {
      transit:'Matched bench views at 736 × 736, eight samples each.',
      detail:'Native 396 × 324 region of the 960 px room camera, nine samples each. First light, reading lamp off.',
      crown:'Matched close views at 846 × 564, ten samples each.'
    }[subject];
    for (const b of trialButtons) b.setAttribute('aria-pressed', b.dataset.trial===method);
    for (const b of angleButtons) b.setAttribute('aria-pressed', b.dataset.angle===angle);
    methodCut.value = method==='quiet' ? 67 : 44;
    methodCut.oninput();
  }
  for (const b of trialButtons) b.onclick = () => { method=b.dataset.trial; trial(); };
  for (const b of angleButtons) b.onclick = () => { angle=b.dataset.angle; trial(); };
  trial();
  const wipe = divider('bench', 50, 'Reveal the reference design on the left');
  function difference(a,b) {
    if (!a || !b) return 'The glazing, rings, vernier and mount all change.';
    const edits = [];
    if (a.readingDeg !== b.readingDeg) edits.push('Reading ' + degrees(a.readingDeg) + ' → ' + degrees(b.readingDeg));
    if (a.scale !== b.scale) edits.push('Scale ' + a.scale + ' → ' + b.scale);
    if (a.cut !== b.cut) edits.push('Glass cut ' + a.cut + ' → ' + b.cut);
    return edits.join('  ·  ');
  }
  function showCompare(on) {
    const ref = views[against.value];
    compare.setAttribute('aria-pressed', on);
    wipe.parentElement.hidden = byId('reference').hidden = !on;
    byId('reference').src = image(against.value);
    byId('reference').alt = ref.name + '. ' + ref.observe;
    wipe.setAttribute('aria-label', 'Reveal ' + ref.label + ' on the left');
    byId('caption').textContent = on ? 'Left · ' + ref.label + '   /   Right · ' + views[current].label : views[current].name;
    byId('change').hidden = !on;
    byId('change').textContent = difference(ref.settings,views[current].settings);
    rememberView();
  }
  // Keep the register query and in-page anchors when sharing a comparison.
  function rememberView(){
    const url=new URL(location.href);
    const comparing=compare.getAttribute('aria-pressed')==='true';
    const state={view:current==='transit'?'':current,against:comparing?against.value:'',cut:comparing&&wipe.value!=='50'?wipe.value:''};
    for(const [key,value] of Object.entries(state)){
      if(value)url.searchParams.set(key,value);
      else url.searchParams.delete(key);
    }
    if(url.href!==location.href)history.replaceState(null,'',url);
  }
  wipe.addEventListener('input',rememberView);
  compare.onclick = () => showCompare(compare.getAttribute('aria-pressed') !== 'true');
  against.onchange = () => showCompare(true);

  function select(key) {
    if (compare.getAttribute('aria-pressed') !== 'true') against.value = key === 'transit' ? 'original' : 'transit';
    else if (key === against.value) against.value = current;
    current = key;
    const {name, observe, settings} = views[key];
    choices.forEach((button, i) => {
      const active = keys[i] === key;
      button.setAttribute('aria-pressed', active);
      against.options[i].disabled = active;
    });
    byId('position').textContent = '0' + (keys.indexOf(key)+1) + ' / 06';
    byId('name').textContent = name;
    byId('observe').textContent = observe;
    byId('current').alt = name + '. ' + observe;
    byId('current').src = image(key);
    byId('full-plate').href = image(key);
    byId('settings').hidden = byId('edit').hidden = !settings;
    byId('stock').hidden = !!settings;
    if (settings) byId('settings').href = 'examples/' + key + '.json';
    const rows = settings
      ? [['Reading', degrees(settings.readingDeg)], ['Scale', title(settings.scale)], ['Glass cut', title(settings.cut)]]
      : [['Reading', 'Fixed'], ['Scale', 'Brass'], ['Glass cut', 'Triangular']];
    byId('values').replaceChildren(...rows.flatMap(([field, value]) => [el('dt',field), el('dd',value)]));
    showCompare(compare.getAttribute('aria-pressed') === 'true');
  }
  byId('current').onload = e => {
    byId('resolution').textContent = 'Cycles · ' + e.target.naturalWidth + ' px';
  };
  const query=new URLSearchParams(location.search);
  select(keys.includes(query.get('view'))?query.get('view'):'transit');
  if(keys.includes(query.get('against'))&&query.get('against')!==current){
    against.value=query.get('against');
    const cut=Number(query.get('cut')??50);
    if(Number.isInteger(cut)&&cut>=0&&cut<=100)wipe.value=cut;
    wipe.oninput();
    showCompare(true);
  }
  // Chromium navigates to a file: JSON link even with the download attribute.
  // Use the active preset directly on disk, preserving the authored link over HTTP.
  if (location.protocol === 'file:') byId('settings').onclick = event => {
    event.preventDefault();
    const link = document.createElement('a');
    link.download = current + '.json';
    link.href = jsonURL(JSON.stringify(views[current].settings,null,2));
    link.click();
  };

  const dialog = byId('editor');
  const numeric = byId('degrees');
  const reading = byId('reading');
  const scale = byId('scale');
  const cut = byId('cut');
  let matching;
  // Straighten the two circular scales. Ten divisions on the moving scale
  // span nine on the fixed ring. Work in tenths to keep the ticks coincident.
  function drawScale(value) {
    const tenth = Math.round(value * 10);
    const whole = Math.floor(tenth / 10);
    const index = tenth % 10;
    byId('coincidence').textContent = 'Line ' + index + ' meets ' + (whole + index) + '°';
    const svg = document.querySelector('#rule svg');
    svg.replaceChildren();
    function mark(x, from, to, label, active) {
      const line = document.createElementNS(svg.namespaceURI, 'line');
      line.setAttribute('x1',x);
      line.setAttribute('x2',x);
      line.setAttribute('y1',from);
      line.setAttribute('y2',to);
      if (active) line.classList.add('match');
      svg.append(line);
      if (label === null) return;
      const text = document.createElementNS(svg.namespaceURI, 'text');
      text.setAttribute('x',x);
      text.setAttribute('y',from < 50 ? 22 : 98);
      text.textContent = label;
      if (active) text.classList.add('match');
      svg.append(text);
    }
    for (let i=-1; i<=11; i++) {
      mark(60 + 35*i, 31, 47, (whole + i + 360) % 360, i === index);
    }
    for (let i=0; i<=10; i++) {
      const label = i%5 === 0 || i === index;
      mark(60 + 3.5*(index + 9*i), 56, label ? 74 : 66, label ? i : null, i === index);
    }
  }
  function refresh(event) {
    if (event?.target === reading) numeric.value = reading.value;
    const invalid = !numeric.validity.valid;
    byId('rule').hidden = byId('download').hidden = byId('json').hidden = invalid;
    if (invalid) {
      matching = null;
      byId('match').hidden = true;
      byId('availability').textContent = 'Enter a reading from 0° to 50° in tenths of a degree.';
      return;
    }
    reading.value = numeric.value;
    const settings = {readingDeg:reading.valueAsNumber, scale:scale.value, cut:cut.value};
    drawScale(settings.readingDeg);
    reading.setAttribute('aria-valuetext', degrees(settings.readingDeg));
    matching = keys.find(k => Object.entries(settings).every(([f,v]) => views[k].settings?.[f] === v));
    const json = JSON.stringify(settings,null,2);
    byId('json').textContent = json;
    byId('download').href = jsonURL(json);
    byId('match').hidden = !matching;
    byId('availability').textContent = matching ? 'Saved view · ' + views[matching].name :
      'This combination needs a new Cycles render. Save the JSON and follow the instructions below.';
  }
  function reset() {
    const settings = views[current].settings;
    numeric.value = settings.readingDeg;
    scale.value = settings.scale;
    cut.value = settings.cut;
    refresh();
  }
  byId('edit').onclick = () => {
    reset();
    byId('source').textContent = 'Starting from ' + views[current].name + '.';
    dialog.showModal();
  };
  dialog.oninput = refresh;
  byId('cancel').onclick = () => dialog.close();
  byId('reset').onclick = reset;
  dialog.querySelector('form').onsubmit = event => event.preventDefault();
  byId('match').onclick = () => {
    dialog.close();
    showCompare(false);
    select(matching);
    byId('current').scrollIntoView({block:'nearest'});
  };

  const samples = document.querySelector('.sizes');
  function setSize(value) {
    for (const step of steps) step.setAttribute('aria-pressed', step.dataset.size === value);
    samples.style.setProperty('--size', value + 'px');
    const actual = Math.round(samples.querySelector('img').getBoundingClientRect().width);
    const note = actual < 300 ? 'The stars still separate and the blue arc holds its shape. The little scale is a light strip here. Use the close view or saved reading for tenths.' :
      actual < 500 ? 'The dotted transit and ivory carriage remain easy to find. The fine ticks run together, especially toward the far end of the dial.' :
      'The main numbers, screw slots and collar below the blue arc resolve here. Enlarge the vernier to check which two lines coincide.';
    byId('size-note').textContent = (actual < Number(value) ? 'Fitted to ' + actual + ' CSS px on this screen. ' : '') + note;
  }
  for (const button of steps) button.onclick = () => setSize(button.dataset.size);
  new ResizeObserver(() => setSize(document.querySelector('[data-size][aria-pressed=true]').dataset.size)).observe(samples);
  setSize('360');
})();
