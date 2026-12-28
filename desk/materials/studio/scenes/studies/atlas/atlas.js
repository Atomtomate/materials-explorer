'use strict';
(() => {
  const $ = id => document.getElementById(id);
  const fields = {
    plate: ['Plate pair', 'meridian', 'transit'],
    detail: ['Engraving', 'engraved', 'survey'],
    gatherings: ['Gatherings per side', 12, 20],
    tooling: ['Cover tooling', 'gilt', 'single'],
    paper: ['Paper stock', 'ivory', 'oat'],
    cover: ['Cover', 'oxblood', 'indigo'],
    ribbon: ['Ribbon', 'corded', 'plain'],
    route: ['Marker path', 'tucked', 'exposed']
  };
  const names = {
    meridian:'The Lantern', transit:'Twin Transit', engraved:'Full grid', survey:'Survey',
    gilt:'Gilt rolls', single:'Single rule', ivory:'Ivory', oat:'Oat', oxblood:'Oxblood',
    indigo:'Indigo', corded:'Corded silk', plain:'Plain silk', tucked:'Under guard', exposed:'Over fold'
  };
  const keys = Object.keys(fields);
  const defaults = Object.fromEntries(keys.map(k => [k, fields[k][1]]));
  const examples = {
    'Lantern': defaults, 'Transit': {...defaults, plate:'transit'},
    'Fine sections': {...defaults, gatherings:20},
    'Indigo': {...defaults, paper:'oat', cover:'indigo', ribbon:'plain'},
    'Open marker': {...defaults, route:'exposed'}
  };
  const views = [
    {
      tab:'Leaves', a:['block','First cut',null], b:['room','Loose sheets','Lantern'],
      title:'Paper under its own weight',
      note:'Follow the lower edge of the star chart. The first cut was one stepped wall. Here a loose sheet arches away from the one beneath it. At the right corner a second tip starts to turn with the first.',
      rows:[['View','Room camera · 06:15'],['Leaves','120 on each side'],['Compare','Two design stages']]
    },
    {
      tab:'Corner', a:['corner-p','Fanned',null], b:['corner-r','Turned','Lantern'],
      title:'One page starts to turn',
      note:'In the first version the six loose tips ended in a vertical line. R settles the four lower leaves against the book. A little light reaches the second sheet, while the top corner curls towards the reader.',
      rows:[['Zoom','18× · 1,656 × 1,152 px'],['Held','Paper, ink and lighting'],['Changes','Cut, contact and lift']]
    },
    {
      tab:'Edges', a:['evidence/edge-r-18-0615-off','R · Stepped',null], b:['evidence/edge-u-18-0615-off','U · Settled','Lantern'],
      title:'Paper in close contact',
      note:'Look at the two broad shelves on the right, below the lifted sheets. Reducing the shared offset of each gathering breaks those shelves into shorter overlaps. The printed face keeps the same bend.',
      rows:[['Zoom','18× · First light'],['Median offset','0.499 → 0.218 mm'],['Held','Light, ink and lift']]
    },
    {
      tab:'Midnight', a:['evidence/edge-r-18-0000-on','R · Stepped',null], b:['evidence/edge-u-18-0000-on','U · Settled','Lantern'],
      title:'Two shadows at midnight',
      note:'The two loose leaves cast separate shadows. Follow the shorter steps below them against the warm wood, then trace the rim under the printed ornament. The cut is thinner where that tip turns.',
      rows:[['Zoom','18× · Lamp on'],['Tip depth','0.147 → 0.101 mm'],['Held','Light, ink and lift']]
    },
    {
      tab:'Ends', a:['evidence/edge-t-cut-0615-off','T · Wide',null], b:['evidence/edge-u-cut-0615-off','U · Fine','Lantern'],
      title:'How much fibre shows?',
      note:'Just below the red ornament, a few broad bundles form sharp white teeth. The finer ends taper and turn back into the edge. The ink, cut and all the fibre roots are in the same place.',
      rows:[['Zoom','42× · First light'],['Change','Fibre tips and tone'],['Right leaf','1,279 bundles']]
    },
    {
      tab:'Hinge', a:['joint-before','Central post',null], b:['hinge','Hollow back','Lantern'],
      title:'How a book opens',
      note:'The first endband dips into a solid post. In a hollow binding the folded sections lift away from the leather spine. Trace the space between them to either side, where the hinges join the boards.',
      rows:[['Opening','Two shoulder joints'],['Field width','78 mm'],['Held','Camera, silk and light']]
    },
    {
      tab:'Attachment', a:['shoulder','Applied roll',null], b:['hinge','Turned leather','Lantern'],
      title:'Where the spine meets the board',
      note:'Follow the red edge from the centre of the hollow towards the left. The separate roll ends against the rounded board. The covering now turns into that same edge. Abrasion follows the bend and leaves the broad faces quieter.',
      rows:[['Fitted edges','928 matched segments'],['Joint','6 mm board radius'],['Changes','Contour and finish']]
    },
    {
      tab:'Shoulder', a:['squared','Square fold',null], b:['joint','Eased fold','Lantern'],
      title:'Beyond the gold lines',
      note:'The old joint passed the gap test. A sharp change in reflection at the ends of the gilt still made it look patched. Now the two grooves ease out. The grain flattens under tension and the wax wears through at the bend.',
      rows:[['Field width','33 mm'],['Light','06:15 · First light'],['Changes','Curve, normals and finish']]
    },
    {
      tab:'Rebinding', a:['original','Original',null], b:['spread','Bound atlas','Lantern'],
      title:'A chart on the page',
      note:'Look through the twelve blue stars to the shaded lantern beneath. The first book’s marks cast their own shadows. Here the ink follows the paper fibres, and the two rubricated letters key the stars to their positions below.',
      rows:[['Light','06:15 · First light'],['View','From above'],['Compare','Original and study']]
    },
    {
      tab:'Plates', a:['spread','Lantern','Lantern'], b:['transit','Transit','Transit'],
      title:'Two skies, one binding',
      note:'The Lantern keeps the twelve stars of the first chart. Twin Transit traces the path inside the star glass in 26 intervals. Its copper dots mark every fifth minute. The facing spiral tips from 44° to 68°.',
      rows:[['Changes','Plate pair'],['Held','Paper, binding, light'],['Projection','North polar']]
    },
    {
      tab:'Light', a:['spread','First light','Lantern'], b:['lamp','Night watch','Lantern'],
      title:'Light along the fold',
      note:'Watch the shadow on the upper right leaf as the reading lamp takes over from the window. Trace the dark arms of the spiral, then look for the small white star at their centre.',
      rows:[['First light','06:15 · Lamp off'],['Night watch','22:30 · Lamp on'],['Held','Design and camera']]
    },
    {
      tab:'Geometry', a:['coarse','Sparse',null], b:['lift','Fine mesh','Lantern'],
      title:'The shape of a corner',
      note:'The same matte finish covers every leaf in this test. Look for an angular change in the upper rim and compare the smaller steps of the page block below it. The air between sheets remains in both versions.',
      rows:[['Outer rim','4 mm / 1 mm spacing'],['Surface','Unprinted matte'],['Held','Curves, light and camera']]
    },
    {
      tab:'Paper', a:['previous','Earlier stock',null], b:['stock','Laid rag','Lantern'],
      title:'Against the light',
      note:'Follow the rule into the pale margin. The darker wash along the edge gives way to scattered marks, a shallower band of wear and a glancing reflection over the raised paper. The printed impression stays in place.',
      rows:[['Changes','Paper response'],['Laid lines','1.03 mm apart'],['Held','Ink, shape and light']]
    },
    {
      tab:'Transmission', a:['opaque','Opaque',null], b:['stock','Thin sheet','Lantern'],
      title:'Light through paper',
      note:'Look below the blue rule at the lifted edge. With scattering on, the margin darkens slightly and the paper in shadow below it brightens. The change is subtle. Both versions show the same thin overlap.',
      rows:[['Changes','Diffuse transmission'],['Shadow patch','190.62 → 192.30 / 255'],['Held','Surface and lighting']]
    },
    {
      tab:'Fibres', a:['splinters','Splinters',null], b:['fibre','Feathered edge','Lantern'],
      title:'A thin cut in raking light',
      note:'Look at the fibres catching light against the shadow of the second page. The longest ends were bright little spikes. I shortened those bundles unevenly and narrowed the tips, retaining the roots in the physical edge.',
      rows:[['Field width','13.6 mm'],['Left chart','1,282 fibre bundles'],['Held','Rim, ink and lift']]
    },
    {
      tab:'Leather', a:['hide','Smooth hide',null], b:['hinge','Book calf','Lantern'],
      title:'Wear along the return',
      note:'Compare the crease near the left shoulder and the gold rules beyond. Both views use the same fitted edge. Small compressed ridges break up the reflection. The finish wears through where the leather bends.',
      rows:[['Change','Leather shader'],['Field width','78 mm'],['Held','Shape, silk and light']]
    },
    {
      tab:'Ribbon', a:['exposed','Over fold','Open marker'], b:['room','Under guard','Lantern'],
      title:'A place kept in silk',
      note:'The wider blue strip draws a line through the entire spread. With a folded paper guard over the first part, the darker silk emerges beside the lower rule. Follow its bend over the edge of the desk.',
      rows:[['Over fold','16 mm'],['Under guard','11.6 mm'],['Held','Binding and plates']]
    },
    {
      tab:'Gatherings', a:['sewn','12 sections','Lantern'], b:['fine','20 sections','Fine sections'],
      title:'The cut edge',
      note:'Watch the tapered openings along the left shoulder. The binding gathers the same 120 leaves into groups of ten or six. The foot of each block follows the curve of the printed leaf back to the fold.',
      rows:[['Changes','Section count'],['Board','167 × 302 × 9 mm'],['Held','Ink, cloth and tooling']]
    },
    {
      tab:'Finish', a:['sewn','Oxblood','Lantern'], b:['indigo','Indigo','Indigo'],
      title:'Warm paper, cool leather',
      note:'The darker stock softens the transition into the cut edge. The indigo cover brings the marker and boards closer in colour. Look for the two narrow gold threads that distinguish the corded silk.',
      rows:[['Changes','Paper, cover, ribbon'],['Gatherings','12 per side'],['Held','Geometry and print']]
    }
  ];
  const url = new URL(location.href);
  let current = 0;
  let active;
  function remember(key, value) {
    const target = new URL(location.href);
    target.searchParams.set(key, value.toLowerCase());
    history.replaceState(null, '', target);
  }
  const command = (root, label, action) => {
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = label;
    button.addEventListener('click', action);
    $(root).append(button);
    return button;
  };
  const press = (node, yes) => node.setAttribute('aria-pressed', String(yes));
  const details = [
    ['Volume','whole',510,'Board to bookmark','Take in the whole binding, from the rear shoulders to the angled cut at the end of the silk.'],
    ['Foot','sewn',213,'The open spine','Trace the rising edges above the board. The loose leaf on the left falls back towards the sewing.'],
    ['Stitches','hinge',78,'Thread and leather','Follow the striped tailband from one joint to the other. The silk emerges from between two sheets above the hollow.'],
    ['Shoulder','joint',33,'The leather joint','Follow the turn-in around the left board. The shoulder flattens where the leather bends. The two gilt fillets stop before the flexing part of the back.'],
    ['Head','head',65,'Where the silk starts','Seen from the far end, the bookmark folds behind the striped headband. Its first few millimetres are secured under the lining inside the hollow.'],
    ['Left edge','lip',65,'The paper lip','Look through the opening under the lifted star chart. The protected sheet is paler. Short fibres break the rim beside the printed rule.'],
    ['Right tip','tips',56.5,'Turning a corner','Two tips curl at different rates. The overlap shows a thin edge against a second sheet, then the compressed leaves below.'],
    ['Fibres','fibre',13.6,'A torn edge','Inspect the narrow cut of the chart where it lifts away from the sheet beneath. Clusters of short torn ends cling to the rim.']
  ];
  function detail(i) {
    const [label,name,width,title,note] = details[i];
    for (const [j,btn] of [...$('distances').children].entries()) press(btn,i===j);
    $('detailScale').textContent = 'Field width · ' + width + ' mm';
    $('detailName').textContent = title;
    $('detailText').textContent = note;
    $('detailImage').alt = label+' · '+title;
    $('openDetail').href = $('detailLink').href = $('detailImage').src = name+'.webp';
  }
  details.forEach(([label],i)=>command('distances',label,()=>{detail(i);remember('zoom',label);}));
  const initialDetail = details.findIndex(([label])=>label.toLowerCase()===url.searchParams.get('zoom'));
  detail(initialDetail < 0 ? 2 : initialDetail);

  function divide(value) {
    const {a,b} = views[current];
    $('reveal').value = value;
    $('reveal').setAttribute('aria-valuetext', value + '% ' + a[1] + ', ' + (100-value) + '% ' + b[1]);
    $('viewer').style.setProperty('--reveal', value + '%');
    document.querySelector('.line').hidden = value === 0 || value === 100;
    const visible = value > 50 ? a : b;
    active = visible[2];
    $('zoom').href = visible[0] + '.webp';
    $('zoom').setAttribute('aria-label', 'Full size · ' + visible[1]);
    $('zoom').title = 'Open ' + visible[1] + ' at full size';
    $('load').textContent = active ? 'Edit ' + active + ' settings ↓' : 'Read the study notes ↗';
    $('load').href = active ? '#recipe' : 'README.md';
    for (const btn of document.querySelectorAll('[data-pos]')) press(btn, Number(btn.dataset.pos) === value);
  }

  function view(i) {
    current = i;
    const item = views[i];
    for (const [j, btn] of [...$('pairs').children].entries()) press(btn, i === j);
    $('sequence').textContent = 'Comparison ' + String(i+1).padStart(2,'0') + '  /  ' + views.length;
    $('heading').textContent = item.title;
    $('observe').textContent = item.note;
    $('metadata').replaceChildren();
    for (const [term, def] of item.rows) {
      const row = document.createElement('div');
      row.append(document.createElement('dt'), document.createElement('dd'));
      row.firstChild.textContent = term;
      row.lastChild.textContent = def;
      $('metadata').append(row);
    }
    for (const k of ['A','B']) {
      const [image, name] = item[k.toLowerCase()];
      $('show'+k).textContent = name;
      $('image'+k).alt = item.tab + ' · ' + name;
      $('image'+k).src = image + '.webp';
    }
    divide(0);
  }

  const settings = {};
  function update(persist = true) {
    const saved = Object.keys(examples).find(name => keys.every(k => settings[k] === examples[name][k]));
    $('current').textContent = saved || 'Custom edition';
    for (const btn of $('examples').children) press(btn, btn.textContent === saved);
    const json = JSON.stringify(settings, null, 2);
    $('json').textContent = json;
    $('download').href = 'data:application/json;charset=utf-8,' + encodeURIComponent(json+'\n');
    if (persist) {
      const target = new URL(location.href);
      for (const [k,v] of Object.entries(settings)) target.searchParams.set(k, v);
      history.replaceState(null, '', target);
    }
  }
  function apply(values) {
    for (const key of keys) {
      settings[key] = values[key];
      $(key).value = String(values[key]);
    }
    update();
  }
  for (const key of keys) {
    const [label, ...options] = fields[key];
    const wrapper = document.createElement('label');
    wrapper.textContent = label;
    const control = document.createElement('select');
    control.id = key;
    for (const value of options) {
      control.add(new Option(names[value] || String(value), String(value)));
    }
    settings[key] = options.find(o => String(o) === url.searchParams.get(key)) ?? options[0];
    control.value = String(settings[key]);
    control.addEventListener('change', () => {
      settings[key] = options[control.selectedIndex];
      update();
    });
    wrapper.append(control);
    $('fields').append(wrapper);
  }
  for (const [name, values] of Object.entries(examples)) command('examples', name, () => apply(values));
  $('load').addEventListener('click', () => {if (active) apply(examples[active]);});
  views.forEach((v, i) => command('pairs', v.tab, () => {view(i);remember('view',v.tab);}));
  $('reveal').addEventListener('input', e => divide(e.target.valueAsNumber));
  for (const btn of document.querySelectorAll('[data-pos]')) {
    btn.addEventListener('click', () => divide(Number(btn.dataset.pos)));
  }
  for (const width of [560,360,240]) {
    const fig = document.createElement('figure');
    const caption = document.createElement('figcaption');
    fig.style.width = width + 'px';
    caption.textContent = width + ' px';
    fig.append(caption);
    for (const [image, name] of [['control','Fine lines'],['room','Final weight']]) {
      const link = document.createElement('a');
      const img = document.createElement('img');
      const text = document.createElement('span');
      link.href = img.src = image + '.webp';
      link.target = '_blank';
      link.rel = 'noopener';
      img.alt = 'Star Glass camera crop at ' + width + ' pixels';
      text.textContent = name;
      link.append(img, text);
      fig.append(link);
    }
    $('sizes').append(fig);
  }
  view(Math.max(0, views.findIndex(({tab})=>tab.toLowerCase()===url.searchParams.get('view'))));
  update(false);
})();
