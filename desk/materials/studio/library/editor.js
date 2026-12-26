/* Browser routing for two independent, versioned scene contracts. Never merge
 * their saved shapes. Only labels, inspector keys and view logic are shared. */
(function(root,factory){
  if(typeof module==='object'&&module.exports)module.exports=factory(
    require('./scenes/engine.js'),require('./station/engine.js'),require('./runtime.js'),require('./station/runtime.js'));
  else root.Explorer=factory(root.Instrument,root.Station,root.InstrumentStudio,root.StationStudio);
})(globalThis,(single,panel,singleStudio,panelStudio)=>{
  'use strict';
  const station=doc=>doc?.model===panel.catalog.model;
  const model=doc=>station(doc)?panel:single;
  const runtime=doc=>station(doc)?panelStudio:singleStudio;
  const gauge=doc=>station(doc)?panel.projectGauge(doc):doc;
  const axes={...panel.catalog.axes,...single.catalog.axes};
  axes['scene.host']={...axes['scene.host'],options:[
    ...single.catalog.axes['scene.host'].options,...panel.catalog.axes['scene.host'].options
  ]};
  axes['scene.view']=panel.catalog.axes['scene.view'];
  const keys=panel.keys;
  const lampKeys=keys.filter(k=>k.startsWith('lamp.'));
  const hostChanges=host=>(host==='station'?panel:single).hostChanges(host);
  const create=(changes={},locks)=>(changes['scene.host']==='station'?panel:single).create(changes,locks);
  const route=method=>(doc,...args)=>model(doc)[method](doc,...args);
  function fromHash(hash){
    try{return single.fromHash(hash)}
    catch(e){if(e.issue?.code!=='WRONG_MODEL')throw e}
    return panel.fromHash(hash);
  }
  function mount(doc,host,previousPanel){
    const changes=hostChanges(host);
    let next=doc;
    if(host==='station'&&!station(doc)){
      next=panel.fromInstrument(doc);
      if(previousPanel){
        // Reattach the lamp from this editing session. A locked inherited
        // finish must keep its previous effective value on remount.
        const old=panel.resolve(previousPanel);
        const overrides=Object.fromEntries(lampKeys.map(k=>[k,old.spec.values[k]]));
        const locked=old.spec.locks.filter(k=>lampKeys.includes(k));
        next=panel.create({...next.values,...overrides},[...next.locks,...locked]);
        const current=panel.resolve(next);
        for(const k of locked)if(old.values[k]!==current.values[k]){
          const message=axes[k].label+' is locked on the panel. Restore '+axes[axes[k].inherits].label.toLowerCase()+
            ' to '+old.values[k]+' before returning.';
          throw Object.assign(new Error(message),{issue:{code:'LOCKED',path:'/values/'+k,message}});
        }
      }
    }else if(host!=='station'&&station(doc))next=panel.toInstrument(doc,host);
    // When the host changes only unlocked framing follows the new mount.
    const edits=Object.entries(changes).filter(([k,v])=>next.values[k]!==v);
    return model(next).patch(next,Object.fromEntries(edits.filter(([k])=>k==='scene.host'||!next.locks.includes(k))));
  }
  function diff(a,b){
    if(a.model===b.model)return model(a).diff(a,b);
    // A pin can span different contracts. Missing lamp keys mean absent parts.
    const left=model(a).resolve(a),right=model(b).resolve(b);
    const delta=(x,y)=>keys.filter(k=>x[k]!==y[k]).map(path=>({path,before:x[path],after:y[path]}));
    return {values:delta(left.spec.values,right.spec.values),effective:delta(left.values,right.values),
      sources:delta(left.sources,right.sources),locks:keys.filter(k=>left.spec.locks.includes(k)!==right.spec.locks.includes(k))
        .map(path=>({path,locked:right.spec.locks.includes(path)}))};
  }
  const engine=Object.freeze({
    catalog:{...single.catalog,axes},keys,create,fromHash,hostChanges,mount,diff,parse:single.parse,
    canonical:route('canonical'),resolve:route('resolve'),patch:route('patch'),locks:route('locks'),
    samples:route('samples'),link:route('link'),matrixId:route('matrixId'),
    matrix:host=>(host==='station'?panel:single).matrix()
  });
  const call=method=>(doc,...args)=>runtime(doc)[method](doc,...args);
  // Entry links reproduce the same operations as Pin to compare and one edit.
  // Neither the pin nor a study name is part of the authored design.
  const studies=new Map([
    ['shared-alloy',['finish',{}, {'materials.alloy':'copper'}]],
    ['lamp-alloy',['signal',{'materials.alloy':'copper'},{'lamp.alloy':'nickel'}]],
    ['station-light',['light',{'environment.id':'parlour'},{'environment.id':'platform'}]]
  ]);
  function study(id){
    if(!studies.has(id))return null;
    const [tool,values,changes]=studies.get(id);
    const before=panel.create(values);
    return {tool,before,after:panel.patch(before,changes)};
  }
  function readDesign(data,base){
    const recipe=base&&data&&typeof data==='object'&&Object.hasOwn(data,'changes');
    return runtime(recipe?base:data).readDesign(data,base);
  }
  async function importFile(file,base){
    const {data,archive}=await singleStudio.parseFile(file);
    return readDesign(data,archive?undefined:base);
  }
  const studio=Object.freeze({
    online:singleStudio.online,widths:singleStudio.widths,readDesign,importFile,
    identity:call('identity'),bundled:call('bundled'),preview:call('preview'),launchURL:call('launchURL'),
    settings:(options,doc)=>runtime(doc).settings(options,doc),render:call('render'),exportPackage:call('exportPackage')
  });
  return Object.freeze({station,model,gauge,engine,studio,study});
});
