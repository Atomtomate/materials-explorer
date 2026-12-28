/* Compare two exact offline renders and inspect the patch against the incoming design. */
(() => {
  'use strict';
  const {engine:I,studio:S} = window.Explorer;
  const $ = id => document.getElementById(id);
  const recipes = new Map(I.catalog.recipes.filter(r => r.reference).map(r => [r.reference, r]));
  const references = window.referenceShelf.filter(ref => recipes.has(ref.id));
  const axes = I.catalog.axes;
  const defaults = I.create();
  const buttons = [];
  let active, base, error, side = 'source';

  function option(path, value) {
    return axes[path].options.find(o => o.value === value).label;
  }

  function describe(doc) {
    const v = I.resolve(doc).values;
    return [option('scene.view',v['scene.view']), v['gauge.reading'] + '%',
      option('gauge.alloy',v['gauge.alloy']) + ' housing', 'Level ' + v['gauge.construction'],
      option('environment.id',v['environment.id']), v['light.kelvin'] + ' K'].join(' · ');
  }

  function element(tag, text, className) {
    const node = document.createElement(tag);
    node.textContent = text;
    if (className) node.className = className;
    return node;
  }

  function loadDesign() {
    try {
      base = location.hash ? I.fromHash(location.hash) : defaults;
      error = null;
    } catch (e) {
      base = null;
      error = 'This design link is invalid. No settings were applied.';
    }
    const href = base ? I.link(base) : 'index.html';
    $('return').setAttribute('href', href);
    $('return').textContent = base && location.hash ? 'Return to design' : 'Instrument editor';
    if (base) {
      const params = new URLSearchParams({host:base.values['scene.host'], case:I.matrixId(base), returnSpec:JSON.stringify(base)});
      $('comparison').setAttribute('href', 'comparison.html#' + params);
    } else $('comparison').setAttribute('href', 'comparison.html');
  }

  function drawShelf() {
    for (const [i, ref] of references.entries()) {
      const button = document.createElement('button');
      button.dataset.reference = ref.id;
      const thumbnail = document.createElement('img');
      thumbnail.alt = '';
      button.append(thumbnail, element('span', ref.title));
      button.addEventListener('click', () => select(i));
      buttons.push(button);
      $('shelf').append(button);
    }
  }

  function displayValue(path, value) {
    if (path === 'gauge.label') return JSON.stringify(value);
    const unit = axes[path].unit || '';
    return value + (!unit || unit === '°' || unit === '%' ? '' : ' ') + unit;
  }

  function sourceName(path, source) {
    if (source.startsWith('environments/')) return source.split('/')[1];
    if (source === path) return axes[path].inherits ? 'Local override' : 'Direct';
    return source;
  }

  function inspect(before, after, recipe, example) {
    const a = I.resolve(before), b = I.resolve(after), delta = I.diff(before, after);
    const changed = new Set([...delta.values, ...delta.effective, ...delta.sources].map(d => d.path));
    const kept = I.keys.filter(k => axes[k].inherits && a.sources[k] === k &&
      Object.hasOwn(recipe.changes, axes[k].inherits) && !Object.hasOwn(recipe.changes, k));
    $('recipe-id').textContent = 'Recipe · ' + recipe.id;
    $('basis').textContent = example ? 'Default example' : 'Your design';
    $('settings').textContent = JSON.stringify(recipe.changes, null, 2);
    $('diff').textContent = JSON.stringify(delta, null, 2);
    $('summary').textContent = changed.size
      ? [delta.values.length + ' direct', delta.effective.length + ' effective',
         delta.sources.length + (delta.sources.length === 1 ? ' source change' : ' source changes')].join(' · ')
      : 'The recipe already matches these settings.';
    if (kept.length) $('summary').textContent += ' · ' + kept.length + (kept.length === 1 ? ' override kept' : ' overrides kept');
    $('changes').replaceChildren();
    for (const path of I.keys) {
      if (!changed.has(path) && !kept.includes(path)) continue;
      const row = document.createElement('tr');
      row.dataset.path = path;
      const field = element('th', axes[path].label);
      field.scope = 'row';
      field.append(element('code', path));
      const left = element('td', displayValue(path, a.values[path]));
      const right = element('td', displayValue(path, b.values[path]));
      if (a.values[path] !== b.values[path]) right.classList.add('new-value');
      const from = a.sources[path], to = b.sources[path];
      const origin = element('td', kept.includes(path) ? 'Kept override' :
        (from === to ? '' : sourceName(path, from) + ' → ') + sourceName(path, to));
      origin.title = from === to ? to : from + ' → ' + to;
      origin.dataset.before = from;
      origin.dataset.after = to;
      if (kept.includes(path)) row.classList.add('kept');
      row.append(field, left, right, origin);
      $('changes').append(row);
    }
    $('changes').closest('table').hidden = !changed.size && !kept.length;
  }

  function showLink(link, doc) {
    link.hidden = !doc;
    if (doc) link.setAttribute('href', I.link(doc));
    else link.removeAttribute('href');
  }

  function compare(ref) {
    const origin = Explorer.station(base) ? I.create({'scene.host':'station'}) : defaults;
    const recipe = Explorer.model(origin).catalog.recipes.find(r=>r.reference===ref.id);
    const example = I.patch(origin, recipe.changes);
    let next = null, issue = error;
    if (base) {
      try {
        next = I.patch(base, recipe.changes);
      } catch (e) {
        if (e.issue?.code !== 'LOCKED') throw e;
        issue = e.issue.message + ' No settings changed.';
      }
    }
    // Show an intact default pair when either custom preview is unavailable.
    // The change table and Apply link still describe the user's actual patch.
    const exact = next && S.preview(base) && S.preview(next);
    const custom = !!(location.hash && exact);
    const before = custom ? base : origin;
    const after = custom ? next : example;
    $('before-kind').textContent = $('preview-kind').textContent = custom ? 'Your design' : 'Default example';
    $('source-name').textContent = option('scene.host', before.values['scene.host']);
    $('recipe-name').textContent = recipe.name;
    $('scope').textContent = describe(before);
    $('transfer').textContent = custom && exact !== S.preview(example) ? describe(after) : ref.caption;
    for (const [view, image, missing, doc, name] of [
      ['source', 'original', 'before-missing', before, 'source-name'],
      ['instrument', 'preview', 'missing', after, 'recipe-name']
    ]) {
      const src = S.preview(doc);
      $(image).hidden = !src;
      $(missing).hidden = !!src;
      document.querySelector('[data-view="' + view + '"]').disabled = !src;
      document.querySelector('[data-side="' + view + '"]').disabled = !src;
      if (src) $(image).src = src;
      else $(image).removeAttribute('src');
      $(image).alt = $(name).textContent + ' · ' + describe(doc);
    }

    if (base) {
      const host = axes['scene.host'].options.find(opt => opt.value === base.values['scene.host']);
      const locks = base.locks.length;
      $('context').textContent = [host.label, base.values['gauge.reading'] + '%',
        locks ? locks + (locks === 1 ? ' lock' : ' locks') : 'Unlocked'].join(' · ');
    } else $('context').textContent = 'Design unavailable';
    $('issue').hidden = !issue;
    $('issue').textContent = issue || '';
    $('status').textContent = !next ? 'Both images and the changes below use a separate default design.'
      : !exact && location.hash ? 'The images compare default examples. The table shows your changes. Open the editor to see your version.'
      : 'The editor opens a copy with the recipe applied. All other settings stay in place.';
    showLink($('apply'), next);
    showLink($('example'), !next || (location.hash && !exact) ? example : null);
    $('example').classList.toggle('action', !next);
    inspect(next ? base : origin, next || example, recipe, !next || !location.hash);
  }

  function zoom(which) {
    if ($('original').hidden && $('preview').hidden) return $('viewer').close();
    side = $('original').hidden || (which === 'instrument' && !$('preview').hidden) ? 'instrument' : 'source';
    const img = side === 'source' ? $('original') : $('preview');
    $('full').src = img.getAttribute('src');
    $('full').alt = img.alt;
    $('caption').textContent = $(side === 'source' ? 'source-name' : 'recipe-name').textContent;
    $('zoom-counter').textContent = $('counter').textContent;
    document.querySelectorAll('[data-side]').forEach(button => {
      button.setAttribute('aria-pressed', button.dataset.side === side);
    });
  }

  function centreThumbnail() {
    const shelf = $('shelf'), button = buttons[active];
    shelf.scrollLeft = button.offsetLeft - (shelf.clientWidth - button.clientWidth)/2;
  }

  function select(index, focus = false) {
    active = (index + references.length) % references.length;
    const ref = references[active];
    buttons.forEach((b, i) => {
      b.setAttribute('aria-pressed', i === active);
      b.tabIndex = i === active ? 0 : -1;
    });
    $('counter').textContent = '0' + (active + 1) + ' / 0' + references.length;
    compare(ref);
    if ($('viewer').open) zoom(side);
    if (focus) buttons[active].focus({preventScroll:true});
    centreThumbnail();
    const url = new URL(location.href);
    url.searchParams.set('reference', ref.id);
    try {
      history.replaceState({reference:ref.id}, '', url);
    } catch {
      // Some local-file browsers disallow editing the query string.
      history.replaceState({reference:ref.id}, '');
    }
  }

  function restore() {
    const requested = history.state?.reference || new URLSearchParams(location.search).get('reference');
    const index = references.findIndex(ref => ref.id === requested);
    loadDesign();
    buttons.forEach((button, i) => {
      const ref = references[i];
      button.querySelector('img').src = '../patterns/' + (Explorer.station(base) ? ref.stationFile : ref.file);
    });
    select(index >= 0 ? index : references.findIndex(ref => ref.id === 'parlour'));
  }

  function keys(e) {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    const jump = {ArrowLeft:active-1, ArrowRight:active+1, Home:0, End:references.length-1};
    if (!Object.hasOwn(jump, e.key)) return;
    e.preventDefault();
    select(jump[e.key], !$('viewer').open);
  }

  drawShelf();
  restore();
  new ResizeObserver(centreThumbnail).observe($('shelf'));
  window.addEventListener('hashchange', restore);
  $('shelf').addEventListener('keydown', keys);
  $('viewer').addEventListener('keydown', keys);
  document.querySelectorAll('[data-step]').forEach(button => {
    button.addEventListener('click', () => select(active + Number(button.dataset.step)));
  });
  document.querySelectorAll('[data-view]').forEach(button => {
    button.addEventListener('click', () => {
      zoom(button.dataset.view);
      $('viewer').showModal();
    });
  });
  document.querySelectorAll('[data-side]').forEach(button => {
    button.addEventListener('click', () => zoom(button.dataset.side));
  });
  $('close').addEventListener('click', () => $('viewer').close());
})();
