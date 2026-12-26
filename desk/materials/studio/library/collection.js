/* The same read-only inventory for offline pages and agent commands.
 * Load Cabinet, Instrument, Station and CollectionStock before this script. */
(function(root,factory){
  'use strict';
  if(typeof module==='object'&&module.exports)
    module.exports=factory(require('../composer/design.js'),require('./scenes/engine.js'),
      require('./station/engine.js'),require('./collection-stock.js'));
  else root.DesignLibrary=factory(root.Cabinet,root.Instrument,root.Station,root.CollectionStock);
})(globalThis,(C,I,S,stock)=>{
  'use strict';
  const kinds=['component','assembly','preset','material','environment'];
  const original='cabinet-editor';
  const gauge=I.catalog.component,lamp=S.catalog.lamp;
  const mounted=[...I.catalog.hosts,...S.catalog.hosts];
  const gaugeHosts=mounted.map(h=>h.id);
  const hostNames={[original]:'Original cabinet',...Object.fromEntries(mounted.map(h=>[h.id,
    h.id==='cabinet'?'Gauge cabinet':h.name]))};
  const hosts=Object.keys(hostNames);
  const engines=[C,I,S],models=engines.map(e=>e.catalog.model);
  const engine=host=>host===original?C:host==='station'?S:I;
  const items=[],table=new Map(),initial=new Map();
  const unique=arr=>[...new Set(arr)];
  const own=(o,k)=>Object.hasOwn(o,k);
  const doc=(label,href)=>({label,href});
  const cabinetId=id=>'component.cabinet.'+id;
  const fields=(e,id)=>e.keys.filter(k=>e.catalog.axes[k].component===id);
  function freeze(o){
    if(o&&typeof o==='object'&&!Object.isFrozen(o)){
      Object.values(o).forEach(freeze);
      Object.freeze(o);
    }
    return o;
  }
  function fail(...args){throw new I.InputError(...args);}
  function object(o,allowed,path=''){
    if(!o||typeof o!=='object'||Array.isArray(o)||![null,Object.prototype].includes(Object.getPrototypeOf(o)))
      fail('EXPECTED_OBJECT',path,'Expected a JSON object.');
    if(allowed)for(const k of Object.keys(o).sort())if(!allowed.includes(k))
      fail('UNKNOWN_FIELD',path+'/'+k.replace(/~/g,'~0').replace(/\//g,'~1'),'Unknown field '+k+'.',allowed);
  }
  function allowed(value,choices,key){
    if(!choices.includes(value))fail('INVALID_VALUE','/'+key,'Choose a listed '+key+'.',choices);
  }
  function base(host){
    allowed(host,hosts,'host');
    return host===original?C.create():engine(host).create({'scene.host':host});
  }
  for(const host of hosts)initial.set(host,engine(host).resolve(base(host)));
  function link(spec){
    const e=engines.find(e=>e.catalog.model===spec?.model);
    if(!e)fail('WRONG_MODEL','/model','Unsupported model or version.',models);
    return (e===C?'../':'')+e.link(spec);
  }
  function get(id,path='/id'){
    if(!table.has(id))fail('UNKNOWN_ID',path,'Unknown design library item.');
    return table.get(id);
  }

  // Defaults belong to the initial host. Record exceptions for controls whose
  // initial value depends on the host (notably yaw, tilt and framing).
  function control(raw,item,selection){
    const path=typeof raw==='string'?raw:raw.path;
    const valid=unique(raw.hosts||item.hosts).filter(h=>item.hosts.includes(h)&&engine(h).keys.includes(path));
    const host=valid.includes(item.defaultHost)?item.defaultHost:valid[0];
    if(!host)throw Error('Missing control '+item.id+' / '+path);
    const axis=engine(host).catalog.axes[path];
    function defaults(h){
      const o=initial.get(h);
      const state={default:o.spec.values[path],effectiveDefault:o.values[path],defaultSource:o.sources[path]};
      if(selection){
        const selected=selection(h);
        state.selectedValue=selected.spec.values[path];
        state.selectedEffective=selected.values[path];
        state.selectedSource=selected.sources[path];
      }
      return state;
    }
    const primary=defaults(host);
    const field={path,...axis,...primary,hosts:valid};
    if(host!==item.defaultHost)field.defaultHost=host;
    const different={};
    for(const h of valid){
      const values=defaults(h);
      if(Object.keys(primary).some(k=>primary[k]!==values[k]))different[h]=values;
    }
    if(Object.keys(different).length)field.hostDefaults=different;
    if(axis.options){
      // design() takes the destination separately. A patch can restate that
      // destination but cannot switch it. Framing also depends on the host.
      function choices(h){
        const options=engine(h).catalog.axes[path].options;
        return path==='scene.host'?options.filter(o=>o.value===h):options;
      }
      field.options=choices(host);
      for(const h of valid){
        if(h===host)continue;
        const options=choices(h);
        if(options!==field.options&&JSON.stringify(options)!==JSON.stringify(field.options))
          (field.hostOptions??={})[h]=options;
      }
    }
    return field;
  }
  function add(row){
    if(table.has(row.id))throw Error('Duplicate design library id '+row.id);
    const destinations=unique(row.hosts);
    const selectable=row.selectable===false?[]:unique(row.selectableHosts||destinations);
    const preferred=selectable.includes(row.defaultHost)?row.defaultHost:selectable[0]||destinations[0];
    if(!destinations.length||destinations.some(h=>!hosts.includes(h))||
       selectable.some(h=>!destinations.includes(h)))throw Error('Invalid hosts for '+row.id);
    const item={...row,hosts:destinations,models:unique(destinations.map(h=>engine(h).catalog.model)),
      defaultHost:preferred,editable:!!selectable.length,selectableHosts:selectable,
      tags:unique(row.tags||[]),links:row.links||[],uses:[],usedBy:[],presets:[]};
    const selections=new Map();
    function selection(host){
      if(!selections.has(host)){
        const e=engine(host);
        const changes=row.changesByHost?.[host]??row.changes;
        const spec=e.patch(initial.get(host).spec,changes);
        selections.set(host,e.resolve(spec));
      }
      return selections.get(host);
    }
    item.controls=(row.controls||[]).map(k=>control(k,item,row.changes?selection:null));
    items.push(item);
    table.set(item.id,item);
    return item;
  }
  function connect(parent,child){
    const a=get(parent),b=get(child);
    if(!a.uses.includes(child))a.uses.push(child);
    if(!b.usedBy.includes(parent))b.usedBy.push(parent);
  }

  // A part is registered once per definition. Its actual placements live on
  // the assemblies, preserving the panel's off-centre instrument mount.
  function reusable(def,e,id,name,description,tags,links,hosts){
    const {units,boundsMm,bodyRadiusMm,attachments,slots,parts}=def;
    add({id:def.id,kind:'component',scope:'reusable',name,description,tags,hosts,
      controls:fields(e,id),links,units,boundsMm,bodyRadiusMm,attachments,slots,parts,
      ...(def.joints?{joints:def.joints,gearPair:def.gearPair}:{})});
  }
  reusable(gauge,I,'gauge','Mechanical gauge',
    'A rear-mounted dial with a pivoting hand, five construction levels and optional meshing gears.',
    ['gauge','dial','instrument','movement','reusable'],
    [doc('Gauge definition','components/gauge.json'),doc('Mechanism inspector','mechanism/index.html'),
      doc('Gauge guide','components/README.md')],gaugeHosts);
  reusable(lamp,S,'lamp','Signal lamp',
    'A coloured glass optic, light source and metal housing on their own rear mount.',
    ['lamp','signal','indicator','lens','reusable'],
    [doc('Lamp definition','station/lamp.json'),doc('Signal controls','station/catalog.json'),
      doc('Ruby example','station/examples/ruby.json')],['station']);

  const cabinetParts=C.catalog.components.filter(c=>c.id!=='scene');
  for(const part of cabinetParts){
    const settings=part.id==='materials.hardware';
    add({id:cabinetId(part.id),kind:'component',scope:'model-bound',
      role:settings?'settings':'part',component:part.id,name:part.label,description:part.description,
      tags:['original cabinet',settings?'shared settings':'cabinet part',part.id],
      parent:part.parent==='scene'?C.catalog.model:cabinetId(part.parent),
      hosts:[original],controls:fields(C,part.id),links:[doc('Cabinet guide','../composer/README.md')]});
  }
  add({id:C.catalog.model,kind:'assembly',name:hostNames[original],description:
    'The original music cabinet editor with hinged handles, a lettered dial, decorative mounts and a plaque.',
    tags:['cabinet','original','music','handles','plaque'],hosts:[original],controls:C.keys,
    placements:[],slots:[],sockets:[],links:[doc('Cabinet editor','../index.html'),
      doc('Cabinet controls','../composer/AGENT-API.md')]});
  for(const part of cabinetParts)connect(C.catalog.model,cabinetId(part.id));

  for(const h of mounted){
    const e=engine(h.id),scene=initial.get(h.id);
    const placements=scene.instances.slice(1).map(({id,component,socket,frame,transform})=>
      ({id,component,socket,frame,transform}));
    const assembly=add({id:h.component,kind:'assembly',name:hostNames[h.id],description:h.description,
      tags:[h.id,'gauge',...(e===S?['station 3a','lamp','signal','panel']:[])],hosts:[h.id],controls:e.keys,
      units:gauge.units,slots:h.slots,sockets:h.sockets,placements,output:scene.output,
      links:[doc('Host definition',e===S?'station/host.json':'scenes/hosts.json'),
        doc('Saved example',(e===S?'station':'scenes')+'/examples/'+h.id+'.json')]});
    for(const part of placements)connect(assembly.id,part.component);
  }

  // A recipe can apply in both engines when its ID, label and patch match.
  // Model-specific versions of a recipe keep distinct entries.
  const variants=new Map();
  for(const e of engines){
    for(const recipe of e.catalog.recipes){
      const {id,name,changes,reference}=recipe;
      const destinations=hosts.filter(h=>engine(h)===e&&(!own(changes,'scene.host')||changes['scene.host']===h));
      const key=JSON.stringify([id,name,reference,Object.entries(changes).sort(([a],[b])=>a<b?-1:a>b?1:0)]);
      if(!variants.has(key)){
        const suffix=e===S&&I.catalog.recipes.some(r=>r.id===id)?'station.':'';
        const links=[];
        if(reference)links.push(doc('Compare recipe','references.html?reference='+reference));
        if(e===S&&['ruby','green'].includes(id))links.push(doc('Saved example','station/examples/'+id+'.json'));
        variants.set(key,{id:'preset.'+suffix+id,kind:'preset',name,recipeId:id,changes,links,
          ...(reference===undefined?{}:{reference}),hosts:[],tags:[id,...(reference?['reference',reference]:[])],
          controls:Object.keys(changes),targets:[]});
      }
      variants.get(key).hosts.push(...destinations);
    }
  }
  const components=items.filter(item=>item.kind==='component');
  const assemblies=items.filter(item=>item.kind==='assembly');
  const intersects=(a,b)=>a.some(key=>b.includes(key));
  function targets(part,preset){
    if(!intersects(part.hosts,preset.hosts))return false;
    const c=preset.changes;
    if(part.controls.some(a=>own(c,a.path)||(a.inherits&&own(c,a.inherits))))return true;
    if(part.id===gauge.id)return own(c,'scene.host')||['gauge','movement'].includes(c['scene.view']);
    if(part.id===lamp.id)return c['scene.host']==='station'||c['scene.view']==='lamp';
    return false;
  }
  function related(item,preset){
    if(!item.presets.includes(preset.id))item.presets.push(preset.id);
    if(!preset.targets.includes(item.id))preset.targets.push(item.id);
  }
  function summary(preset){
    const labels=preset.controls.map(a=>{
      const value=preset.changes[a.path];
      const name=a.options?.find(o=>o.value===value)?.label;
      const text=value===null?'inherited':value===''?'blank':name??String(value)+(a.unit||'');
      return a.label+' '+text;
    });
    if(labels.length>3)return labels.slice(0,3).join(' · ')+' · '+(labels.length-3)+' more fields';
    return labels.join(' · ');
  }
  const presets=[];
  for(const variant of variants.values()){
    const preset=add(variant);
    preset.description=summary(preset);
    for(const assembly of assemblies)if(intersects(assembly.hosts,preset.hosts))related(assembly,preset);
    for(const component of components)if(targets(component,preset))related(component,preset);
    presets.push(preset);
  }

  // Bindings describe supported slots. Preserve both directions separately
  // from recipe targets, so a four-host gauge still has four mounting parents.
  const stockRows=stock({cabinet:C,instrument:I,station:S});
  for(const row of stockRows)add(row);
  for(const row of stockRows){
    const item=get(row.id);
    for(const id of row.uses||[])connect(item.id,id);
    for(const id of row.usedBy||[])connect(id,item.id);
    for(const binding of row.bindings||[]){
      const {component,host,path,value}=binding;
      if(!item.hosts.includes(host))continue;
      if(component)connect(component,item.id);
      if(!path)continue;
      for(const preset of presets){
        if(!preset.hosts.includes(host)||preset.changes[path]!==value)continue;
        connect(preset.id,item.id);
        if(item.selectableHosts.includes(host))related(item,preset);
      }
    }
  }
  const normalize=s=>s.normalize('NFC').trim().toLowerCase();
  const searchText=new Map(items.map(item=>[item.id,normalize([
    item.id,item.name,item.kind,item.description,...item.tags,...item.hosts,...item.models,
    ...item.hosts.map(h=>hostNames[h]),...item.controls.flatMap(c=>[c.path,c.label])
  ].join(' '))]));
  function search(filters={}){
    object(filters,['q','kind','host','model','tag','uses','usedBy']);
    for(const [k,choices] of [['host',hosts],['kind',kinds],['model',models]])
      if(own(filters,k))allowed(filters[k],choices,k);
    for(const k of ['q','tag'])if(own(filters,k)&&typeof filters[k]!=='string')
      fail('INVALID_VALUE','/'+k,'Expected text.');
    for(const k of ['uses','usedBy'])if(own(filters,k))get(filters[k],'/'+k);
    // A shared finish may belong to several models, but each assembly belongs to one.
    if(filters.host && filters.model && engine(filters.host).catalog.model!==filters.model)
      return Object.freeze([]);
    const words=normalize(filters.q||'').split(/\s+/).filter(Boolean);
    return Object.freeze(items.filter(item=>
      (!filters.kind||item.kind===filters.kind)&&
      (!filters.host||item.hosts.includes(filters.host))&&
      (!filters.model||item.models.includes(filters.model))&&
      (!own(filters,'tag')||item.tags.includes(filters.tag))&&
      (!filters.uses||item.uses.includes(filters.uses))&&
      (!filters.usedBy||item.usedBy.includes(filters.usedBy))&&
      words.every(word=>searchText.get(item.id).includes(word))));
  }

  // Apply item, optional named preset and explicit edits in that order. Host
  // selection is a separate input, never a side effect of a subsequent patch.
  function design(id,options={}){
    const item=get(id);
    object(options,['host','preset','changes']);
    if(!item.editable)fail('NOT_EDITABLE','/id','This item is fixed in its host.');
    const preset=own(options,'preset')?get(options.preset,'/preset'):null;
    if(preset&&!item.presets.includes(preset.id))
      fail('INCOMPATIBLE_PRESET','/preset','Choose a preset for this item.',item.presets);
    const common=item.selectableHosts.filter(h=>!preset||preset.hosts.includes(h));
    if(own(options,'host'))allowed(options.host,item.selectableHosts,'host');
    const host=own(options,'host')?options.host:common.includes(item.defaultHost)?item.defaultHost:common[0];
    if(!common.includes(host))
      fail('INCOMPATIBLE_PRESET','/preset','The preset does not apply to this host.',item.presets);
    const e=engine(host);
    let spec=base(host);
    const input=own(options,'changes')?options.changes:{};
    object(input,null,'/values');
    for(const changes of [item.changesByHost?.[host]??item.changes,preset?.changes,input]){
      if(!changes)continue;
      if(own(changes,'scene.host')&&changes['scene.host']!==host)
        fail('INVALID_VALUE','/values/scene.host','Choose the host using the host option.',[host]);
      try{spec=e.patch(spec,changes);}
      catch(error){
        if(!error.issue||error instanceof I.InputError)throw error;
        const {code,path,message,allowed}=error.issue;
        fail(code,path,message,allowed);
      }
    }
    return e.canonical(spec);
  }
  return freeze({items,kinds,models,hostNames,search,get,base,design,link,
    legacy:doc('Original volume dial','../patterns/index.html'),InputError:I.InputError});
});
