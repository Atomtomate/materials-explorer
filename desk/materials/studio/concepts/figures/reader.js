(() => {
  'use strict';
  const {figures, byId} = DesignConcepts;
  const {studies, sources, status, distances, rejected, references} = FigureGuide;
  const $ = id => document.getElementById(id);
  function el(tag, text, cls) {
    const e = document.createElement(tag);
    if (text) e.textContent = text;
    if (cls) e.className = cls;
    return e;
  }
  function link(text, url) {
    const a = el('a', text);
    a.href = url;
    if (/^https:/.test(url)) a.rel = 'noopener noreferrer';
    return a;
  }

  for (const [kind, title] of [['people', 'People'], ['animals', 'Animals']]) {
    const part = el('div', '', 'kind'), row = el('div', '', 'bodies');
    for (const body of sources.filter(s => s.kind === kind)) {
      const card = el('article');
      card.dataset.status = body.status;
      const name = el('h4');
      name.append(link(body.name, references[body.refs[0]].url));
      const facts = el('dl', '', 'facts');
      for (const [k, v] of [['Tested', status[body.status]], ['Can share', body.ship]]) facts.append(el('dt', k), el('dd', v));
      card.append(el('p', distances[body.distance], 'distance'), name, el('p', body.use), el('p', body.care), facts);
      row.append(card);
    }
    part.append(el('h3', title), row);
    $('bodies').append(part);
  }

  for (const [id, study] of Object.entries(studies)) {
    const [, subject, left, right, a, b] = figures[id];
    const section = el('article', '', 'study');
    section.id = id;
    // Two framings cannot share a divider. Show them next to each other.
    const picture = el('figure'), wipe = el('div', '', study.beside ? 'pair' : 'wipe');
    const tall = plate => !/^(?:eyes|fur|scan|pose|rat)/.test(plate), upright = tall(a);
    section.classList.toggle('tall', !study.beside && upright);
    for (const [side, plate, label] of [['a', a, left], ['b', b, right]]) {
      const img = el('img', '', side);
      img.src = 'plates/' + plate + '.webp';
      img.alt = subject + '. ' + label + '.';
      img.decoding = 'async';
      // Reserve the space, so a link to a later study lands in the right place.
      [img.width, img.height] = upright ? [720, 900] : [900, 720];
      wipe.append(img);
    }
    if (!study.beside) {
      const cut = el('input');
      Object.assign(cut, {type:'range', min:0, max:100, value:50});
      cut.setAttribute('aria-label', 'Divider between “' + left + '” and “' + right + '”');
      cut.oninput = () => wipe.style.setProperty('--cut', cut.value + '%');
      wipe.append(cut);
    }
    const sides = el('div', '', 'sides');
    sides.append(el('span', left), el('span', right));
    picture.append(wipe, sides);
    if (study.also) {
      const more = el('div', '', 'also'), img = el('img');
      img.src = 'plates/' + study.also.plate + '.webp';
      img.alt = study.also.alt;
      img.decoding = 'async';
      [img.width, img.height] = tall(study.also.plate) ? [720, 900] : [900, 720];
      more.append(img, el('p', study.also.caption, 'note'));
      picture.append(more);
    }

    const text = el('div'), steps = el('ol');
    for (const step of study.how) steps.append(el('li', step));
    const concept = el('p', '', 'note');
    concept.append('In the library: ', link(byId.get(id).title, '../index.html#concept=' + id));
    text.append(el('h3', study.title), el('p', study.result, 'result'), el('h4', 'How'), steps,
      el('h4', 'Limits'), el('p', study.limit), el('h4', 'Next'), el('p', study.next), concept);
    concept.style.marginTop = '16px';
    section.append(picture, text);
    $('studies').append(section);
  }

  for (const [name, why] of rejected) $('rejected').append(el('dt', name), el('dd', why));
  for (const {title, url, note} of Object.values(references)) {
    const li = el('li');
    li.append(link(title, url), el('span', note));
    $('references').append(li);
  }
  // Sections are built after the browser has looked for the address in the link.
  const target = location.hash.length > 1 && $(location.hash.slice(1));
  if (target) requestAnimationFrame(() => target.scrollIntoView());
})();
