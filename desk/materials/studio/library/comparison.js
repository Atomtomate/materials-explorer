/* Every thumbnail and editor link uses the same resolved scene. */
(() => {
  'use strict';
  const {engine:I,studio:S} = window.Explorer;
  const $ = id => document.getElementById(id);
  const matrix = I.matrix();
  const levels = I.catalog.axes['gauge.construction'].options;
  const ids = matrix.map(I.matrixId);
  const hostNames = new Map(I.catalog.axes['scene.host'].options.map(o => [o.value, o.label]));
  const hosts = new Map();
  const cards = [];
  const compact = matchMedia('(max-width: 979px)');
  const narrow = matchMedia('(max-width: 575px)');
  const label = (doc, key) => I.catalog.axes[key].options.find(o => o.value === doc.values[key]).label;
  const count = i => String(i).padStart(2, '0');
  let selected, host, size, scenes, returnSpec;

  function sceneList(id) {
    if (!hosts.has(id)) {
      const changes = I.hostChanges(id);
      hosts.set(id, I.matrix(id).map(base => {
        const doc = I.patch(base, changes);
        const resolved = I.resolve(doc);
        const level = levels.find(row => row.value === doc.values['gauge.construction']);
        const engraving = label(doc, 'gauge.ornament');
        const style = label(doc, 'presentation.style');
        return {doc, level, engraving, style, src: S.preview(doc),
          name: [level.label, engraving + ' engraving', style + ' shading'].join(' · '),
          reading: resolved.values['gauge.reading'] + '% · ' + resolved.mechanism.pointerClockwiseDeg + '° clockwise'};
      }));
    }
    return hosts.get(id);
  }

  function buildRows() {
    for (const level of levels) {
      const row = document.createElement('section');
      row.className = 'study';
      row.setAttribute('aria-label', 'Level ' + level.value + ', ' + level.label);
      const heading = document.createElement('h2');
      const number = document.createElement('span');
      number.textContent = count(level.value);
      heading.append(number, level.label);
      row.append(heading);
      matrix.forEach((base, index) => {
        if (base.values['gauge.construction'] !== level.value) return;
        const card = document.createElement('button');
        card.className = 'card';
        card.dataset.case = ids[index];
        card.innerHTML = '<span class="short"></span><span class="plate"><img alt="" width="900" height="450" hidden>' +
                         '<span class="absent" hidden>No preview</span></span>';
        card.addEventListener('click', () => select(index));
        row.append(card);
        cards.push(card);
      });
      $('rows').append(row);
    }
  }

  function image(img, src) {
    img.hidden = !src;
    if (src) {
      if (img.getAttribute('src') !== src) img.src = src;
    } else {
      img.removeAttribute('src');
    }
    const empty = img.nextElementSibling;
    if (empty?.classList.contains('absent')) empty.hidden = !!src;
  }

  function mount(id) {
    host = id;
    scenes = sceneList(host);
    document.querySelectorAll('[data-host]').forEach(button => {
      button.setAttribute('aria-pressed', button.dataset.host === host);
    });
    cards.forEach((button, i) => {
      const scene = scenes[i];
      button.querySelector('.short').textContent = scene.engraving + ' · ' + scene.style;
      button.setAttribute('aria-label', [hostNames.get(host), scene.name].join(' · '));
      image(button.querySelector('img'), scene.src);
    });
    const ready = scenes.filter(s => s.src).length;
    $('availability').hidden = ready === scenes.length;
    $('availability').textContent = ready + ' of ' + scenes.length + ' previews bundled for this host. All studies open in the editor.';
  }

  function scale(value) {
    size = value;
    document.body.dataset.scale = value;
    document.querySelectorAll('[data-size]').forEach(button => {
      button.setAttribute('aria-pressed', button.dataset.size === size);
    });
  }

  function updateLink() {
    const params = new URLSearchParams({host, case: ids[selected], size});
    if (returnSpec) params.set('returnSpec', JSON.stringify(returnSpec));
    const hash = params.toString();
    if (location.hash.slice(1) !== hash) history.replaceState(null, '', '#' + hash);
  }

  function select(index, focus = false) {
    selected = (index + scenes.length) % scenes.length;
    const scene = scenes[selected];
    cards.forEach((button, i) => {
      button.setAttribute('aria-pressed', selected === i);
      button.tabIndex = selected === i ? 0 : -1;
    });
    $('counter').textContent = count(selected + 1) + ' / ' + scenes.length;
    $('title').textContent = scene.level.label;
    $('treatment').textContent = scene.engraving + ' engraving · ' + scene.style + ' shading';
    $('parts').textContent = scene.level.parts;
    $('reading').textContent = scene.reading;
    $('identifier').textContent = ids[selected];
    $('summary').textContent = scene.level.label + ' · ' + scene.engraving + ' · ' + scene.style;
    $('detail-id').textContent = ids[selected];
    $('caption').textContent = hostNames.get(host) + ' · ' + scene.name;
    $('enlarge').disabled = !scene.src;
    for (const key of ['picture','thumbnail','full']) image($(key), scene.src);
    $('full').alt = hostNames.get(host) + ', ' + scene.name + ', ' + scene.reading;
    const href = I.link(scene.doc);
    document.querySelectorAll('.editor').forEach(a => a.setAttribute('href', href));
    $('references').setAttribute('href', 'references.html' + href.slice(href.indexOf('#')));
    updateLink();
    if (focus) cards[selected].focus();
  }

  function restore() {
    const params = new URLSearchParams(location.hash.slice(1) || location.search);
    // The header can return to an originating design. Study actions always use
    // the selected matrix specimen, even when it shares the same construction.
    const returns = params.getAll('returnSpec');
    returnSpec = null;
    if (returns.length === 1 && returns[0].length <= 65536) {
      try { returnSpec = I.canonical(I.parse(returns[0])); }
      catch { /* An invalid design leaves the standalone gallery usable. */ }
    }
    const href = returnSpec ? I.link(returnSpec) : 'index.html';
    $('home').setAttribute('href', href);
    $('return').setAttribute('href', href);
    $('return-label').textContent = $('home').title = returnSpec ? 'Return to design' : 'Instrument editor';
    const i = ids.indexOf(params.get('case'));
    mount(hostNames.has(params.get('host')) ? params.get('host') : 'control');
    scale(params.get('size') === 'actual' ? 'actual' : 'fit');
    select(i >= 0 ? i : ids.indexOf('5-dense-physical'));
  }

  buildRows();
  restore();
  window.addEventListener('hashchange', restore);
  $('hosts').addEventListener('click', e => {
    const option = e.target.closest('[data-host]');
    if (option) {
      mount(option.dataset.host);
      select(selected);
    }
  });
  $('sizes').addEventListener('click', e => {
    const option = e.target.closest('[data-size]');
    if (option) {
      scale(option.dataset.size);
      updateLink();
    }
  });
  document.querySelectorAll('[data-step]').forEach(b => {
    b.addEventListener('click', () => select(selected + Number(b.dataset.step)));
  });
  function navigate(event) {
    if (event.altKey || event.metaKey || event.ctrlKey) return;
    const width = narrow.matches ? 2 : 4;
    const targets = {
      ArrowLeft: selected - 1, ArrowRight: selected + 1,
      ArrowUp: selected - width, ArrowDown: selected + width,
      Home: 0, End: scenes.length - 1
    };
    if (!Object.hasOwn(targets, event.key)) return;
    event.preventDefault();
    select(targets[event.key], !$('large').open);
  }
  $('rows').addEventListener('keydown', navigate);
  $('large').addEventListener('keydown', navigate);
  $('jump').addEventListener('click', () => {
    $('matrix').scrollIntoView({block:'start'});
    $('matrix').tabIndex = -1;
    $('matrix').focus({preventScroll:true});
  });
  $('enlarge').addEventListener('click', () => $('large').showModal());
  $('inspect').addEventListener('click', () => $('large').showModal());
  $('close').addEventListener('click', () => $('large').close());
  $('large').addEventListener('click', event => {
    if (event.target === $('large')) $('large').close();
  });

  // Keep the selected study reachable while a phone user browses the lower rows.
  function quickAccess() {
    $('quick').hidden = !compact.matches || $('enlarge').getBoundingClientRect().bottom > 15;
  }
  const observer = new IntersectionObserver(quickAccess);
  observer.observe($('enlarge'));
  compact.addEventListener('change', quickAccess);
  quickAccess();
})();
