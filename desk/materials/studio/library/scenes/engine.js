/* One pure scene contract. See CONTRACT.md. Use data.js before this file on disk. */
(function (root, build) {
  'use strict';
  if (typeof module === 'object' && module.exports) module.exports = build(require('./source.js'));
  else root.Instrument = build(root.InstrumentData);
})(globalThis, data => {
  'use strict';
  const {dimensions, scene, component, materials, environments} = data;
  const {model, axes, sweepLimit} = dimensions;
  const {hosts, views, seed} = scene;
  const keys = Object.keys(axes);
  const own = (o,k) => Object.prototype.hasOwnProperty.call(o,k);
  const record = (names, value) => Object.fromEntries(names.map(k => [k, value(k)]));
  const select = (o,names) => record(names, k => o[k]);
  const lightKeys = keys.filter(k => axes[k].inherits === 'environment.id');
  const gaugeKeys = keys.filter(k => axes[k].component === 'gauge');
  const rootFields = ['model','values','locks','instances','materials','environment','camera','output','seed'];
  const identity = {translationMm:[0,0,0], rotationDeg:[0,0,0], scale:1};
  const singleLine = /^[^\u0000-\u001f\u007f-\u009f\u2028\u2029\ud800-\udfff]*$/u;

  function freeze(o) {
    if (o && typeof o === 'object' && !Object.isFrozen(o)) {
      Object.values(o).forEach(freeze);
      Object.freeze(o);
    }
    return o;
  }
  class InputError extends Error {
    constructor(code, path, message, allowed) {
      super(message);
      this.name = 'InputError';
      this.issue = {code, path, message, ...(allowed ? {allowed} : {})};
    }
  }
  function fail(...args) { throw new InputError(...args); }
  const pointer = (path,key) => path+'/'+key.replace(/~/g,'~0').replace(/\//g,'~1');

  // Native JSON parsing handles escapes and syntax. Check member names separately
  // so an earlier edit cannot disappear behind a duplicate or an escaped spelling.
  // Decode bytes before parsing so malformed labels cannot acquire replacement characters.
  function parse(input) {
    let raw;
    if (typeof input === 'string') raw = input.replace(/^\uFEFF/,'');
    else if (ArrayBuffer.isView(input) || input instanceof ArrayBuffer) {
      try { raw = new TextDecoder('utf-8',{fatal:true}).decode(input); }
      catch { fail('ENCODING','','Expected UTF-8 JSON text.'); }
    } else fail('INVALID_JSON','','Expected JSON text.');
    let data;
    try { data = JSON.parse(raw); }
    catch { fail('INVALID_JSON','','Malformed JSON. Check names, commas and quotation marks.'); }
    const stack = [];
    for (const match of raw.matchAll(/"(?:[^"\\]|\\.)*"|[{}[\],]/g)) {
      const token = match[0], parent = stack.at(-1);
      if (token === '{' || token === '[') {
        const path = parent ? pointer(parent.path, String(parent.key)) : '';
        stack.push({path, key:0, names:token === '{' ? new Set() : null});
      } else if (token === '}' || token === ']') stack.pop();
      else if (token === ',') { if (!parent.names) parent.key++; }
      else if (parent?.names && /^\s*:/.test(raw.slice(match.index+token.length))) {
        const key = JSON.parse(token);
        if (parent.names.has(key)) fail('DUPLICATE_FIELD',pointer(parent.path,key),'Duplicate JSON key '+key+'.');
        parent.names.add(key);
        parent.key = key;
      }
    }
    return data;
  }
  function fields(obj, allowed, path, complete=false) {
    if (!obj || typeof obj !== 'object' || Array.isArray(obj) ||
        ![null,Object.prototype].includes(Object.getPrototypeOf(obj)))
      fail('EXPECTED_OBJECT',path,'Expected a JSON object.');
    for (const k of Object.keys(obj).sort())
      if (!allowed.includes(k)) fail('UNKNOWN_FIELD',pointer(path,k),'Unknown field '+k+'.',allowed);
    if (complete) for (const k of allowed)
      if (!own(obj,k)) fail('MISSING_FIELD',pointer(path,k),'Missing '+k+'.');
  }
  function list(value,path) {
    if (!Array.isArray(value)) fail('EXPECTED_LIST',path,'Expected an array.');
  }
  function paths(names,path) {
    list(names,path);
    for (let i=0; i<names.length; i++) {
      if (!keys.includes(names[i])) fail('UNKNOWN_FIELD',path+'/'+i,'Unknown field.',keys);
      if (names.indexOf(names[i]) !== i) fail('DUPLICATE_FIELD',path+'/'+i,'Field is listed twice.');
    }
    return keys.filter(k => names.includes(k));
  }
  function index(items,path) {
    list(items,path);
    const table = new Map();
    for (let i=0; i<items.length; i++) {
      const item = items[i], p = path+'/'+i+'/id';
      if (typeof item?.id !== 'string' || !item.id) fail('MISSING_ID',p,'Expected a stable identifier.');
      if (table.has(item.id)) fail('DUPLICATE_ID',p,'Duplicate identifier '+item.id+'.');
      table.set(item.id,item);
    }
    return table;
  }
  function need(table,id,path,code='UNKNOWN_ID') {
    if (!table.has(id)) fail(code,path,'Unknown identifier.',[...table.keys()]);
    return table.get(id);
  }
  function text(value,max) {
    return typeof value === 'string' && value.length <= max*2 &&
      singleLine.test(value) && [...value].length <= max;
  }
  function options(axis) {
    return [...(axis.inherits ? [null] : []), ...axis.options.map(o => o.value)];
  }
  function checked(k,v,path='/values/'+k) {
    const a = axes[k];
    if (a.inherits && v === null) return null;
    if (a.options) {
      const allowed = options(a);
      if (!allowed.includes(v)) fail('INVALID_VALUE',path,'Invalid '+a.label.toLowerCase()+'.',allowed);
    } else if (a.type === 'string') {
      if (!text(v,a.maxLength)) fail('INVALID_VALUE',path,'Use one line of up to '+a.maxLength+' characters.');
    } else {
      // The finest step is .005. Validate decimal precision before converting to
      // integer thousandths, so a nearby value never gets silently rounded.
      if (!Number.isFinite(v) || v < a.min || v > a.max || Math.round(v*1000)/1000 !== v ||
          (Math.round(v*1000)-Math.round(a.min*1000)) % Math.round(a.step*1000) !== 0)
        fail('INVALID_VALUE',path,'Expected '+a.min+' to '+a.max+' in steps of '+a.step+'.');
    }
    return v === 0 ? 0 : v;
  }

  const hostTable = index(hosts,'/hosts');
  const rigs = index(environments,'/environments');
  const stock = index(materials,'/materials');
  const frames = index(component.attachments,'/component/attachments');
  const joints = index(component.joints,'/component/joints');
  const mount = need(frames,'mount.back','/component/attachments','MISSING_FRAME');
  const slotKeys = {hardware:'materials.alloy', leather:'materials.leather', housing:'gauge.alloy'};
  function hostChanges(id) {
    const host = need(hostTable,id,'/values/scene.host','INVALID_VALUE');
    return freeze({'scene.host':id,'scene.view':'full',...host.defaults});
  }

  function effective(values) {
    const rig = rigs.get(values['environment.id']);
    const sources = {}, resolved = {};
    for (const k of keys) {
      const origin = axes[k].inherits;
      if (values[k] !== null) {
        resolved[k] = values[k];
        sources[k] = k;
      } else if (origin === 'environment.id') {
        resolved[k] = rig.values[k];
        sources[k] = 'environments/'+rig.id+'@'+rig.version+'/values/'+k;
      } else {
        resolved[k] = values[origin];
        sources[k] = origin;
      }
    }
    return {values:resolved,sources};
  }
  function camera(host,values) {
    const view = values['scene.view'];
    const frame = view === 'full' ? host.full : views[view];
    const centerMm = frame.withoutPlatesMm && values['gauge.construction'] < 4 ?
      frame.withoutPlatesMm : frame.centerMm;
    return {
      view, yawDeg:values['scene.yawDeg'], tiltDeg:values['scene.tiltDeg'],
      projection:'orthographic', centerMm, spanMm:frame.spanMm, rollDeg:frame.rollDeg
    };
  }
  function material(id,type,path) {
    const item = need(stock,id,path,'UNKNOWN_MATERIAL');
    if (item.type !== type) fail('WRONG_MATERIAL',path,'Expected a '+type+' material.');
    return {id,version:item.version};
  }
  function bindings(slots,values) {
    return Object.fromEntries(slots.map(({id,type}) => {
      const name = own(slotKeys,id) ? values[slotKeys[id]] : id;
      return [id,material(name,type,'/bindings/'+id)];
    }));
  }
  function instances(host,authored,values) {
    const socket = host.sockets[0];
    // The rear attachment is the gauge's local origin with identity orientation.
    // In this model version the gauge transform is therefore the socket frame.
    const transform = {translationMm:socket.originMm,rotationDeg:socket.rotationDeg,scale:1};
    return [
      {id:'host',parent:null,component:host.component,socket:null,frame:null,transform:identity,
        bindings:bindings(host.slots,values),overrides:{}},
      {id:'gauge',parent:'host',component:component.id,socket:socket.id,frame:mount.id,transform,
        bindings:bindings(component.slots,values),overrides:select(authored,gaugeKeys.filter(k=>authored[k]!==null))}
    ];
  }
  function compose(authored,locks) {
    const {values} = effective(authored);
    const host = hostTable.get(values['scene.host']), rig = rigs.get(values['environment.id']);
    return freeze({
      model,values:authored,locks,instances:instances(host,authored,values),
      materials:{
        alloy:material(values['materials.alloy'],'metal','/materials/alloy'),
        leather:material(values['materials.leather'],'leather','/materials/leather')
      },
      environment:select(rig,['id','version','reference']),
      camera:camera(host,values),output:host.output,seed
    });
  }

  // Mirrors in the saved document (camera, assignments and graph) are exact
  // snapshots. Reject stale references before a renderer can interpret them.
  function same(actual,expected,path,code='INCONSISTENT_SCENE') {
    if (Array.isArray(expected)) {
      list(actual,path);
      if (actual.length !== expected.length) fail(code,path,'Expected '+expected.length+' entries.');
      for (let i=0; i<expected.length; i++) same(actual[i],expected[i],path+'/'+i,code);
    } else if (expected && typeof expected === 'object') {
      fields(actual,Object.keys(expected),path,true);
      for (const k of Object.keys(expected)) {
        const issue = k === 'version' ? 'UNKNOWN_VERSION' : code;
        same(actual[k],expected[k],pointer(path,k),issue);
      }
    } else if (actual !== expected) {
      fail(code,path,'Expected '+JSON.stringify(expected)+' for this scene.',[expected]);
    }
  }
  function checkGraph(items,expected) {
    const byId = index(items,'/instances');
    const location = id => '/instances/'+items.indexOf(byId.get(id));
    const active = new Set(), done = new Set();
    function visit(id) {
      if (done.has(id)) return;
      const path = location(id)+'/parent', {parent} = byId.get(id);
      active.add(id);
      if (parent !== null) {
        if (active.has(parent)) fail('CYCLE',path,'Circular instance parent.');
        need(byId,parent,path,'MISSING_PARENT');
        visit(parent);
      }
      active.delete(id);
      done.add(id);
    }
    for (const id of byId.keys()) {
      if (!expected.some(item => item.id === id)) fail('UNKNOWN_INSTANCE',location(id)+'/id','Unknown instance.');
    }
    for (const id of byId.keys()) visit(id);
    for (const instance of expected) {
      const actual = need(byId,instance.id,'/instances','MISSING_INSTANCE');
      const path = location(instance.id);
      fields(actual,Object.keys(instance),path,true);
      const codes = {component:'UNKNOWN_COMPONENT',socket:'UNKNOWN_SOCKET',frame:'UNKNOWN_FRAME',
        transform:'INVALID_TRANSFORM',bindings:'INVALID_BINDING',parent:'INVALID_PARENT'};
      for (const key of Object.keys(instance))
        same(actual[key],instance[key],path+'/'+key,codes[key]);
    }
  }
  function canonical(doc) {
    fields(doc,rootFields,'');
    if (doc.model !== model) fail('WRONG_MODEL','/model','Unsupported model or version.',[model]);
    fields(doc,rootFields,'',true);
    fields(doc.values,keys,'/values',true);
    const spec = compose(record(keys,k => checked(k,doc.values[k])),paths(doc.locks,'/locks'));
    checkGraph(doc.instances,spec.instances);
    for (const k of ['materials','environment','camera','output','seed']) same(doc[k],spec[k],'/'+k);
    return spec;
  }
  function create(values={},locks=[]) {
    fields(values,keys,'/values');
    const host = checked('scene.host',own(values,'scene.host') ? values['scene.host'] : axes['scene.host'].default);
    const defaults = hostTable.get(host).defaults;
    const exact = record(keys,k => checked(k,own(values,k) ? values[k] : (defaults[k] ?? axes[k].default)));
    return compose(exact,paths(locks,'/locks'));
  }
  function guard(base,key) {
    if (base.locks.includes(key)) fail('LOCKED','/values/'+key,axes[key].label+' is locked.');
  }
  function patch(doc,changes) {
    const base = canonical(doc);
    fields(changes,keys,'/values');
    for (const k of keys) if (own(changes,k)) guard(base,k);
    const next = create({...base.values,...changes},base.locks);
    const before = effective(base.values), after = effective(next.values);
    for (const k of base.locks) {
      if (before.values[k] !== after.values[k])
        fail('LOCKED','/values/'+k,k+' is locked and inherits from '+before.sources[k]+'.');
    }
    return next;
  }
  function locks(doc,names) {
    return freeze({...canonical(doc),locks:paths(names,'/locks')});
  }
  function mechanism(values) {
    const level = values['gauge.construction'], ornament = values['gauge.ornament'];
    const parts = component.parts.filter(p => p.fromLevel <= level && level <= (p.untilLevel ?? 5)
      && (!p.ornament || p.ornament === ornament));
    const [low,high] = joints.get('reading').limitsDeg;
    const angle = low+values['gauge.reading']*(high-low)/100;
    const a = joints.get(component.gearPair.driver), b = joints.get(component.gearPair.driven);
    return {
      parts:parts.map(p => p.id),
      functional:parts.filter(p => !p.ornament).map(p => p.id),
      pointerClockwiseDeg:angle,
      rotationDeg:{reading:-angle || 0,[a.id]:a.phaseDeg-angle,[b.id]:b.phaseDeg+angle*a.teeth/b.teeth}
    };
  }
  function resolve(doc) {
    const spec = canonical(doc), {values,sources} = effective(spec.values);
    const environment = {...spec.environment,values:select(values,lightKeys)};
    return freeze({
      spec,values,sources,instances:spec.instances,materials:spec.materials,environment,
      camera:spec.camera,output:spec.output,seed,mechanism:mechanism(values)
    });
  }
  function diff(a,b) {
    const left = resolve(a), right = resolve(b);
    const delta = (x,y) => keys.filter(k=>x[k]!==y[k]).map(path=>({path,before:x[path],after:y[path]}));
    return freeze({
      values:delta(left.spec.values,right.spec.values),
      locks:keys.filter(k=>left.spec.locks.includes(k)!==right.spec.locks.includes(k))
        .map(path=>({path,locked:right.spec.locks.includes(path)})),
      effective:delta(left.values,right.values),
      sources:delta(left.sources,right.sources)
    });
  }
  function link(doc) {
    return 'index.html#spec='+encodeURIComponent(JSON.stringify(canonical(doc)));
  }
  function fromHash(hash) {
    if (typeof hash !== 'string' || !hash.startsWith('#spec='))
      fail('INVALID_LINK','','Expected a specification link.');
    let raw;
    try { raw = decodeURIComponent(hash.slice(6)); }
    catch { fail('INVALID_LINK','','Malformed specification link.'); }
    return canonical(parse(raw));
  }
  function samples(doc,k) {
    const spec = canonical(doc);
    if (!keys.includes(k)) fail('UNKNOWN_FIELD','/vary','Unknown field.',keys);
    const a = axes[k], current = spec.values[k];
    if (a.options) return freeze(options(a));
    if (a.type === 'string') return freeze([...new Set([a.default,current])]);
    const stops = new Set([a.min,a.max]);
    if (a.inherits === 'environment.id') stops.add(rigs.get(spec.values['environment.id']).values[k]);
    else if (a.inherits) {
      stops.add(axes[a.inherits].default);
      stops.add(spec.values[a.inherits]);
    } else stops.add(a.default);
    if (current !== null) stops.add(current);
    if (k === 'scene.yawDeg' || k === 'scene.tiltDeg') stops.add(0);
    const sorted = [...stops].sort((a,b)=>a-b);
    return freeze(a.inherits ? [null,...sorted] : sorted);
  }
  function sweep(doc,vary) {
    const base = canonical(doc), useSamples = Array.isArray(vary);
    if (!useSamples) fields(vary,keys,'/vary');
    const names = useSamples ? paths(vary,'/vary') : keys.filter(k => own(vary,k));
    if (!names.length) fail('EMPTY_SWEEP','/vary','Choose at least one field.',keys);
    let count = 1;
    const dimensions = names.map(k => {
      guard(base,k);
      const path = '/vary/'+k, values = useSamples ? samples(base,k) : vary[k];
      list(values,path);
      if (!values.length) fail('EMPTY_SWEEP',path,'Choose at least one value.');
      count *= values.length;
      if (count > sweepLimit) fail('SWEEP_LIMIT','/vary','Choose at most '+sweepLimit+' combinations.');
      const seen = new Set();
      for (let i=0; i<values.length; i++) {
        const v = checked(k,values[i],path+'/'+i);
        if (seen.has(v)) fail('DUPLICATE_VALUE',path+'/'+i,'Value is listed twice.');
        seen.add(v);
      }
      return [k,values];
    });
    let patches = [{}];
    for (const [k,values] of dimensions)
      patches = patches.flatMap(change => values.map(v => ({...change,[k]:v})));
    return freeze(patches.map(change => patch(base,change)));
  }
  function matrix() {
    const {values,locks,axes} = dimensions.matrix;
    return sweep(create(values,locks),axes);
  }
  function matrixId(doc) {
    const spec = canonical(doc);
    return dimensions.matrix.axes.map(k => spec.values[k]).join('-');
  }
  function recipe(name,changes) {
    if (!text(name,64) || !name.trim()) fail('INVALID_NAME','/name','Use a name of 1 to 64 characters.');
    name = name.trim();
    const id = name.normalize('NFC').toLowerCase().replace(/[^\p{Letter}\p{Number}]+/gu,'-').replace(/^-|-$/g,'');
    if (!id) fail('INVALID_NAME','/name','Include a letter or number in the name.');
    fields(changes,keys,'/changes');
    const names = keys.filter(k => own(changes,k));
    if (!names.length) fail('EMPTY_RECIPE','/changes','Specify at least one change.',keys);
    return freeze({model,id,name,changes:record(names,k=>checked(k,changes[k],'/changes/'+k))});
  }

  // Fail fast when one of the source definitions drifts out of contract.
  function validateLibrary() {
    same(model,'nocturne.scene@1','/model');
    same(component.id,'nocturne.gauge@1','/component/id');
    same(component.units,{length:'mm',angle:'deg'},'/component/units');
    same(mount.originMm,[0,0,0],'/component/mount.back/originMm');
    same(mount.rotationDeg,[0,0,0],'/component/mount.back/rotationDeg');
    const slots = index(component.slots,'/component/slots');
    for (const id of ['housing','face','pointer','cover','movement']) need(slots,id,'/component/slots');
    for (const p of index(component.parts,'/component/parts').values()) {
      if (p.attachment) need(frames,p.attachment,'/component/parts/'+p.id+'/attachment');
      for (const id of p.slots) need(slots,id,'/component/parts/'+p.id+'/slots');
    }
    for (const id of ['reading',component.gearPair.driver,component.gearPair.driven])
      need(joints,id,'/component/joints');
    for (const k of keys) {
      const a = axes[k];
      checked(k,a.default,'/axes/'+k+'/default');
      if (a.inherits && (!keys.includes(a.inherits) || axes[a.inherits].inherits))
        fail('INVALID_SOURCE','/axes/'+k+'/inherits','Expected an independent input.');
    }
    for (const [table,path] of [[hostTable,'/hosts'],[rigs,'/environments'],[stock,'/materials']])
      for (const item of table.values()) same(item.version,1,path+'/'+item.id+'/version','UNKNOWN_VERSION');
    for (const id of options(axes['scene.host'])) {
      const path = '/hosts/'+id, host = need(hostTable,id,path);
      const socket = need(index(host.sockets,path+'/sockets'),'instrument',path+'/sockets','UNKNOWN_SOCKET');
      same(socket.frame,mount.id,path+'/sockets/instrument/frame','UNKNOWN_FRAME');
      same(socket.originMm,[0,0,0],path+'/sockets/instrument/originMm');
      same(socket.rotationDeg,[0,0,0],path+'/sockets/instrument/rotationDeg');
      index(host.slots,path+'/slots');
      create({'scene.host':id});
    }
    for (const id of options(axes['environment.id'])) {
      const path = '/environments/'+id, rig = need(rigs,id,path);
      fields(rig.values,lightKeys,path+'/values',true);
      for (const k of lightKeys) {
        const p = path+'/values/'+k;
        if (checked(k,rig.values[k],p) === null) fail('INVALID_VALUE',p,'A rig must provide a number.');
      }
    }
    for (const id of options(axes['materials.alloy'])) material(id,'metal','/materials/'+id);
    for (const id of options(axes['materials.leather'])) material(id,'leather','/materials/'+id);
    index(dimensions.recipes,'/recipes');
  }
  validateLibrary();
  const recipes = dimensions.recipes.map(({id,name,changes,...metadata}) => {
    if (own(metadata,'reference')) {
      const rig = need(rigs,changes['environment.id'],'/recipes/'+id);
      // The neutral bench may carry an independent visual study. Dedicated
      // environment switches retain the original light reference and ID.
      if (rig.reference !== null || id === rig.id)
        same(metadata.reference,rig.reference,'/recipes/'+id+'/reference');
      if (metadata.reference !== null) same(metadata.reference,id,'/recipes/'+id+'/reference');
    }
    return {...recipe(name,changes),id,...metadata};
  });
  const assetChanges = Object.fromEntries(['materials.alloy','materials.leather'].flatMap(
    k => axes[k].options.map(({value})=>[value,{[k]:value}])
  ));
  const catalog = freeze({...dimensions,...scene,component,materials,environments,recipes,assetChanges});

  function fieldSchema(a,override=false) {
    const common = {
      type:a.inherits && !override ? [a.type,'null'] : a.type,title:a.label,description:a.description,default:a.default
    };
    if (a.options) return {...common,enum:options(a)};
    if (a.type === 'string') return {...common,maxLength:a.maxLength,pattern:singleLine.source};
    const field = {...common,minimum:a.min,maximum:a.max};
    if (Number.isInteger(a.step)) return {...field,multipleOf:a.step};
    // As on Station, use integer thousandths for exact decimal stops.
    // A derived override omits inherited values instead of storing null.
    const stops = a.inherits && !override ? [null] : [];
    const last = Math.round(a.max*1000), step = Math.round(a.step*1000);
    for (let n=Math.round(a.min*1000);n<=last;n+=step) stops.push(n/1000);
    return {...field,$comment:'Step '+a.step+' from '+a.min+'.',enum:stops};
  }
  function object(properties,required=Object.keys(properties)) {
    return {type:'object',additionalProperties:false,required,properties};
  }
  function bindingSchema(slot) {
    const key = slotKeys[slot.id];
    const ids = key ? axes[key].options.map(o => o.value) : [slot.id];
    return {enum:ids.map(id=>material(id,slot.type,'/bindings/'+slot.id))};
  }
  function instanceSchema(def,isHost) {
    const defaults = create({'scene.host':isHost ? def.id : 'cuff'}).instances[isHost ? 0 : 1];
    const fixed = ['id','parent','component','socket','frame','transform'];
    const overrides = record(gaugeKeys,k => fieldSchema(axes[k],true));
    return object({
      ...record(fixed,k=>({const:defaults[k]})),
      bindings:object(Object.fromEntries(def.slots.map(slot => [slot.id,bindingSchema(slot)]))),
      overrides:isHost ? object({}) : object(overrides,gaugeKeys.filter(k=>!axes[k].inherits))
    });
  }
  const hostVariants = hosts.map(host => instanceSchema(host,true));
  const cameraFrames = [...hosts.map(h=>h.full),...Object.values(views)];
  const unique = values => [...new Map(values.map(v=>[JSON.stringify(v),v])).values()];
  const schema = freeze({
    $schema:'https://json-schema.org/draft/2020-12/schema',
    title:'Nocturne instrument scene',
    description:'Complete scene. Use canonical() to verify cross-field relationships, including the saved bindings and camera.',
    ...object({
      model:{const:model},
      values:object(record(keys,k=>fieldSchema(axes[k]))),
      locks:{type:'array',uniqueItems:true,items:{type:'string',enum:keys}},
      instances:{
        type:'array',minItems:2,maxItems:2,
        items:{oneOf:[{$ref:'#/$defs/host'},{$ref:'#/$defs/gauge'}]},
        contains:{$ref:'#/$defs/gauge'},minContains:1,maxContains:1
      },
      materials:object({alloy:bindingSchema({id:'hardware',type:'metal'}),leather:bindingSchema({id:'leather',type:'leather'})}),
      environment:{enum:environments.map(item=>select(item,['id','version','reference']))},
      camera:object({
        view:fieldSchema(axes['scene.view']),
        yawDeg:fieldSchema(axes['scene.yawDeg']),tiltDeg:fieldSchema(axes['scene.tiltDeg']),
        projection:{const:'orthographic'},
        centerMm:{enum:unique([...cameraFrames.map(v=>v.centerMm),views.movement.withoutPlatesMm])},
        spanMm:{enum:[...new Set(cameraFrames.map(v=>v.spanMm))]},
        rollDeg:{enum:[...new Set(cameraFrames.map(v=>v.rollDeg))]}
      }),
      output:{enum:unique(hosts.map(host=>host.output))},
      seed:{const:seed}
    }),
    $defs:{host:{oneOf:hostVariants},gauge:instanceSchema(component,false)}
  });

  return freeze({catalog,schema,keys,parse,create,canonical,resolve,patch,locks,samples,sweep,diff,
    recipe,link,fromHash,hostChanges,matrix,matrixId,InputError});
});
