'use strict';
// Browser and agent views share the same ordered records and source terms.
// Discovery is local and read-only, including when a saved design is supplied.
const {InputError} = require('../composer/design.js');
const {byId, groups, examples, examplesFor, sources, shelves, hasStudy} = require('./library.js');
const {suggest, combine} = require('./plan.cjs');
const {search} = require('./matcher.js');
const {existsSync} = require('node:fs');
const {posix, join} = require('node:path');
const own = Object.hasOwn;
const collections = {all:'All concepts', studies:'Explorer studies',
  ...Object.fromEntries(Object.entries(shelves).map(([id,[title]]) => [id, title])),
  ...Object.fromEntries(Object.entries(sources).map(([id,s]) => [id, s.title]))};
const ids = Object.freeze([...byId.keys()]);
const uri = id => 'materials://concepts/' + id;
const comparisonURI = id => uri(id) + '/comparison';
const hasPreviews = existsSync(join(__dirname,'previews','manifest.json'));
const href = url => posix.join('concepts', url);
const summary = ({id,title,group,need}) => ({id,title,group,need});
function preview(c) {
  const pair = require('./comparisons.js')[c.id];
  return {...summary(c), hasStudy:hasStudy(c), comparisonKind:pair.images ? 'assets' : 'illustration', uri:uri(c.id)};
}
const entries = [...byId.values()].map(summary);
const index = {count:ids.length, groups, collections, uri:uri('index')};
const limits = Object.freeze({task:4096, q:240, limit:ids.length});

