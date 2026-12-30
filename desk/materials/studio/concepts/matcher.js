// Shared between the offline viewer and the agent. Keep input text out of recommendations.
(() => {
'use strict';
const {byId, sources, find, shelves} = typeof module === 'object' && module.exports
  ? require('./library.js') : globalThis.DesignConcepts;

// Compare whole words and simple plurals. Return the original cue labels to
// the caller, so it can see why a technique was suggested.
function normalize(text) {
  return text.toLowerCase().replace(/(\d)px\b/g, '$1 px')
    .replace(/[^a-z0-9]+/g, ' ').trim()
    // Keep other occurrences of "leaves" available to foliage in a mixed brief.
    .replace(/\b(leaf|leaves|sheets?) of paper\b/g, 'paper $1')
    .replace(/\b(paper|book) leaves\b/g, '$1 leaf')
    // Let an explicit medium such as "light through fog" take precedence.
    .replace(/\bscatter(?:ing)? light through\b/g, 'light through')
    .replace(/\blight (?:(?:pass(?:es|ing)|scatter(?:s|ing)?) )?through (?:the |a )?(?:thin )?(paper|pages?)\b/g, 'light through $1')
    // Keep singular nouns ending in s. The irregular plural “leaves” also
    // needs to stay distinct from the verb “leave”.
    .replace(/\b([a-z]{3,})(?<![siu])s\b/g, (word, stem) =>
      ['atlas','lens','canvas','leaves'].includes(word) ? word : stem);
}
// These cues describe paper in a task. They are not general catalog synonyms.
const paperCues = {
  textures: ['paper leaves', 'book leaves', 'paper sheets', 'page edges'],
  contact: ['overlapping paper sheets', 'overlapping pages', 'overlapping paper leaves'],
  shadows: ['page curl', 'pages curling', 'curling pages', 'curled pages', 'paper leaves curling',
    'curling paper leaves', 'book leaves curling'],
  scattering: ['scattering light', 'scatter light', 'light through paper', 'light through pages',
    'backlit paper', 'backlit pages']
};
const subjects = new Set(['metal','brass','copper','nickel','iron','gold','silver','chrome','steel',
  'wood','wooden','leather','light','small','view','motion','angle','attached','grain']);
const cues = new Map();
const methodNames = new Map();
for (const c of byId.values()) {
  const phrases = new Map();
  function add(label, weight, paper = false) {
    const phrase = normalize(label);
    if (phrase && (phrases.get(phrase)?.weight ?? 0) < weight)
      phrases.set(phrase, {phrase, label, weight, paper});
  }
  add(c.title, 10);
  for (const source of Object.values(sources)) if (source.terms[c.id]) add(source.terms[c.id], 10);
  for (const phrase of phrases.keys()) if (phrase.includes(' ')) methodNames.set(phrase,c.id);
  add(c.need, 10);
  for (const label of c.cues) add(label, label.includes(' ') ? 6 : subjects.has(label) ? 1 : 3);
  for (const label of paperCues[c.id] || []) add(label, c.id === 'textures' ? 3 : 6, true);
  cues.set(c.id, [...phrases.values()].sort((a,b) => b.weight - a.weight || b.phrase.length - a.phrase.length));
}
// Only normalized library names enter this expression. Match longer names
// first so “no contact shadows” leaves other shadow techniques available.
// Workshop words borrow from people and animals. A dog clutch, a bird's-eye view
// or an instruction to lead the eye is no request for a figure. Text here is normalized.
const idiom = new RegExp('\\b(?:'+[
  'bird s? ?(?:eye|mouth|cage)', 'fish ?(?:eye|plate|hook)', 'fish scale (?:pattern|texture|motif|engraving|finish)',
  'cat s? ?eye', 'dog (?:eared|clutch\\w*|tooth|screw)', 'dog ear (?:page|corner|the)', '(?:saw|clothes) horse',
  'horse ?(?:power|shoe)', 'rat tail', 'pigeon ?hole', 'gull ?wing', 'crab winch', 'fox wedge', 'tin whiskers?',
  'hair ?(?:spring|trigger|width|crack|line)', 'hair s breadth',
  'human (?:scale|size|readable|error|factor|hand size)\\w*', 'man (?:made|power|hole)',
  'child (?:object|node|element|mesh|process|component|part|proof|lock)', 'parent and child',
  // People who will use or see the object, not people in the scene.
  '(?:where|when) (?:a |the |most |many )?(?:person|people|passenger|child|children) \\w+',
  '(?:for|by|let|help|allow) (?:a |the |most |many |older )?(?:person|people|passenger|child|children)',
  '(?:person|people|passenger|child|children) (?:can|could|should|must|would|will|may|might|need|expect|touch\\w*|use|used|notice|see|think|read the)',
  // Attention, not anatomy.
  '(?:lead|guide|draw|pull|direct|steer|catch|attract|bring) (?:the |a |your |our |their |his |her )?(?:(?:viewer|reader|visitor|audience|observer|player) (?:s )?)?(?:eye|gaze)',
  '(?:viewer|reader|visitor|audience|observer|player) (?:s )?(?:eye|gaze)',
  'eye of the (?:viewer|reader|visitor|audience|observer|player|needle|hook|storm)',
  'where the eye \\w+', 'the eye look first'
].join('|')+')\\b','g');
methodNames.set('steam plume','condensation');
const namedMethod = new RegExp('\\b(?:'+[...methodNames.keys()].sort((a,b)=>b.length-a.length).join('|')+')\\b','g');

// The model supplies desired effects. Respect common exclusions in a short
// brief as well. A symptom like "without glare" still calls for glare control.
function intent(task) {
  const sentences = [], omit = [];
  const text = task.toLowerCase().replace(/’/g,"'")
    .replace(/(^|[.!?,;]\s*|\bplease |\bto )(?:leave|cast|show) no (?=(?:cast )?shadows?\b)/g, '$1omit ')
    .replace(/\b(bright|white|reflected|shiny|specular) streaks?\b/g, 'glare')
    .replace(/\bwhy (?:do not|don't) (?:we|i|you) see\b/g, 'why is it missing')
    .replace(/\bleave out\b/g, 'omit')
    .replace(/\b(?:without|avoid) (?:losing|obscuring|hiding|sacrificing|compromising)\b/g, 'keeping')
    // Keep an absent result in the description. An instruction such as
    // “turn off shadows” or “no shadows please” still enters the omit list.
    .replace(/\b(casts|throws|leaves|produces|creates|makes|shows|see|gets|there(?:'s| is| are)?|has|have)\s+(?:(?:absolutely|almost|virtually|still) )?no\b/g, '$1 missing')
    .replace(/\b(\w+ (?:cast|throw|leave|produce|create|show)) (?:(?:absolutely|almost|virtually|still) )?no (?=.{0,30}\bshadows?\b)/g, '$1 missing ')
    .replace(/\bno (?=(?:visible |cast )?shadows? (?:(?:is|are|seems? to be) (?:being )?(?:cast|visible|appearing)|appears?|shows? up|falls?)\b)/g, 'missing ')
    .replace(/\bno (?=(?:visible )?(?:gap|space|separation) between\b)/g, 'missing ')
    .replace(/\bno (?=(?:light|illumination) (?:hits?|reaches|falls?|lands?|gets?|spills?)\b)/g, 'missing ')
    .replace(/\bleaves (?=(?:a|an|the|no|missing|my|this|that|your|our|me|it|them|everything|nothing|behind|most|half|part|much|both|us|shadows?)\b)/g, 'leaving ')
    .replace(/\b(?:does not|doesn't|isn't|is not|aren't|are not|won't|can't|cannot|can not)\b/g, 'not');
  for (const sentence of text.split(/[.;!?\n]+/)) {
    const include = [];
    for (const part of sentence.split(/,|\b(?:but|then|while|instead|and (?=add|use|make|show|give|keep|light|focus|include))\b/)) {
      const fixed = part.replace(/\b(?:keep|leave)\b(.*?)\b(?:unchanged|fixed|as is|as (?:it is|they are)|the same|alone|intact)\b/g,
        (_,subject) => { omit.push(subject); return ' '; });
      const [desired, ...rest] = fixed.split(/\b(?:no|avoid|without|omit|skip|remove|disable|turn off|preserve|exclude|don't|do not)\b/);
      include.push(desired);
      for (const phrase of rest) {
        omit.push(phrase.replace(/\b(?:glare|floating|clutter|plastic|hot spots?|harsh shadows?)\b/g,
          symptom => { include.push(symptom); return ' '; }));
      }
    }
    sentences.push(include.map(normalize).filter(Boolean).join(' | '));
  }
  // Protect UV coordinates on a texture request. Keep “UV light” as the
  // source of excitation even when mapping is mentioned in the same brief.
  function radiation(s) {
    return s.replace(/\buv (?=lamp|led|light|radiation|excitation|reactive|exposure|torch|ink|dye|beam|source|photon)/g,'ultraviolet ')
      .replace(/\b(under|with|in|by) uv\b(?! (?:map\w*|unwrap\w*|texture\w*|coordinate\w*|seam\w*|channel\w*))/g,'$1 ultraviolet');
  }
  const clean = sentences.map(radiation);
  return {sentences:clean,desired:clean.join(' | '),omitted:omit.map(normalize).map(radiation).join(' | ')};
}
const contains = (text, phrase) => (' ' + text + ' ').includes(' ' + phrase + ' ');
const matchesCue = (text, cue) => contains(text, cue.phrase) &&
  (!cue.paper || /\b(?:paper|page|book leaf)\b/.test(text));

// Combine a subject and an observed problem. Each match supplies a reason
// from this vocabulary, never a sentence copied from the caller. The study
// is optional and appears only if a relevant method survives the filters.
// The physical example and its notes are available without an object name.
// A second catalog call with check.evidence reads just the relevant section.
const sectionRequest = (id,section) => ({model:'nocturne.room@1',objects:{id,guide:'section',section}});
function fromAtlas(anchor, section) {
  return {id:'atlas', href:'scenes/studies/atlas/progress.html#'+anchor,
    evidence:sectionRequest('atlas',section)};
}
function fromTrial(id,method,section) {
  return {id, href:'scenes/inventory/index.html#item='+id+'&method='+method,
    evidence:sectionRequest(id,section)};
}

const studies = {
  'paper-stock': {...fromAtlas('light','what-did-the-paper-treatment-change'),
    title:'Compare paper surfaces',
    comparison:{id:'finish',subject:'Paper stock',labels:['Earlier stock','Revised stock'],
      images:['scenes/studies/atlas/previous.webp','scenes/studies/atlas/stock.webp']},
    apply:'Give the sheet a thin cut. Test overlapping sheets in a plain matte finish first. Keep fine tooth and shallow ripples under the ink, with little broad staining.',
    check:'Compare the margin below the blue rule at fixed shape and light. The mottling recedes. A finer texture alone could not separate the sheets.'},
  'paper-lift': {...fromAtlas('corner','which-leaves-should-touch-at-18'),
    title:'Check overlapping sheets without ink',
    comparison:{id:'lift',subject:'Sheet contact',labels:['Fanned','Settled'],
      images:['scenes/studies/atlas/matte-p.webp','scenes/studies/atlas/matte-q.webp']},
    apply:'Vary the free ends. Rest most sheets on their neighbours and lift one or two tips at different heights. Test the shape with one unprinted matte finish.',
    check:'A tapered shadow closes where two sheets touch. Lifting every tip made long black gaps. Restore print and check that the bend preserves line width.'},
  'paper-light': {...fromAtlas('light','what-did-the-paper-treatment-change'),
    title:'Test light through paper',
    comparison:{id:'scattering',subject:'Paper in transmitted light',labels:['Opaque','Thin sheet'],
      images:['scenes/studies/atlas/opaque.webp','scenes/studies/atlas/stock.webp']},
    apply:'Test a two-sided sheet with a physical rim. Change diffuse transmission alone. An opaque second face can block the light.',
    check:'The shadow under the lip brightens only from 190.62 to 192.30 out of 255 here. Check that the stack stays opaque.'},
  'paper-edge': {...fromAtlas('fibres','which-exposed-fibres-to-keep'),
    title:'Inspect the cut fibres',
    comparison:{id:'fibres',subject:'Cut paper',labels:['Long ends','Short ends'],
      images:['scenes/studies/atlas/splinters.webp','scenes/studies/atlas/fibre.webp']},
    apply:'Anchor small groups of tapered fibres in the cut. Vary their lengths and shorten the brightest spikes before adding more detail.',
    check:'At 13.6 mm across, look for fine broken ends against the darker sheet below. A row of bright teeth gave the wrong impression.'},
  'leather-grain': {...fromAtlas('grain','how-much-grain-belongs-in-book-leather'),
    title:'Compare leather grain',
    comparison:{id:'leather',subject:'Leather grain',labels:['Smooth cover','Grained cover'],
      images:['scenes/studies/atlas/hide.webp','scenes/studies/atlas/hinge.webp']},
    apply:'Keep fine pores separate from larger creases. Vary normals and roughness across the grain. Ease the creases where the hide stretches and concentrate wear at handled edges.',
    check:'Follow the highlight across the bend at fixed shape and light. Dark outlines around every cell made the leather look like scales.'},
  'flexible-joint': {...fromAtlas('leather','how-does-leather-attach-to-a-board-at-a-flexible-joint'),
    title:'Inspect a flexible attachment',
    comparison:{id:'attachment',subject:'Wrapped edge',labels:['Abrupt return','Fitted return'],
      images:['scenes/studies/atlas/squared.webp','scenes/studies/atlas/joint.webp']},
    apply:'Fit a flexible covering to the same curved profile as its support. Follow the return underneath. Check clearance, folded faces and shading normals on both sides of the seam.',
    check:'The first smooth repair still folded over underneath. Compare the reflection past the gilt lines, then inspect the hidden side. Both shape and finish changed.'},
  pull: {title:'Inspect a moving pull', href:'reflections/contact.html',
    apply:'Seat the mounting feet against the wood. Check that the grip blocks the main light and casts a separate shadow across the drawer.',
    check:'Lift the grip. Watch the shadow move across the grain while the mounting feet stay seated.'},
  atlas: {...fromTrial('atlas','mesh','can-one-distinguish-the-leaves-at-room-distance'),
    title:'Inspect the page edges',
    apply:'Vary the lift of a few sheet edges. Let each raised lip cast a narrow shadow on the sheet below it.',
    check:'Follow a lifted sheet to its underside. Look for a shadow that tapers where the pages meet.'},
  'star-glass': {title:'Inspect the glass', href:'scenes/inventory/index.html#item=star-glass&method=optics',
    apply:'Move the strongest reflection away from the detail behind the glass. Keep a softer highlight along the curved surface.',
    check:'Follow the reflection across the glass. Check that you can still pick out both stars.'},
  'reading-lamp': {title:'Compare the lamp on and off', href:'scenes/index.html#time=00:00&ref=00:00,off&view=atlas',
    apply:'Trace the light from the bulb past the rim of the shade. Aim the pool of light at the reading surface before increasing the brightness.',
    check:'Hold the hour fixed and switch the lamp. Check the light on the paper as well as the bulb.'},
  'lamp-band': {...fromTrial('reading-lamp','roughness','what-did-more-roughness-do-by-itself'),
    title:'Compare the blue star band',
    comparison:{id:'roughness',subject:'Blue star band',labels:['Earlier finish','Rougher by 0.095'],
      images:['scenes/studies/reading_lamp/evidence/finish/dawn-current.webp','scenes/studies/reading_lamp/evidence/finish/dawn-rough.webp']},
    apply:'Hold the shade, camera and window light fixed. Compare the brass reflection with the reflection in the blue enamel.',
    check:'The brass reflection softens. Can you see the small ripples beside the stars through the pale patch on the blue?'},
  'globe-scale': {...fromTrial('star-glass','roughness','does-more-roughness-make-the-blue-scale-read-as-enamel'),
    title:'Compare the numbered scale',
    comparison:{id:'roughness',subject:'Numbered scale',labels:['Fired dial','Rougher by 0.125'],
      images:['scenes/studies/star_glass/plates/finish-fired.webp','scenes/studies/star_glass/plates/finish-rough.webp']},
    apply:'Keep the dial, camera and light fixed. Increase roughness and watch the two bright lines above 40.',
    check:'The lines widen. Does the blue between the numeral and the gold diamond still look flat?'},
  'silver-dial': {...fromTrial('star-glass','silver','does-actual-translucent-enamel-over-machined-silver-change-the-reading'),
    title:'Compare enamel over silver',
    comparison:{id:'silver',subject:'Enamel over silver',labels:['Earlier coating','Glass over cut silver'],
      images:['scenes/studies/star_glass/examples/vitreous/plates/coat-dial.webp','scenes/studies/star_glass/examples/vitreous/plates/enamel-dial.webp']},
    apply:'Compare a coated dial with a separate layer of translucent enamel over engraved silver in the same light.',
    check:'Look below 40 for fine glints beneath the smooth reflection. The sliding rule also changes finish.'},
  'band-tint': {...fromTrial('reading-lamp','tint','should-the-window-reflection-itself-be-blue'),
    title:'Compare tint on and inside glass',
    comparison:{id:'tint',subject:'Glass tint',labels:['Tinted surface','Colour within glass'],
      images:['scenes/studies/reading_lamp/evidence/fitting/dawn-macro-foilfit.webp','scenes/studies/reading_lamp/evidence/fitting/dawn-macro-glassfit.webp']},
    apply:'Keep the glass and engraved foil in place. Move the blue colour from the surface into the glass.',
    check:'Follow the window across the middle star. Does the reflection stay pale as the left edge turns navy?'}
};

// Identify a part and its owner separately from the reported symptom.
// Only the distinctive blue star band can stand on its own. A chart or
// gauge can also have a numbered scale, so require a direct link to a globe.
const finishParts = /\b(?:blue (?:star )?band|star band|(?:numbered |graduated )?scale)\b/g;
function inspectFinish(text,context,add) {
  if (!/\b(flat|artificial)\b/.test(text)) return;
  const clause = /^(it|they)\b/.test(text) ? context : text;
  const words = clause.replace(/\breading lamp\b/g,'lamp')
    .replace(/\b(the|an?|my|our|your|this|that|it|they|both|still|like|bit|little|very|too|quite|slightly) /g,'');
  let previous;
  for (const match of words.matchAll(finishParts)) {
    const part = match[0], before = words.slice(0,match.index), after = match.index+part.length;
    const adjective = /\b(flat|artificial) $/.exec(before);
    const prefix = before.slice(0,adjective?.index);
    if (adjective && /\b(not|never)(?: \w+)? $/.test(prefix)) continue;
    const left = /\b(?:(\w+) s|(lamp|globe)) $/.exec(prefix);
    const right = /^ (?:on|of|around) (\w+)/.exec(words.slice(after));
    const owner = left?.[1] || left?.[2] || right?.[1] || (part==='blue star band' && 'lamp');
    const band = part.endsWith('band');
    if (owner !== (band ? 'lamp' : 'globe')) continue;
    const cue = band ? ['pbr','blue star band finish','lamp-band'] : ['roughness','numbered scale finish','globe-scale'];
    const end = after + (right?.[0].length || 0);
    // Keep adjectives local. Only a shared predicate carries across “and”.
    if (/^ (look|feel|appear|seem|is|are) (flat|artificial)\b/.test(words.slice(end))) {
      if (previous && before.slice(previous.end,left?.index)===' and ') add(...previous.cue);
      add(...cue);
    } else if (adjective) add(...cue);
    previous = {cue,end};
  }
}

// Use the named material even if the brief never mentions its source object.
// Leave unrelated light receivers, rigid mounts and non-physical uses alone.
const hideName = /\b(leather|calfskin|cowhide|bookcalf|goatskin|calf skin|tooled hide)\b/;
const paperName = /\b(paper|cardstock|card stock|stationery)\b/;
function inspectMaterials(text, hardware, pagesJoined, add) {
  // Require a layer relationship or a named band. Glass and silver alone
  // can refer to unrelated objects in the same description.
  const layers = text.replace(/\b(?:not|never) (?:an? |the )?(?:blue |cobalt |translucent |clear )?\w+\b/g,' | ');
  if (/\b(?:enamel|glass) (?:layer )?(?:over|on|above|covering) (?:a |the )?(?:engraved|machined|cut|turned) silver\b/.test(layers) ||
      /\b(?:engraved|machined|cut|turned) silver (?:under|beneath|below) (?:(?:blue|cobalt|translucent|clear) )?(?:glass|enamel)\b/.test(layers))
    add('roughness','enamel over cut silver','silver-dial');
  if (/\btint(?:ed|ing)? (?:(?:on|at|of) )?(?:a |the )?(?:glass surface|surface of (?:the )?glass)\b/.test(layers) ||
      /\b(?:blue|cobalt|tinted) glass (?:on|over|in) (?:a |the )?star band\b/.test(layers) ||
      /\bstar band (?:with|has|of) (?:blue|cobalt|tinted) glass\b/.test(layers))
    add('pbr','glass surface tint','band-tint');

  const hide = hideName.test(text) && !/\bleather (?:is|are|must stay) (?:fixed|unchanged)\b/.test(text);
  const wrapped = /\b(wrap|wrapped|wrapping|turn in|fold|folded|covering|lining|seam|return|upholstery)\b/.test(text);
  const joint = /\b(attachment|attach|attached|attaching|detach|detached|joint|join|hinge|seam|gap|glued|fitted|floating|fit|foldover)\b/.test(text);
  const flexible = hide || /\b(flexible|cloth|fabric|strap|lining|upholstery|covering)\b/.test(text);
  const rigid = hardware || /\b(screw|bolt|rivet|fastener|nail|pin|clamp)\b/.test(text);
  if (!/\b(email|e mail|file|download|pdf|message|inbox|psychology|parenting)\b/.test(text) &&
      ((flexible && joint) || (hide && wrapped) ||
       (/\battachment\b/.test(text) && !rigid) ||
       (wrapped && /\b(around|over|onto|against) (?:a |the )?(?:board|rim|edge|corner|panel|support)\b/.test(text))))
    add('contact','flexible attachment','flexible-joint');
  if (/^(?:physical |mechanical )?attachment$/.test(text)) add('contact',null,'pull');
  if (hide) add('textures',/\bleather\b/.test(text) && /\b(wear|worn|scuff|use|year|handling)\b/.test(text)
    ? null : 'leather grain','leather-grain');

  if (!paperName.test(text) && !/\bpage\b/.test(text)) return;
  if (/\b(research paper|paper (?:is|must stay) (?:fixed|unchanged)|paper title|paper clip|paper trail|white paper on|web page|page layout|paper size|a4|paper plane)\b/.test(text)) return;
  if (/\b(fiber|fibre|fibrous|deckle|deckled|torn|frayed|ragged|cut edge|paper edge|edge of (?:each |the |a )?paper)\b/.test(text)) {
    add('textures','paper fibres','paper-edge');
  } else if (/\b(backlit|translucent|translucency|transmission|transmitted|light through (?:paper|page)|shine through|see through|show through (?:the |a )?(?:thin )?(?:paper|page))\b/.test(text)) {
    add('scattering','light through paper','paper-light');
  } else if (!pagesJoined && /\b(overlap|overlapping|curl|curling|curled|turning (?:a |the )?(?:sheet|page)|lifted)\b/.test(text)) {
    if (/\boverlap(?:ping)?\b/.test(text)) add('contact','sheet overlap','paper-lift');
    else add('shadows','curled sheet','paper-lift');
  } else if (paperName.test(text) && !pagesJoined &&
      !/\b(unlit|shadow|dark|dim|lamp|bulb|light|illumination|beam|flashlight|glow|lighting)\b/.test(text)) {
    add('textures',/\bpaper (leaf|sheet)\b/.test(text) ? null : 'paper surface','paper-stock');
  }
}

// Read the path and the symptom together. “The paper transmits light”
// should still reach the page study. UV light and UV mapping are distinct.
function inspectTransport(text,context,add) {
  const has = re => re.test(text);
  const air = /\b(?:mist|haze|fog|air|dust|aerosol)\b/.test(context);
  const dye = /\b(?:fluorescen\w*|fluorecent|flourescent|fluarecent|blacklight|ultraviolet)\b/;
  const loss = /\b(?:los(?:s|e|ing)|lost|fade\w*|attenuat\w*|extinction|absorb\w*|absorption|disappear\w*|weaken\w*|dim\w*|darken\w*|darker|pass\w* through|travel\w* through|tint\w*|surviv\w*)\b/;
  if (air && has(loss)) add('extinction','loss along an air path');
  if (air && has(/\b(?:fade\w*|washed|wash out|horizon|layer|far|farther|distance|distant|contrast|black|pale|grey|gray|veil|milky)\b/))
    add('airlight','contrast across air');
  if (air && has(/\b(?:phase|direction|backlight\w*|backlit|anisotrop\w*|angle|toward\w* the (?:light|sun|lamp|window))\b/))
    add('phase','directional haze');
  if (has(/\bdusty?\b/) && has(/\b(?:catch\w*|fleck|speck|air|float\w*|mote|beam|shaft|window|light|haze|fine|suspend\w*|sun\w*)\b/))
    add('dust','dust in a beam');
  if (has(/\b(?:steam|condensation|vapour|vapor|droplet|wisp)\b/) &&
      has(/\b(?:cup|kettle|mug|pot|plume|tea|hot drink|hot liquid|steam\w* coffee|rise\w*|rising|boil\w*|breath|curl\w*)\b/))
    add('condensation','droplets above a source');
  if (has(/\b(?:glass|pane|bottle|crystal)\b/) &&
      (has(/\b(?:loss|thick\w*|green|absorp\w*|absorb\w*|low iron|edge tint|attenuat\w*|types? of glass|glass type)\b/) ||
      has(loss) && has(/\b(?:path|face|edge|length|distance|longer|travels?|internal|bulk|inside|red light)\b/)))
    add('absorption','light path inside glass');
  if ((has(/\b(?:glass|pane|prism|crystal|bottle|lens)\b/) || has(/\babsorption and transmission\b/)) &&
      has(/\b(?:refract\w*|bend\w*|shift\w*|displace\w*|transmit\w*|tilt\w*|ior|index|indices|boundary|interface|reflect\w*|transmission)\b/))
    add('transmission','light across a glass boundary');
  if (has(/\b(?:glass|pane|window|diffuser)\b/) &&
      has(/\b(?:frost\w*|blur\w*|soften\w*|ground|fuzzy|cloudy|hazy)\b/))
    add('frost','rough transmitting surface');
  if (has(/\b(?:water|fluid|liquid|aquarium|ocean|lake|sea)\b/) &&
      (has(loss) || has(/\b(?:depth|deep|metre|meter|red|blue|submerg\w*|column|turbid\w*|sediment|underwater)\b/)))
    add('water','light path through liquid');
  if (has(/\bcaustics?\b/) && has(/\b(?:wet|swim\w*|pool|shallows?|ripples?|rippled|waves?|submerged|floor|sunlight|ocean|oceanic|bed|sea|water)\b/))
    add('water','sunlight focused through ripples');
  const gauge = has(/\b(?:sight glass|gauge|level tube|scale|vial|column|measuring tube|phial|measuring cylinder)\b/);
  if (gauge && has(/\b(?:meniscus|liquid|oil|fluid|dye|dyed)\b/)) {
    add('transmission','liquid level behind glass');
    if (has(/\b(?:dark\w*|dye\w*|colour\w*|color\w*|depth|opaque|tint\w*|loss)\b/))
      add('absorption','light through a coloured liquid');
  }
  if (has(/\b(?:source of light|light coming (?:out|from)|light comes (?:out|from)|give off light)\b/) &&
      has(/\b(?:reflect\w*|tube|glow\w*|light source|bulb|glass|star|marker|lamp|bead|emitter)\b/))
    add('emission','visible source of light');
  if (has(/\b(?:star|bead|gem|marker|dial|paint|ink|emitter)\b/) &&
      has(/\b(?:glow\w*|emit\w*|give off|radiat\w*|light up|light the|luminous|self lit|shine on)\b/) &&
      !has(dye))
    add('emission','light from a surface');
  if (has(/\b(?:uv|ultraviolet|blue light|blue lamp)\b/) &&
      has(/\b(?:fluores\w*|respond\w*|react\w*|excite\w*|glow\w*|ink|pigment|dye|blacklight|ultraviolet)\b/))
    add('fluorescence','response to exciting light');
  if (has(/\b(?:glow\w*|luminous|radiat\w*|lit|bright|readable|visible|shining)\b/) &&
      has(/\b(?:after|persist\w*|charg\w*|switch off|switched off|go\w* out|turned off|linger\w*|minute\w* later)\b/))
    add('afterglow','response after switch-off');
}

function diagnose(sentences) {
  const signals = new Map(), routes = new Map();
  function add(id, label, study) {
    // A material can point to evidence without outranking the reported fault.
    if (label) {
      if (!signals.has(id)) signals.set(id, new Set());
      signals.get(id).add(label);
    }
    if (study) {
      if (!routes.has(study)) routes.set(study,new Set());
      routes.get(study).add(id);
    }
  }
  // Carry the subject over one sentence only with an explicit reference
  // back to it. A lamp elsewhere in a brief need not explain a dark cover.
  for (const [i,text] of sentences.entries()) {
    const context = i && /\b(it|they|them|its|this|these|that|those)\b/.test(text)
      ? sentences[i-1] + ' ' + text : text;
    inspectFinish(text,context,add);
    inspectTransport(text,context,add);
    const hardware = /\b(handle|knob|hinge|fitting|pull|grip|hardware|bracket|mount|latch|rosette|escutcheon|mounting feet)\b/.test(context)
      || (/\b(metal|brass|copper|iron|steel)\b/.test(context) && /\b(wood|wooden|timber|oak|drawer)\b/.test(context));
    const pages = /\b(book|notebook|atlas|volume of|page|paper|sheet|folio|binding|spine|journal|manual|textbook|catalogue|ledger)\b/.test(context);
    const glass = /\b(glass|crystal|lens|globe|optic|visor|window|transparent cover)\b/.test(context);
    const emitter = /\b(lamp|bulb|lantern|flashlight|torch|spotlight|shade|sconce|candle)\b/.test(context);
    const naturalLight = /\b(?:fire|candle|sun|moon|star|sky|torch|head|street|gas|window)light\b/.test(text);
    const lighting = emitter || naturalLight || /\b(light|illumination|beam|lit|glow)\b/.test(context);
    if (naturalLight) add('lighting','light source');
    if (/\bshade\b/.test(text) && /\b(stripe|band|patch|pattern|dappled|cast|edge|striped)\b/.test(text))
      add('shadows','shadow pattern');
    if (/\bshadow\b/.test(text) &&
        /\b(missing|absent|invisible|lack|lacking|nothing|not|never|barely|faint|weak|vanish|disappear|none|without)\b/.test(text)) {
      add('shadows','missing cast shadow',hardware ? 'pull' : undefined);
      if (hardware) add('contact','hardware shadow','pull');
    }
    const seated = /\b(?:rest|resting|sit|sitting|seated|sit flush) (?:on|against|at|in)\b/.test(text);
    if (seated || (hardware && /\b(seat|sit|sitting|meets?|join|joint|against|contact|connect|attached|attachment|mounting|floating|pasted|stuck|glued|hover|flush|gap)\b/.test(text)))
      add('contact',hardware ? 'hardware fit' : 'resting on a surface',hardware ? 'pull' : undefined);
    const solid = /\b(block|slab|brick|chunk|monolithic|fused|merged|welded|glued|stuck|solid mass|single (?:mass|piece|surface)|one (?:piece|lump|mass|surface)|blend together|run together|melt together|indistinguishable)\b/.test(text);
    const layers = /\bseparat(?:e|ed|ing|ion)\b/.test(text) ||
      /\b(missing|lack|not|hard to|barely)\b.{0,45}\b(gap|space|distinguish|tell|make out|individual|see where)\b/.test(text);
    if (pages && (solid || layers)) {
      add('contact','page separation','atlas');
      add('shadows','page overlap','atlas');
    }
    inspectMaterials(text,hardware,pages && (solid || layers),add);
    const obscured = /\b(hide|hidden|hiding|obscure|obscured|obscuring|disappear|lose|lost|invisible|vanish|unreadable|illegible|glare|wash(?:e|ed|ing)? out)\b/.test(text);
    const reading = /\b((?:hard|difficult|easy|easier) to (?:see|read|recognize|pick out)|(?:not|barely|hardly) (?:see|read|find|make out|pick out|tell))\b/.test(text);
    if (glass && (obscured || reading)) {
      add('specular','reflection over detail','star-glass');
      add('hierarchy','visibility through glass','star-glass');
    } else if (reading && /\b(pointer|dial|needle|mark|marking|detail|hand|number|numeral|letter|text|label|symbol|type|scale|gauge|display|size|px)\b/.test(context)) {
      add('hierarchy','legibility at viewing size');
    }
    const fallsShort = /\b(dark|dim|unlit|unreadable|underexposed|in shadow|darkness|gloom|pitch black|missing (?:difference|effect|light|change)|nothing|barely|hardly|never|not (?:light|lighting|reach|illuminate|brighten|change|cast|hit))\b/.test(text);
    const receiving = /\b(on|lit|glow|glowing|burning|shine|shining|reach|illuminate|illuminating|leaving|paper|page|sheet|book|atlas|desk|table|surface|floor|wall|reading|pool of light)\b/.test(context);
    if (lighting && fallsShort && (receiving || (emitter && /\b(bright|still|remain|stay|yet|even)\b/.test(context))))
      add('lighting','light on a surface','reading-lamp');
    if (/\b(scuff|scuffing|abrasion|abraded|rough up)\b/.test(text)) add('wear','surface abrasion');
    const handling = /\b(hand|finger|thumb|palm|people|user)\b.{0,25}\b(touch|rub|grip|grab|hold|brush|press)\b/.test(text);
    const longUse = /\b(year|decade|daily|frequent|repeated|constant|often|regularly)\b/.test(text) &&
      /\b(hand|finger|elbow|palm|thumb|use|used|handling|rubbing|leaning|touching)\b/.test(text);
    if (handling || longUse) add('wear','frequent handling');
  }
  return {signals, routes};
}

// Prefer a specific phrase over the individual words inside it. Unrelated or
// weak matches are never padded with arbitrary choices to fill the limit.
function suggest(pool, task, limit = pool.length) {
  const exact = normalize(task);
  const exactMatch = pool.find(c => c.id === exact);
  if (exactMatch) return {hits:[{c:exactMatch,matched:[exact]}]};
  const {desired, omitted, sentences} = intent(task);
  const {signals,routes} = diagnose(sentences);
  const hits = [], excluded = new Set();
  // Related concepts can cross the search filters. Respect exclusions there too.
  const remaining = omitted.replace(namedMethod, name => { excluded.add(methodNames.get(name)); return ' | '; });
  if (remaining) for (const [id,terms] of cues) {
    // Holding one material fixed still allows a different surface to change.
    const otherMaterial = t => (id==='volume' && t.phrase==='steam' && /\b(?:mist|haze|fog)\b/.test(desired) && excluded.has('condensation')) || (id==='pbr' && t.phrase==='silver' && routes.has('band-tint')) ||
      (id==='textures' && ((t.phrase==='leather' && paperName.test(desired)) || (t.paper && hideName.test(desired))));
    if (terms.some(t => matchesCue(remaining,t) && !otherMaterial(t))) excluded.add(id);
  }
  for (const c of pool) {
    const matches = [];
    let score = 0;
    for (const label of signals.get(c.id) || []) {
      matches.push({phrase:label,label});
      score += 9;
    }
    for (const cue of cues.get(c.id)) {
      if (!matchesCue(desired,cue)) continue;
      // A cloudy flask describes its surface. Keep separate sky cues in mixed briefs.
      if (c.id==='clouds' && cue.phrase==='cloudy' &&
          !/\bcloudy\b/.test(desired.replace(/\bcloudy (?:(?!sky |and |over |with )[a-z]+ ){0,3}(?:pane|bottle|glass|window|flask|lens)\b/g,''))) continue;
      if (c.group==='living' && !matchesCue(desired.replace(idiom,' | '),cue)) continue;
      if (matches.some(term => contains(term.phrase,cue.phrase))) continue;
      matches.push(cue);
      score += cue.weight;
    }
    if (score && !excluded.has(c.id)) hits.push({c, score, matches});
  }
  // When two effects tie, keep the order of the problems we identified.
  // Page separation leads with contact, a missing shadow with the caster.
  const priority = new Map([...signals.keys()].map((id,i) => [id,i]));
  const ranked = hits.sort((a,b) => b.score - a.score ||
    (priority.get(a.c.id) ?? priority.size) - (priority.get(b.c.id) ?? priority.size));
  const selected = [], seen = new Set();
  let total = 0;
  for (const {c,matches} of ranked) {
    if (matches.every(({phrase}) => seen.has(phrase))) continue;
    // Count all distinct matches but attach checks only to the visible ones.
    total++;
    if (total <= limit) selected.push({c,matched:matches.map(m => m.label)});
    for (const {phrase} of matches) {
      seen.add(phrase);
      for (const word of phrase.split(' ')) seen.add(word);
    }
  }
  // A named detail links to a trial within its parent study. Respect an
  // excluded trial even if its broader method (e.g. PBR) is still relevant.
  const checks = [...routes].filter(([key,ids]) => !excluded.has(studies[key].comparison?.id) &&
      selected.some(({c})=>ids.has(c.id)))
    .map(([id,ids]) => ({id,...studies[id],methods:selected.filter(({c})=>ids.has(c.id)).map(({c})=>c.id)}));
  return {hits:selected, total, excluded, checks};
}

function search(q, collection, group, limit = 4) {
  const filter = c => !group || c.group === group;
  // “No shadows” can otherwise find unrelated words containing “no” in
  // a caption. Interpret an explicit exclusion before substring matching.
  const exclusion = /\b(?:no|without|omit|skip|remove|disable|turn off|leave out|avoid|don['’]t|do not)\s/i.test(q);
  const rows = exclusion ? [] : find(q,collection).filter(filter);
  if (!q?.trim()) return {rows};
  // A mention of leather in a camera caption used to hide the grain study.
  const words = normalize(q);
  // A named bench study leads the literal matches, including broad words
  // such as water which can also describe waves and planar reflections.
  if (rows.length && Object.values(shelves).some(([,studies]) => Object.hasOwn(studies,words)) && rows.includes(byId.get(words)))
    return {rows:[byId.get(words),...rows.filter(c => c.id!==words)]};
  if (rows.length && !hideName.test(words) && !paperName.test(words) && !/\battachment\b/.test(words)) return {rows};
  const selection = suggest(find('',collection).filter(filter),q,limit);
  if (rows.length && !selection.checks?.some(check=>check.evidence)) return {rows};
  return {rows:selection.hits.map(hit=>hit.c),selection};
}

const matcher = {suggest,search};
if (typeof module === 'object' && module.exports) module.exports = matcher;
else globalThis.ConceptMatcher = matcher;
})();
