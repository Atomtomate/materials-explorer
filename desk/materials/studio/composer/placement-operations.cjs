'use strict';
// Extra command behavior for a placement. Validation, links and rendering keep
// the same routes as the embedded design. Actual fitting lives in the shared JS.
const own=Object.hasOwn;
const controls=Object.freeze(['support','camera','light','lateralMm']);
const methods=Object.freeze(['catalog','describe','schema','new','validate','resolve','patch','lock','diff','link','render']);
const examples=Object.freeze(['station','cuff']);

module.exports=function placement(method,p,P,{engine,fail,run}){
  if(!methods.includes(method))
    fail('COMMAND','/method','Choose a supported placement command.',methods);
  switch(method){
    case 'catalog': {
      if(own(p,'library')||own(p,'concepts'))
        fail('ARGUMENTS','','Search other collections separately from placements.');
      const choices=own(p,'design')?P.list(p.design):P.list();
      return {model:P.model,examples,labels:P.labels,choices};
    }
    case 'describe': {
      if(own(p,'asset')||own(p,'component'))
        fail('ARGUMENTS','','Inspect components and materials on the original design.');
      if(own(p,'path')&&!controls.includes(p.path))
        fail('UNKNOWN_FIELD','/path','Unknown placement control.',controls);
      const choices=own(p,'path')?P.list().map(row=>({
        host:row.host,support:row.support,options:p.path==='support'?[row.support]:(row[p.path+'s']??row[p.path])
      })):P.list();
      return {model:P.model,methods,examples,paths:controls,choices};
    }
    case 'new': {
      if(own(p,'locks'))fail('ARGUMENTS','/locks','Set the locks on the source design.');
      if(own(p,'design')===own(p,'example'))fail('ARGUMENTS','','Supply exactly one of design or example.');
      if(own(p,'example')&&!examples.includes(p.example))
        fail('UNKNOWN_ID','/example','Choose a placement example.',examples);
      return P.create(own(p,'design')?p.design:P.example(p.example),p.values);
    }
    case 'patch':
      if(own(p,'model'))fail('ARGUMENTS','','Patch an existing placement using spec and changes.');
      return P.patch(p.spec,p.changes);
    case 'lock': {
      const spec=P.canonical(p.spec);
      return P.canonical({...spec,design:engine(spec.design.model).locks(spec.design,p.locks)});
    }
    case 'diff': {
      if(p.b?.model!==P.model)fail('WRONG_MODEL','/b/model','Use two placement records.',[P.model]);
      const a=P.resolve(p.a),b=P.resolve(p.b);
      if(a.host!==b.host)fail('WRONG_MODEL','/b/design','Compare placements of the same assembly.');
      const changes=controls.filter(k=>a[k]!==b[k]).map(path=>({path,before:a[path],after:b[path]}));
      return {placement:changes,design:engine(a.spec.design.model).diff(a.spec.design,b.spec.design)};
    }
    default:return run(p,P);
  }
};
