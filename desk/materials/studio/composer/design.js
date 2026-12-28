/* One pure, offline contract for the cabinet editor, command line and agent tools. */
(function (root, factory) {
  'use strict';
  if (typeof module === 'object' && module.exports) module.exports = factory(require('../patterns/engine.js'));
  else root.Cabinet = factory(root.Nocturne);
})(globalThis, (dial) => {
  'use strict';
  const {InputError, parse} = dial;
  const model = 'nocturne.cabinet@1';
  const own = (o,k) => Object.prototype.hasOwnProperty.call(o,k);
  function freeze(o) {
    if (o && typeof o === 'object' && !Object.isFrozen(o)) {
      Object.values(o).forEach(freeze);
      Object.freeze(o);
    }
    return o;
  }
  function fail(code,path,message,allowed) {
    throw new InputError(code,path,message,allowed);
  }
  function checkObject(obj,path) {
    if (!obj || typeof obj !== 'object' || Array.isArray(obj) ||
        ![null,Object.prototype].includes(Object.getPrototypeOf(obj)))
      fail('EXPECTED_OBJECT',path,'Expected a JSON object.');
  }
  function fields(obj,allowed,path,required=[]) {
    checkObject(obj,path);
    for(const k of Object.keys(obj).sort()) {
      if(!allowed.includes(k)) fail('UNKNOWN_FIELD',path+'/'+k,'Unknown field '+k+'.',allowed);
    }
    for(const k of required) {
      if(!own(obj,k)) fail('MISSING_FIELD',path+'/'+k,'Missing '+k+'.');
    }
  }

  // Check both assembly parents and inherited material values before publishing a model.
  function dependencyOrder(ids,parent,path) {
    const seen=new Set(), active=new Set(), sorted=[];
    function visit(id) {
      if(seen.has(id)) return;
      if(active.has(id)) fail('CYCLE',path+'/'+id,'Circular dependency on '+id+'.');
      active.add(id);
      const target=parent(id);
      if(target!=null) {
        if(!ids.includes(target)) fail('MISSING_DEPENDENCY',path+'/'+id,'Unknown dependency '+target+'.');
        visit(target);
      }
      active.delete(id);
      sorted.push(id);
      seen.add(id);
    }
    for(const id of ids) visit(id);
    return sorted;
  }

  const components = [
    ['scene', 'Cabinet', null, 'Lighting and framing for the complete music cabinet.'],
    ['frame', 'Frame', 'scene', 'Timber surround and supports.'],
    ['backing', 'Backing', 'frame', 'Leather panel behind the instruments.'],
    ['materials.hardware', 'Shared hardware', 'scene', 'Material defaults for both handles.'],
    ['handles.left', 'Left handle', 'backing', 'Left fitting, with independent finish and hinge angle.'],
    ['handles.right', 'Right handle', 'backing', 'Right fitting, with independent finish and hinge angle.'],
    ['plaque', 'Plaque', 'backing', 'Nameplate and its lettering.'],
    ['dial', 'Dial', 'backing', 'Central dial bezel and lettering.'],
    ['ornaments', 'Ornaments', 'backing', 'Decorative metalwork, enamel and stones.']
  ].map(([id,label,parent,description]) => ({id,label,parent,description}));

  const views = {
    cabinet:  {center:[600,360,0],    size:[1200,720]},
    dial:     {center:[600,432,15],   size:[850,510]},
    left:     {center:[233.5,108,14], size:[350,210]},
    right:    {center:[966.5,108,14], size:[350,210]},
    ornament: {center:[350,432,14],   size:[700,420]},
    plaque:   {center:[600,103,7],    size:[375,225]}
  };
  const maxLabelLength=18;
  const poses={closed:0,raised:35,open:80};
  const axes={};
  function axis(path, group, label, description, definition) {
    const component=path.slice(0,path.lastIndexOf('.'));
    axes[path]={component,group,label,description,...definition};
  }
  function choice(names) {
    const options=Object.entries(names).map(([value,label])=>({value,label}));
    return {type:'string',default:options[0].value,options};
  }
  function range(min,max,step,initial,unit) {
    return {type:step===1?'integer':'number',min,max,step,default:initial,...(unit?{unit}:{})};
  }

  axis('scene.lighting','Scene','Lighting','Light the whole assembly with a named rig.',
    choice({window:'Window',lamp:'Lamplight',rake:'Raking light',flat:'Flat light'}));
  axis('scene.yawDeg','Scene','Camera yaw','Rotate the view around the selected focus.',
    range(-24,24,1,0,'°'));
  axis('scene.view','Scene','View','Choose a fixed orthographic frame.',
    choice({cabinet:'Cabinet',dial:'Dial',left:'Left handle',right:'Right handle',ornament:'Ornament',plaque:'Plaque'}));
  axis('frame.wood','Surface','Wood','Change the timber grain and colour.',
    choice({table:'Worn tabletop',plain:'Honey board'}));
  axis('backing.hide','Surface','Leather','Colour the leather backing.',
    choice({forest:'Forest',oxblood:'Oxblood'}));
  axis('backing.roughness','Surface','Leather roughness','Higher values spread reflections across the hide.',
    range(.1,.95,.01,.58));

  const alloy=choice({brass:'Brass',copper:'Copper',nickel:'Nickel'});
  const wear=range(0,1,.01,.5);
  const roughness=range(.05,.95,.005,.225);
  const finishes=[
    ['alloy','Alloy','Choose the base metal.',alloy],
    ['wear','Wear','Move from clean metal through daily use to storage wear.',wear],
    ['roughness','Roughness','Higher values soften the reflections.',roughness]
  ];
  for(const [suffix,label,description,definition] of finishes) {
    axis('materials.hardware.'+suffix,'Surface',label,description+' Applies to both handles unless overridden.',definition);
  }
  for(const side of ['left','right']) {
    const id='handles.'+side;
    for(const [suffix,label,description,definition] of finishes) {
      axis(id+'.'+suffix,'Surface',label,description+' Use null to inherit from shared hardware.',
        {...definition,default:null,inherits:'materials.hardware.'+suffix});
    }
    axis(id+'.angleDeg','Response','Hinge angle','Set the handle opening angle.',
      range(poses.closed,poses.open,1,poses.closed,'°'));
  }
  for(const [suffix,label,description,definition] of finishes) {
    axis('plaque.'+suffix,'Surface',label,description,
      suffix==='roughness'?{...definition,default:.31}:definition);
  }
  function lettering(component,text) {
    axis(component+'.label','Presentation','Lettering','Set up to '+maxLabelLength+' characters or leave blank to hide.',
      {type:'string',default:text,maxLength:maxLabelLength});
  }
  lettering('plaque','Music');
  axis('dial.alloy','Surface','Bezel alloy','Choose the metal around the dial.',alloy);
  lettering('dial','Halden Row');
  axis('ornaments.alloy','Surface','Ornament alloy','Choose the metal of the decorative fittings.',alloy);
  axis('ornaments.enamel','Surface','Enamel','Colour the enamel on both wings.',
    choice({teal:'Teal',cobalt:'Cobalt',wine:'Wine'}));
  axis('ornaments.jewel','Surface','Jewel','Set the stone colour.',
    choice({ruby:'Ruby',sapphire:'Sapphire',amber:'Amber'}));
  axis('ornaments.relief','Object','Relief','Select the construction of the metalwork.',
    choice({raised:'Raised',pressed:'Pressed'}));

  const keys=freeze(Object.keys(axes));
  const order=dependencyOrder(keys,k=>axes[k].inherits,'/axes');
  const ids=components.map(c=>c.id);
  dependencyOrder(ids,id=>components.find(c=>c.id===id).parent,'/components');
  for(const k of keys) {
    if(!ids.includes(axes[k].component)) fail('MISSING_COMPONENT','/axes/'+k,'Unknown component.');
  }

  function options(axis) {
    return [...(axis.inherits?[null]:[]),...axis.options.map(o=>o.value)];
  }
  const singleLine=/^[^\u0000-\u001f\u007f-\u009f\u2028\u2029\ud800-\udfff]*$/u;
  function text(value,max) {
    return typeof value==='string' && value.length<=2*max && singleLine.test(value) && [...value].length<=max;
  }
  function checked(k,v,path='/values/'+k) {
    const a=axes[k];
    if(a.inherits && v===null) return null;
    if(a.options) {
      const allowed=options(a);
      if(!allowed.includes(v)) fail('INVALID_VALUE',path,'Invalid '+a.label.toLowerCase()+'.',allowed);
    } else if(a.type==='string') {
      if(!text(v,a.maxLength)) fail('INVALID_VALUE',path,'Expected one line of up to '+a.maxLength+' characters.');
    } else {
      // All cabinet dimensions and finish parameters use integer thousandths at most.
      const valid=Number.isFinite(v) && v>=a.min && v<=a.max &&
        Math.round(v*1000)/1000===v && Math.round((v-a.min)*1000)%Math.round(a.step*1000)===0;
      if(!valid) fail('INVALID_VALUE',path,'Expected '+a.min+' to '+a.max+' in steps of '+a.step+'.');
    }
    return v===0?0:v;
  }
  function paths(list,path) {
    if(!Array.isArray(list)) fail('EXPECTED_LIST',path,'Expected an array of field names.',keys);
    for(let i=0;i<list.length;i++) {
      if(!keys.includes(list[i])) fail('UNKNOWN_FIELD',path+'/'+i,'Unknown field.',keys);
      if(list.indexOf(list[i])!==i) fail('DUPLICATE_FIELD',path+'/'+i,'Field is listed twice.');
    }
    return keys.filter(k=>list.includes(k));
  }
  const top=['model','values','locks'];
  function canonical(doc) {
    fields(doc,top,'',top);
    if(doc.model!==model) fail('WRONG_MODEL','/model','Unsupported model or version.',[model]);
    fields(doc.values,keys,'/values',keys);
    const values=Object.fromEntries(keys.map(k=>[k,checked(k,doc.values[k])]));
    return freeze({model,values,locks:paths(doc.locks,'/locks')});
  }
  function create(values={},locks=[]) {
    fields(values,keys,'/values');
    const exact=Object.fromEntries(keys.map(k=>[k,own(values,k)?values[k]:axes[k].default]));
    return canonical({model,values:exact,locks});
  }
  function effective(spec) {
    const values={},sources={};
    for(const k of order) {
      const source=spec.values[k]===null?sources[axes[k].inherits]:k;
      sources[k]=source;
      values[k]=spec.values[source];
    }
    return {values,sources};
  }
  function resolve(doc) {
    const spec=canonical(doc),{values,sources}=effective(spec);
    const slope=[Math.tan(values['scene.yawDeg']*Math.PI/180),0];
    const camera={...views[values['scene.view']],slope};
    return freeze({spec,values,sources,camera});
  }

  function guard(base,key) {
    if(base.locks.includes(key)) fail('LOCKED','/values/'+key,axes[key].label+' is locked.');
  }
  function patch(doc,changes) {
    const base=canonical(doc);
    fields(changes,keys,'/values');
    for(const k of keys) if(own(changes,k)) guard(base,k);
    const next=canonical({...base,values:{...base.values,...changes}});
    // A lock preserves its effective value, even when the edit targets an ancestor.
    if(base.locks.some(k=>axes[k].inherits)) {
      const before=effective(base),after=effective(next);
      for(const k of base.locks) {
        if(before.values[k]!==after.values[k])
          fail('LOCKED','/values/'+k,k+' is locked and inherits from '+before.sources[k]+'.');
      }
    }
    return next;
  }
  function locks(doc,list) {
    return canonical({...canonical(doc),locks:list});
  }
  function diff(a,b) {
    const left=resolve(a),right=resolve(b);
    const values=(x,y)=>keys.filter(k=>x[k]!==y[k]).map(path=>({path,before:x[path],after:y[path]}));
    const delta=keys.filter(k=>left.spec.locks.includes(k)!==right.spec.locks.includes(k));
    return freeze({
      values:values(left.spec.values,right.spec.values),
      locks:delta.map(path=>({path,locked:right.spec.locks.includes(path)})),
      effective:values(left.values,right.values)
    });
  }
  function link(doc) {
    return 'index.html#spec='+encodeURIComponent(JSON.stringify(canonical(doc)));
  }
  function fromHash(hash) {
    if(typeof hash!=='string' || !hash.startsWith('#spec='))
      fail('INVALID_LINK','','Expected a specification link.');
    let raw;
    try {raw=decodeURIComponent(hash.slice(6));}
    catch {fail('INVALID_LINK','','Malformed specification link.');}
    return canonical(parse(raw));
  }

  const sweepLimit=64;
  function samples(doc,k) {
    const spec=canonical(doc);
    if(!keys.includes(k)) fail('UNKNOWN_FIELD','/vary','Unknown field.',keys);
    const a=axes[k];
    if(a.options) return freeze(options(a));
    const current=spec.values[k];
    if(a.type==='string') return freeze([...new Set([a.default,current])]);
    const origin=axes[a.inherits||k];
    const stops=new Set([a.min,origin.default,a.max]);
    if(k.endsWith('.angleDeg')) stops.add(poses.raised);
    if(a.inherits) stops.add(spec.values[a.inherits]);
    if(current!==null) stops.add(current);
    const sorted=[...stops].sort((x,y)=>x-y);
    return freeze(a.inherits?[null,...sorted]:sorted);
  }
  function sweep(doc,vary) {
    const base=canonical(doc),useSamples=Array.isArray(vary);
    if(!useSamples) fields(vary,keys,'/vary');
    const names=useSamples?paths(vary,'/vary'):keys.filter(k=>own(vary,k));
    if(!names.length) fail('EMPTY_SWEEP','/vary','Name at least one field.',keys);

    // Check bounds before expanding. Key order comes from the model. Value order
    // comes from the caller for explicit lists and from samples() otherwise.
    let count=1;
    const dimensions=names.map(k=>{
      guard(base,k);
      const path='/vary/'+k, list=useSamples?samples(base,k):vary[k];
      if(!Array.isArray(list)) fail('EXPECTED_LIST',path,'Expected an array of values.');
      if(!list.length) fail('EMPTY_SWEEP',path,'Name at least one value.');
      count*=list.length;
      if(count>sweepLimit) fail('SWEEP_LIMIT','/vary','Choose at most '+sweepLimit+' combinations.');
      const seen=new Set();
      for(let i=0;i<list.length;i++) {
        const value=checked(k,list[i],path+'/'+i);
        if(seen.has(value)) fail('DUPLICATE_VALUE',path+'/'+i,'Value is listed twice.');
        seen.add(value);
      }
      return [k,list];
    });
    let changes=[{}];
    for(const [k,list] of dimensions) {
      changes=changes.flatMap(change=>list.map(v=>({...change,[k]:v})));
    }
    return freeze(changes.map(change=>patch(base,change)));
  }

  function recipe(name,changes) {
    if(!text(name,64) || !name.trim()) fail('INVALID_NAME','/name','Use a name of 1 to 64 characters.');
    name=name.trim();
    const id=name.normalize('NFC').toLowerCase().replace(/[^\p{Letter}\p{Number}]+/gu,'-').replace(/^-|-$/g,'');
    if(!id) fail('INVALID_NAME','/name','Include at least one letter or number in the name.');
    fields(changes,keys,'/changes');
    const changed=keys.filter(k=>own(changes,k));
    if(!changed.length) fail('EMPTY_RECIPE','/changes','Specify at least one change.',keys);
    const entries=changed.map(k=>[k,checked(k,changes[k],'/changes/'+k)]);
    return freeze({model,id,name,changes:Object.fromEntries(entries)});
  }
  const recipes=[
    ...['Clean brass','Brass in use','Stored brass'].map((name,i)=>recipe(name,{
      'materials.hardware.alloy':'brass','materials.hardware.wear':i/2
    })),
    ...axes['scene.lighting'].options.map(o=>recipe(o.label,{'scene.lighting':o.value})),
    ...Object.entries(poses).map(([pose,angle])=>recipe('Handles '+pose,{
      'handles.left.angleDeg':angle,'handles.right.angleDeg':angle
    })),
    ...axes['frame.wood'].options.map(o=>recipe(o.label,{'frame.wood':o.value})),
    recipe('Copper lamplight',{
      'scene.lighting':'lamp','backing.hide':'oxblood','materials.hardware.alloy':'copper',
      'dial.alloy':'copper','plaque.alloy':'copper','ornaments.alloy':'copper',
      'ornaments.enamel':'wine','ornaments.jewel':'amber'
    }),
    recipe('Nickel and cobalt',{
      'scene.lighting':'window','frame.wood':'plain','materials.hardware.alloy':'nickel',
      'dial.alloy':'nickel','plaque.alloy':'nickel','ornaments.alloy':'nickel',
      'ornaments.enamel':'cobalt','ornaments.jewel':'sapphire','ornaments.relief':'pressed'
    })
  ];

  // Use the dial's numbering and titles so agents can group both libraries alike.
  const facetData={
    11:{fixed:'Nocturne music cabinet'},
    3:{paths:['scene.lighting']},
    12:{paths:['scene.view','scene.yawDeg']},
    2:{fixed:'Timber frame, leather backing, paired handles, dial, ornaments and plaque'},
    6:{fixed:'Rectangular cabinet and central circular dial'},
    4:{paths:['ornaments.relief']},
    1:{paths:keys.filter(k=>/\.(alloy|wood|hide|enamel|jewel)$/.test(k))},
    7:{fixed:'Worked metal and fitted leather'},
    10:{paths:keys.filter(k=>/\.(wear|roughness)$/.test(k))},
    5:{fixed:'Physical shading and orthographic camera'},
    9:{paths:['dial.label','plaque.label']},
    8:{paths:['handles.left.angleDeg','handles.right.angleDeg']},
    13:{unsupported:'No sound or haptic output.'}
  };
  const facets=dial.catalog.facets.map(({id,title,group})=>({id,title,group,...facetData[id]}));
  for(const facet of facets) for(const key of facet.paths||[]) axes[key].facet=facet.id;

  const assetChanges={
    table:{'frame.wood':'table'},
    plain:{'frame.wood':'plain'},
    skin:{'backing.hide':'forest','backing.roughness':.58},
    service:recipes.find(r=>r.id==='brass-in-use').changes
  };
  const catalog=freeze({model,axes,components,views,facets,recipes,assetChanges,sweepLimit});
  function fieldSchema(a) {
    const common={type:a.inherits?[a.type,'null']:a.type,title:a.label,description:a.description,default:a.default};
    if(a.options) return {...common,enum:options(a)};
    if(a.type==='string') return {...common,maxLength:a.maxLength,pattern:singleLine.source};
    const field={...common,minimum:a.min,maximum:a.max};
    if(Number.isInteger(a.step)) return {...field,multipleOf:a.step};
    // Decimal multipleOf rejects .58 in common validators. Use the same
    // thousandth grid as checked(), including null only for inherited fields.
    const stops=a.inherits?[null]:[];
    const last=Math.round(a.max*1000),step=Math.round(a.step*1000);
    for(let n=Math.round(a.min*1000);n<=last;n+=step) stops.push(n/1000);
    return {...field,$comment:'Step '+a.step+' from '+a.min+'.',enum:stops};
  }
  const schema=freeze({
    $schema:'https://json-schema.org/draft/2020-12/schema',title:'Nocturne music cabinet',
    type:'object',additionalProperties:false,required:top,
    properties:{
      model:{const:model},
      values:{type:'object',additionalProperties:false,required:keys,
        properties:Object.fromEntries(keys.map(k=>[k,fieldSchema(axes[k])]))},
      locks:{type:'array',uniqueItems:true,items:{type:'string',enum:keys}}
    }
  });

  return freeze({catalog,schema,keys,parse,canonical,create,patch,locks,resolve,samples,sweep,diff,
    recipe,link,fromHash,InputError});
});
