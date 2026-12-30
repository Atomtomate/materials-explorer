(() => {
  'use strict';
  const { groups, concepts, byId, examples, examplesFor, sources, shelves, find } = DesignConcepts;
  const $ = selector => document.querySelector(selector);
  const query = $('#query'), collection = $('#collection'), reveal = $('#reveal');
  const choices = [...document.querySelectorAll('#choices button')];
  const mobile = matchMedia('(max-width: 760px)');
  const node = (tag, text, cls) => {
    const element = document.createElement(tag);
    if (text) element.textContent = text;
    if (cls) element.className = cls;
    return element;
  };
  function link(label, url) {
    const a = node('a', label);
    a.href = url;
    return a;
  }
  function credit(source, label) {
    const a = link(label + ' ↗', source.url);
    a.target = '_blank';
    a.rel = 'noopener noreferrer';
    return a;
  }
  for (const [id, title] of Object.entries({all: 'All concepts', studies: 'Studies',
    ...Object.fromEntries(Object.entries(shelves).map(([key, [title]]) => [key, title])),
    ...Object.fromEntries(Object.entries(sources).map(([key, source]) => [key, source.title]))})) {
    collection.add(new Option(title + ' · ' + find('', id).length, id));
  }

  function route(id, scope = collection.value, search = query.value.trim()) {
    const params = new URLSearchParams();
    if (id) params.set('concept', id);
    if (scope !== 'all') params.set('collection', scope);
    if (search) params.set('q', search);
    return '#' + params;
  }
  function expand(open) {
    $('#browse').setAttribute('aria-expanded', open);
  }
  function index(rows, current, suggestion) {
    const source = sources[collection.value];
    const searching = Boolean(query.value.trim());
    const container = $('#results');
    const list = (items, numbered = false) => {
      const ul = node('ul');
      for (const c of items) {
        const a = link(c.title, route(c.id));
        if (!numbered) {
          a.setAttribute('aria-label', c.title);
          const hit = suggestion?.hits.find(hit=>hit.c===c);
          a.append(node('small', hit ? hit.matched.join(' · ') : c.need));
        }
        if (numbered) {
          const order = Object.keys(source.terms).indexOf(c.id) + 1;
          a.prepend(node('span', String(order).padStart(2, '0')));
        }
        if (c === current) a.setAttribute('aria-current', 'page');
        const li = node('li');
        li.append(a);
        ul.append(li);
      }
      return ul;
    };
    container.replaceChildren();
    $('#heading').textContent = suggestion && rows.length ? 'Suggested techniques'
      : searching ? rows.length + (rows.length === 1 ? ' match' : ' matches')
      : source ? source.title : 'What do you need?';
    $('#browse').firstChild.textContent = searching ? 'Matches · ' + rows.length : source ? source.title : 'Browse by need';
    $('.index-head .reset').hidden = !searching && collection.value === 'all';
    if (suggestion && rows.length) {
      container.append(list(rows));
    } else if (source) {
      container.append(list(rows, true));
    } else {
      for (const [key, title] of Object.entries(groups)) {
        const items = rows.filter(c => c.group === key);
        if (!items.length) continue;
        const section = node('details'), summary = node('summary', title);
        section.open = searching || items.includes(current);
        summary.append(node('span', String(items.length)));
        section.append(summary, list(items));
        container.append(section);
      }
    }
    container.classList.toggle('suggestions',Boolean(suggestion && rows.length));
    $('#credit').replaceChildren();
    if (source) $('#credit').append(credit(source, 'Reel by ' + source.author));
  }

  function split(value) {
    reveal.value = value;
    const [a, , b] = choices;
    reveal.setAttribute('aria-valuetext', value + '% ' + a.textContent + ', ' + (100 - value) + '% ' + b.textContent);
    $('#viewer').style.setProperty('--split', value + '%');
    $('.rule').hidden = value === 0 || value === 100;
    for (const choice of choices) choice.setAttribute('aria-pressed', Number(choice.dataset.value) === value);
  }
  reveal.addEventListener('input', () => split(reveal.valueAsNumber));
  for (const choice of choices) choice.onclick = () => split(Number(choice.dataset.value));

  // Pair the diagnosis with the relevant existing experiment. The normal
  // concept view keeps its original examples and comparison labels.
  const demonstrations = {
    pull: {
      subject:'Drawer pull', labels:['Hanging','Lifted'],
      images:['../reflections/seats/lamp-pull-set.webp','../reflections/seats/lamp-pull-set-up.webp'],
      caption:'Switch between poses. The shadow moves from the wood above the grip to the upper trim.'
    },
    atlas: {
      subject:'Celestial atlas', labels:['Sparse grid','Fine grid'],
      images:['../scenes/studies/atlas/coarse.webp','../scenes/studies/atlas/lift.webp'],
      caption:'With the print removed, you can follow the underside of each lifted leaf. A finer mesh smooths corners but barely changes the gaps.'
    },
    'star-glass': {
      subject:'Star Glass', labels:['Bare glass','Coated glass'],
      images:['../scenes/studies/star_glass/plates/physics-detail-refraction.webp','../scenes/studies/star_glass/plates/physics-detail-coating.webp'],
      caption:'Follow the faint stars through the bright patch. Only the glass coating changes.'
    },
    'reading-lamp': {
      subject:'Reading lamp', labels:['Lamp off','Lamp on'],
      images:['../scenes/frames/0000-off.webp','../scenes/frames/0000-on.webp'],
      caption:'Compare the light on the atlas and the desk. Both views use the same midnight setting.'
    }
  };
  function compare(c, check) {
    const trial = check?.comparison;
    const example = trial || demonstrations[check?.id];
    const { images, labels, subject } = example || ConceptComparisons[c.id];
    $('#viewer').dataset.concept = c.id;
    $('#viewer').dataset.demo = trial ? check.id + '-' + trial.id : check?.id || '';
    const frame = $('#images');
    frame.style.aspectRatio = '';
    frame.replaceChildren(...labels.map((label, i) => {
      if (!images) {
        const canvas = conceptIllustration(c.id, i === 1);
        canvas.setAttribute('role', 'img');
        canvas.setAttribute('aria-label', c.title + ' illustration · ' + label);
        return canvas;
      }
      const pic = new Image();
      pic.alt = subject + ' · ' + label;
      // The full finish plates have different proportions from the room crops.
      if (trial && i === 0) pic.onload = () => {
        if (pic.isConnected) frame.style.aspectRatio = pic.naturalWidth + ' / ' + pic.naturalHeight;
      };
      pic.src = trial ? '../' + images[i] : images[i];
      pic.draggable = false;
      if (!trial && check?.id==='reading-lamp') {
        const crop = node('div');
        crop.append(pic);
        return crop;
      }
      return pic;
    }));
    choices[0].textContent = labels[0];
    choices[2].textContent = labels[1];
    // Switching the viewpoint or cropping a scene makes a wipe hard to read.
    split(check?.id==='pull' || ['camera', 'ssr'].includes(c.id) ? 100 : 50);
    $('#category').textContent = groups[c.group] + '  /  ' + (subject || 'Illustration');
    $('#check').textContent = trial ? check.check : example?.caption || c.check;
  }

  function detail(c, rows, suggestion) {
    $('#name').textContent = c.title;
    document.title = c.title + ' · Concepts · Materials Explorer';
    const checks = suggestion?.checks?.filter(check=>check.methods.includes(c.id)) || [];
    $('#description').textContent = checks[0]?.apply || c.description;
    const diagnosis = $('#diagnosis');
    diagnosis.hidden = !checks.length;
    diagnosis.replaceChildren();
    // Keep both links visible for a joint finish question. The wipe and
    // copied prompt still describe only the currently selected technique.
    const otherTrials = checks.some(check=>check.comparison)
      ? suggestion.checks.filter(check=>check.comparison && !checks.includes(check)) : [];
    for (const check of [...checks,...otherTrials]) {
      const card = node('div');
      card.append(link(check.title + ' →', '../' + check.href));
      if (!check.comparison) card.append(node('p',check.check));
      diagnosis.append(card);
    }
    $('#prompt').textContent = checks.length ? checks.map(check => check.apply + ' ' + check.check).join(' ')
      : suggestion ? c.apply : c.prompt;
    $('#copy span').textContent = 'Copy prompt';
    compare(c,checks[0]);
    $('.step').hidden = rows.length < 2;
    for (const [selector, delta] of [['#previous', -1], ['#next', 1]]) {
      const item = rows[(rows.indexOf(c) + delta + rows.length) % rows.length];
      $(selector).href = route(item.id);
      $(selector).title = item.title;
    }
    const studies = $('#studies');
    studies.replaceChildren();
    if (checks.length) studies.append(link('Original technique example', route(c.id,'all','')));
    for (const key of examplesFor(c.id)) {
      studies.append(link(examples[key].title + ' example', '../../../../examples/constellate/index.html#' + key));
    }
    if (c.study) studies.append(link(...c.study));
    $('#related').replaceChildren(...c.related.map(id =>
      link(byId.get(id).title, rows.includes(byId.get(id)) ? route(id) : route(id, 'all', ''))));
    const credits = $('#sources');
    credits.replaceChildren();
    for (const s of Object.values(sources)) {
      if (!s.terms[c.id]) continue;
      const number = Object.keys(s.terms).indexOf(c.id) + 1;
      credits.append(credits.childNodes.length ? '  ·  ' : 'Reel captions  ',
        credit(s, s.title + ' #' + number + ' by ' + s.author));
    }
  }

  function render(focus = false) {
    const args = new URLSearchParams(location.hash.slice(1));
    const requested = args.get('concept');
    const q = (args.get('q') || '').slice(0, query.maxLength);
    if (query.value.trim() !== q) query.value = q;
    collection.value = args.get('collection') || 'all';
    if (!collection.value) collection.value = 'all';
    const {rows, selection} = ConceptMatcher.search(q, collection.value);
    const current = rows.find(c => c.id === requested) ||
      (q && rows.find(c => c.title.toLowerCase().startsWith(q.toLowerCase()))) || rows[0];
    index(rows, current, selection);
    $('#detail').hidden = !current;
    $('#empty').hidden = Boolean(current);
    if (current) {
      detail(current, rows, selection);
      $('#status').textContent = rows.length + ' concepts. Showing ' + current.title;
    } else {
      document.title = 'Concepts library · Materials Explorer';
      $('#status').textContent = 'No matching concepts';
    }
    if (focus) {
      expand(false);
      if (current) $('#name').focus({preventScroll: true});
      window.scrollTo(0, 0);
    }
  }
  window.addEventListener('hashchange', () => render(true));
  $('#browse').onclick = () => expand($('#browse').getAttribute('aria-expanded') !== 'true');
  $('#results').addEventListener('click', event => {
    if (event.target.closest('a')?.hash === location.hash) {
      expand(false);
      $('#name').focus({preventScroll: true});
    }
  });
  query.addEventListener('input', () => {
    history.replaceState(null, '', route('', collection.value, query.value));
    render();
    expand(mobile.matches && !$('#detail').hidden);
  });
  query.addEventListener('keydown', e => {
    if (e.key === 'Enter' && !$('#detail').hidden) {
      e.preventDefault();
      $('#results [aria-current]').click();
      query.blur();
    }
  });
  collection.onchange = () => {
    location.hash = route('', collection.value, '');
  };
  for (const button of document.querySelectorAll('.reset')) {
    button.onclick = () => {
      query.value = '';
      collection.value = 'all';
      location.hash = route(concepts[0].id);
    };
  }
  $('#copy').onclick = async () => {
    const prompt = $('#prompt').textContent;
    let message = 'Copied';
    try {
      await navigator.clipboard.writeText(prompt);
    } catch {
      if (prompt !== $('#prompt').textContent) return;
      const range = document.createRange();
      range.selectNodeContents($('#prompt'));
      const selection = getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      message = 'Text selected · Copy manually';
    }
    if (prompt === $('#prompt').textContent) {
      $('#copy span').textContent = message;
      $('#status').textContent = message;
    }
  };
  render();
})();
