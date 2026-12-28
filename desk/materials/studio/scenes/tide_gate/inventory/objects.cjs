// The same frozen register as the file:// inspector. No native renderer or server.
'use strict';
require('./data.js');
require('./joint/data.js');
require('./fitted/data.js');
const {reviews}=globalThis.TideInventory;
function catalog(options={}) {
  if(!options || typeof options!=='object' || Array.isArray(options)) throw Error('Use an object query');
  const {id, part, q='', group, minImportance=1, maxDetail=5, underTarget,edition='original',
         study, offset=0, limit=20} = options;
  const builds={original:globalThis.TideInventory,joint:globalThis.TideJoint,fitted:globalThis.TideFitted};
  if(typeof edition!=='string'||!Object.hasOwn(builds,edition)) throw Error('Choose original, joint or fitted');
  const {objects, parts}=builds[edition];
  const byID=new Map(objects.map(o=>[o.ID,o]));
  const allowed = ['edition','id','part','q','group','minImportance','maxDetail','underTarget','study','offset','limit'];
  if (Object.keys(options).some(k=>!allowed.includes(k)))
    throw Error('Use an object query with '+allowed.join(', '));
  if (![minImportance,maxDetail].every(x=>Number.isInteger(x)&&x>=1&&x<=5) ||
      !Number.isInteger(limit)||limit<1||limit>50 || !Number.isInteger(offset)||offset<0 ||
      typeof q!=='string' || [study,underTarget].some(b=>b!==undefined&&typeof b!=='boolean'))
    throw Error('Check ranges or filter types');
  if (part!==undefined || id!==undefined) {
    if (part!==undefined && id!==undefined) throw Error('Use one of part and id');
    const native=part===undefined ? null : parts.find(p=>p['Blender name']===part);
    const o=byID.get(native?.ID||id);
    if (!o) throw Error('Unknown object ID or exact Blender name');
    const root=byID.get(o['Shared with'])||o;
    const review=reviews.items[o.ID];
    const ref=Object.values(globalThis.TideInventory.sources).find(ref=>ref.items.includes(o.ID));
    const query=new URLSearchParams({item:o.ID,edition});
    if(native) query.set('part',part);
    return {edition,entry:o, parts:parts.filter(p=>p.ID===root.ID), sharedWith:o['Shared with']||null,
      inspect:'index.html#'+query, evidence:'../'+o.Evidence, review:review||null,
      reference:ref?{...ref,open:'index.html#'+query+'&view=source'}:null,
      measurement:globalThis.TideInventory.sections[o.ID]||null,
      comparison:review ? reviews.studies[review.study] : null, recipe:'AGENT-GUIDE.md',
      investigation:review ? 'INVESTIGATION.md#'+review.study : null};
  }
  const matches=objects.filter(o=>{
    if(group&&o.Group!==group || +o.Importance<minImportance || +o['Verified detail']>maxDetail ||
      (underTarget!==undefined&&underTarget!==(Number(o['Verified detail'])<Number(o.Target))) ||
      (study!==undefined&&study!==!!reviews.items[o.ID])) return false;
    const text=[...Object.values(o), ...parts.filter(p=>p.ID===(o['Shared with']||o.ID))
      .map(p=>p['Blender name']+' '+p.Materials)].join(' ').toLowerCase();
    return q.toLowerCase().trim().split(/\s+/).every(word=>text.includes(word));
  });
  return {edition,total:matches.length, offset, nextOffset:offset+limit<matches.length?offset+limit:null,
    items:matches.slice(offset,offset+limit).map(o=>({id:o.ID, name:o.Object, group:o.Group,
      importance:+o.Importance, detail:+o['Verified detail'], draftDetail:+o['Draft detail /5']||null, target:+o.Target,
      review:o.Review, inspect:'index.html#item='+o.ID+'&edition='+edition}))};
}
module.exports={catalog};
if (require.main===module) {
  try {
    const raw=process.argv[2]==='-'?require('node:fs').readFileSync(0,'utf8'):process.argv[2]||'{}';
    console.log(JSON.stringify(catalog(JSON.parse(raw)),null,2));
  } catch(e) { console.error(e.message);process.exitCode=1; }
}