function fail(code, key, message, allowed) {
  throw new InputError(code, '/concepts' + (key ? '/' + key : ''), message, allowed);
}
function object(value, key) {
  if (!value || typeof value !== 'object' || Array.isArray(value) ||
      ![null,Object.prototype].includes(Object.getPrototypeOf(value))) {
    fail('EXPECTED_OBJECT', key, 'Expected a JSON object.');
  }
}
function concept(id, key) {
  if (!byId.has(id)) fail('UNKNOWN_ID', key, 'Choose a concept ID from the index.', ids);
  return byId.get(id);
}
function validate(p) {
  object(p, '');
  const allowed = ['q','group','collection','limit','task','id','ids','host','spec'];
  for (const key of Object.keys(p).sort()) {
    if (!allowed.includes(key)) fail('UNKNOWN_FIELD', key.replace(/~/g,'~0').replace(/\//g,'~1'),
      'Unknown concept parameter.', allowed);
  }
  if (own(p,'host') && own(p,'spec')) fail('ARGUMENTS','host','Choose host defaults or supply a spec.');
  if (own(p,'spec')) object(p.spec, 'spec');
  const selectors = ['q','task','id','ids'].filter(key => own(p,key));
  if (selectors.length > 1) fail('ARGUMENTS', '', 'Choose one of q, task, id or ids.');
  if ((own(p,'id') || own(p,'ids')) && ['limit','group','collection'].some(key => own(p,key)))
    fail('ARGUMENTS', '', 'Use filters with a search or task. Exact IDs select their own records.');
  if (own(p,'ids')) {
    if (!Array.isArray(p.ids) || !p.ids.length || p.ids.length > ids.length)
      fail('INVALID_VALUE', 'ids', 'Choose a nonempty array of concept IDs.');
    if (new Set(p.ids).size !== p.ids.length) fail('DUPLICATE_ID','ids','Choose each technique once.');
  }
  for (const [key, choices] of [['group',groups],['collection',collections]]) {
    if (own(p,key) && (typeof p[key] !== 'string' || !own(choices,p[key])))
      fail('INVALID_VALUE', key, 'Choose a listed ' + key + '.', Object.keys(choices));
  }
  for (const key of ['task','q']) {
    if (own(p,key) && (typeof p[key] !== 'string' || !p[key].trim() || p[key].length > limits[key]))
      fail('INVALID_VALUE', key, 'Provide text up to ' + limits[key] + ' characters.');
  }
  if (own(p,'limit') && (!Number.isInteger(p.limit) || p.limit < 1 || p.limit > limits.limit))
    fail('INVALID_VALUE', 'limit', 'Choose a limit from 1 to ' + limits.limit + '.');
}

// Say which ready-made body fits the shot, what this project has seen of it
// and what may be shared, before listing the steps that improve it.
function living(id) {
  if (!existsSync(join(__dirname,'figures','guide.js'))) return {};
  const {studies, sources:bodies, status, distances, references, notes, recipe} = require('./figures/guide.js');
  const {note,kind,change,held,result,limit,next,how,refs} = studies[id];
  const subject = {base:'people', figure:'people', animal:'animals'}[id];
  const choices = bodies.filter(b => b.kind===subject).map(({distance,name,status:seen,ship,use,care,refs}) =>
    ({distance:distances[distance],name,evidence:status[seen],share:ship,use,care,links:refs.map(k=>references[k].url)}));
  return {research:{kind,change,held,result,limit,next,steps:how,agentGuide:'concepts/figures/'+recipe,notes:'concepts/figures/'+notes[note],
    ...(choices.length ? {choices} : {}), references:refs.map(k=>references[k])}};
}

// The portable editor can omit the research reader. Expand a single topic
// only on a detail query. A research setting never becomes a host control.
function research(id) {
  if (own(shelves.figures[1],id)) return living(id);
  if (!own(shelves.transport[1],id) || !existsSync(join(__dirname,'transport','guide.js'))) return {};
  const {studies, references, sections, future, cases} = require('./transport/guide.js');
  const {section,kind,change,held,result,limit,next,refs,field,cases:applications} = studies[id];
  const notes='concepts/transport/'+sections[section].file;
  const open=future.filter(q=>q.via===id).map(({name,question,trial,refs})=>
    ({name,question,trial,references:refs.map(k=>references[k])}));
  const outdoors='scenes/tide_gate/index.html#';
  const outdoor=existsSync(join(__dirname,'../scenes/tide_gate/index.html'))
    ? {field:outdoors+cases[field].hash, fieldStudies:applications.map(key=>{
      const {title,note,hash}=cases[key];
      return {id:key,title,href:outdoors+hash,note};
    })} : {};
  return {research:{kind,change,held,result,limit,next,notes,...outdoor,
    references:refs.map(k=>references[k]),...(open.length?{open}:{})}};
}
function detail(c) {
  const {id,description,aliases,apply,verify,prompt,check,related} = c;
  const pair = require('./comparisons.js')[id];
  const comparison = {labels:pair.labels,
    ...(hasPreviews ? {uri:comparisonURI(id),href:'concepts/previews/' + id + '.webp'} : {}),
    ...(pair.images ? {subject:pair.subject, images:pair.images.map(href)} : {})};
  return {...preview(c), description, aliases, apply, verify, prompt, check, related,
    href:'concepts/index.html#concept=' + id, comparison, ...research(id),
    ...(c.study ? {study:{title:c.study[0],href:href(c.study[1])}} : {}),
    examples:examplesFor(id).map(key => ({id:key,title:examples[key].title,
      href:'../../../examples/constellate/index.html#' + key})),
    sources:Object.entries(sources).filter(([,s]) => own(s.terms,id)).map(([key,s]) => ({
      collection:key, title:s.title, author:s.author, url:s.url, term:s.terms[id],
      position:Object.keys(s.terms).indexOf(id) + 1
    }))};
}

// Only point at existing axes that can test the effect. For example, a control
// for the key light is useful for specular reflection, not a way to enable SSR.
const tests = {
  roughness: /\.(roughness|leatherRoughness)$/,
  pbr: /\.alloy$/,
  textures: /^(frame\.wood|materials\.leather)$/,
  wear: /\.wear$/,
  lighting: /^(scene\.lighting|environment\.id|light\..+)$/,
  shadows: /^(scene\.lighting|light\.sizeMm)$/,
  contact: /^handles\.(left|right)\.angleDeg$/,
  specular: /^(scene\.(lighting|yawDeg)|light\.(azimuthDeg|elevationDeg))$/,
  volume: /^(medium\.density|light\.elevationDeg|environment\.id)$/,
  camera: /^scene\.(view|yawDeg|tiltDeg)$/,
  shading: /^presentation\.style$/,
  hierarchy: /^(gauge\.(construction|ornament)|presentation\.style|ornaments\.relief|lamp\.power)$/
};

function contextualize(result, p, engine) {
  const library = require('../library/collection.js');
  if (own(p,'host') && (typeof p.host !== 'string' || !own(library.hostNames,p.host)))
    fail('INVALID_VALUE','host','Choose a listed host.',Object.keys(library.hostNames));
  const spec = own(p,'host') ? library.base(p.host) : p.spec;
  if (!library.models.includes(spec.model))
    fail('WRONG_MODEL','spec/model','Use an authoring model. For a placement, supply its design.',library.models);
  const model = engine(spec.model);
  let resolved;
  try { resolved = model.resolve(spec); }
  catch (error) {
    if (!error.issue) throw error;
    const {code,path,message,allowed} = error.issue;
    fail(code,'spec' + path,message,allowed);
  }
  const {values, sources, spec:canonical} = resolved;
  const host = values['scene.host'] ?? 'cabinet-editor';
  const {locks} = canonical;
  const controls = {};
  for (const item of result.items || [result]) {
    const pattern = tests[item.id];
    const paths = pattern ? model.keys.filter(path => pattern.test(path) &&
      !(host === 'control' && path.startsWith('materials.leather'))) : [];
    item.testWith = [];
    for (const path of paths) {
      const protects = locks.filter(k => canonical.values[k] === null && model.catalog.axes[k].inherits === path);
      controls[path] = {value:values[path], locked:locks.includes(path),
        ...(sources[path] === path ? {} : {source:sources[path]}),
        ...(protects.length ? {protects} : {})};
      if (!controls[path].locked && !protects.length) item.testWith.push(path);
    }
    if (!item.testWith.length) item.guidanceOnly = paths.length ? 'protected' : 'no mapped control';
  }
  result.design = {host, model:canonical.model, locks, controls};
  return result;
}

function query(p, engine) {
  validate(p);
  const planning = own(p,'ids') || own(p,'task');
  let result, excluded;
  if (own(p,'id')) {
    result = detail(concept(p.id, 'id'));
  } else {
    const {rows:pool, selection:inferred} = p.ids ? {} : search(p.q,p.collection,p.group,p.limit);
    let checks;
    if (planning) {
      const selection = p.ids ? {hits:p.ids.map((id,i) => ({c:concept(id, 'ids/' + i)}))}
        : suggest(pool, p.task, p.limit ?? 4);
      excluded = selection.excluded;
      const items = selection.hits.map(({c, matched}) => ({
        ...preview(c), ...(matched ? {matched} : {}), verify:c.verify
      }));
      result = items.length ? {count:items.length, items} :
        {count:0, items, groups, hint:'No matching technique. Browse with concepts:{} and select ids by need.'};
      checks = selection.checks;
    } else {
      const items = pool.slice(0, p.limit).map(preview);
      result = {...index, count:inferred?.total ?? pool.length, items};
      if (inferred && items.length) {
        result.suggested = true;
        items.forEach((item,i)=>{item.matched=inferred.hits[i].matched;});
        checks = inferred.checks;
      }
    }
    // A reduced copy may omit a study. Only link checks for returned methods.
    if (checks?.length) {
      const selected = new Set(result.items.map(item => item.id));
      const available = checks.map(check => ({
        ...check, methods:check.methods.filter(id => selected.has(id))
      })).filter(check => check.methods.length && existsSync(join(__dirname,'..',check.href.split('#')[0])));
      if (available.length) result.checks = available;
    }
  }
  if (own(p,'host') || own(p,'spec')) contextualize(result, p, engine);
  if (planning && result.count) Object.assign(result,combine(result.items,excluded));
  return structuredClone(result);
}

module.exports = {query, index, entries, ids, limits, uri, hasPreviews, comparisonURI};
