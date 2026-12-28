#!/usr/bin/env node
import {readFile} from 'node:fs/promises';
import {McpServer,ResourceTemplate} from '@modelcontextprotocol/server';
import {serveStdio} from '@modelcontextprotocol/server/stdio';
import {z} from 'zod/v4';
import C from './design.js';
import api from './operations.cjs';

const engines=api.models.map(api.engine);
const scenes=engines.slice(1);
const placement=api.placementModel&&api.engine(api.placementModel);
const room=api.room;
const model=z.literal([...api.models,...(placement?[placement.model]:[]),...(room?[room.model]:[])]);
const scalar=z.union([z.string(),z.number(),z.null()]);
const locks=z.array(z.string());
const values=z.record(z.string(),scalar);
const cabinetSpec=z.strictObject({model:z.literal(C.catalog.model),values,locks});
const record=z.record(z.string(),z.unknown());
const sceneSpecs=scenes.map(scene=>z.strictObject({
  model:z.literal(scene.catalog.model),values,locks,instances:z.array(record),
  materials:record,environment:record,camera:record,output:record,seed:z.int()
}));
const sourceSpec=scenes.length?z.discriminatedUnion('model',[cabinetSpec,...sceneSpecs]):cabinetSpec;
const instrument=placement&&z.discriminatedUnion('model',sceneSpecs);
const named=placement&&Object.fromEntries(Object.entries(placement.labels).map(([field,labels])=>[field,z.enum(Object.keys(labels))]));
const vector=z.array(z.number()).length(3);
const placedSpec=placement&&z.strictObject({
  model:z.literal(placement.model),design:instrument,...named,
  transform:z.strictObject({translationMm:vector,rotationDeg:vector,scale:z.number()})
});
const roomSpec=room&&z.strictObject({
  model:z.literal(room.model),scene:z.literal(room.schema.properties.scene.const),locks,
  mood:z.strictObject({time:z.enum(room.axes['mood.time'].options),lamp:z.enum(room.axes['mood.lamp'].options)})
});
const spec=((placement||room)?z.discriminatedUnion('model',[cabinetSpec,...sceneSpecs,placedSpec,roomSpec].filter(Boolean)):sourceSpec)
  .describe('A complete specification from new, patch, lock or validate.');

// Keep the editing fields discoverable in a single object. Where a path occurs
// in multiple catalogs, accept their union and check the selected model in
// the shared engine. The schema tool publishes the full per-model contract.
function fieldSchema(a,published) {
  let field,description=a.description;
  if(a.options)field=z.literal(a.options.map(o=>o.value));
  else if(a.type==='string')field=z.string();
  else {
    field=(a.type==='integer'?z.int():z.number()).min(a.min).max(a.max);
    if(Number.isInteger(a.step))field=field.multipleOf(a.step);
    else {
      // Avoid floating multipleOf in clients. Publish the exact stops once
      // via schema, and enforce them here without repeating them in each tool.
      description+=' Step '+a.step+' from '+a.min+'.';
      field=field.refine(value=>published.enum.includes(value));
    }
  }
  if(a.inherits) field=field.nullable();
  return field.describe(description);
}
const paths=[...new Set(engines.flatMap(e=>e.keys))];
const fields=z.strictObject(Object.fromEntries(paths.map(k=>{
  const distinct=new Map();
  for(const e of engines)if(e.keys.includes(k)) {
    const axis=e.catalog.axes[k];
    distinct.set(JSON.stringify(axis),fieldSchema(axis,e.schema.properties.values.properties[k]));
  }
  const choices=[...distinct.values()];
  return [k,(choices.length===1?choices[0]:z.union(choices)).optional()];
})));
const views=[...new Set(engines.flatMap(e=>e.catalog.axes['scene.view'].options.map(o=>o.value)))];
const widths=scenes.length?[96,720,900,1120,1200,1600,2320]:[720,900,1120,1600,2320];
const options=z.strictObject({
  quality:z.enum(['preview','final']).optional(),
  width:z.literal(placement?[...widths,1536]:widths).optional()
});
const library=z.strictObject({
  q:z.string().optional(),kind:z.string().optional(),host:z.string().optional(),
  model:z.string().optional(),tag:z.string().optional(),uses:z.string().optional(),usedBy:z.string().optional(),
  id:z.string().optional().describe('Use an exact library ID instead of the search fields.'),
  design:z.strictObject({
    host:z.string().optional(),preset:z.string().optional().describe('A library preset ID such as preset.ruby.'),
    changes:values.optional().describe('Flat edits to apply after the preset.')
  }).optional().describe('Include this object with id to create an editable specification.')
});
const parameters={
  model,library,spec,a:spec,b:spec,values:fields,changes:fields,locks,
  id:z.string(),name:z.string(),path:z.string(),component:z.string(),asset:z.string(),
  axes:z.union([z.array(z.string()),z.record(z.string(),z.array(scalar))]),options
};
if(placement){
  parameters.design=instrument.describe('Original instrument or Station design. Use with the placement model.');
  parameters.example=z.enum(['station','cuff']).describe('Choose one fitted example instead of supplying a design.');
  const placementFields=fields.extend({
    support:named.support.optional(),camera:named.camera.optional(),light:named.light.optional(),
    lateralMm:z.int().optional().describe('Horizontal position in millimetres. See catalog for the range on each support.')
  });
  parameters.values=parameters.changes=placementFields;
}
if(room){
  parameters.values=parameters.changes=parameters.values.extend(Object.fromEntries(
    Object.entries(room.axes).map(([field,axis])=>[field,z.enum(axis.options).describe(axis.description).optional()])));
}

const guide=api.concepts;
if(room?.inventory){
  const {limits}=room.inventory;
  const {groups,atelier,observatory}=room.inventory.index();
  const stages=[atelier,observatory].filter(Boolean);
  const editions=stages.map(s=>s.edition);
  const score=z.int().min(1).max(5);
  const text=z.string().min(1).max(limits.text);
  parameters.objects=z.strictObject({
    ...(stages.length?{
      edition:(editions.length===1?z.literal(editions[0]):z.enum(editions)).optional()
        .describe('Read a staged object table with provisional scores. Omit for the original room and its reviews.'),
      status:z.enum([...new Set(stages.flatMap(s=>s.statuses))]).optional().describe('Staged tables only. Filter by one exact status.')
    }:{}),
    id:z.string().optional().describe('Use without list filters for evidence, native part names and a link to this item.'),
    guide:z.enum(['recipe','index','section']).optional().describe('Request the building recipe, list investigation topics, or read one topic on demand. Requires id in the original register.'),
    section:text.optional().describe('Use with guide "section" and a topic ID from guide "index".'),
    ids:z.array(z.string()).min(1).max(limits.limit).optional(),
    q:text.optional().describe('Search IDs, names, roles and parts.'),
    part:text.optional().describe('Match the owner of one exact native part name in the selected room.'),
    ...(room.inventory.edition?{revisedPart:text.optional().describe('Match one exact native part name in the revised room.')} : {}),
    group:z.enum([...new Set([...groups,...stages.flatMap(s=>s.groups)])]).optional(),
    minImportance:score.optional(),maxDetail:score.optional().describe('Maximum verified detail in the original register or provisional detail for a staged room.'),
    underTarget:z.boolean().optional(),reviewed:z.boolean().optional().describe('Original register only. True selects accepted reviews.'),
    offset:z.int().min(0).optional(),limit:z.int().min(1).max(limits.limit).optional()
  }).describe('Read-only '+room.model+' object register. Set offset to nextOffset until null.');
}
if(guide) {
  const {limits,index}=guide;
  parameters.concepts=z.strictObject({
    task:z.string().min(1).max(limits.task).optional().describe('Start with a short English description of the desired effects or problems. Returns a combined brief, checks and related techniques.'),
    ids:z.array(z.string()).min(1).max(limits.limit).optional().describe('Combine exactly these distinct concept IDs in order, preserving the design constraints.'),
    id:z.string().optional().describe('Inspect one ID, including its worked examples, comparison, prompt and sources.'),
    q:z.string().min(1).max(limits.q).optional().describe('Search for a term, effect or field path. Ranked suggestions set suggested to true and list matched cues on each item.'),
    group:z.enum(Object.keys(index.groups)).optional(),
    collection:z.enum(Object.keys(index.collections)).optional(),
    limit:z.int().min(1).max(limits.limit).optional().describe('Maximum matches. Tasks default to four, browsing to all.'),
    host:z.string().optional().describe('Optional host for relevant controls. Choose cuff, control, station, cabinet (gauge) or cabinet-editor (original).'),
    spec:sourceSpec.optional().describe('Instead of host, use a saved design to identify current controls and direct and inherited lock constraints.')
  }).describe('Read-only Concepts library. Use alone, without model or library. Choose task, ids, id or q. Group, collection and limit filter browsing and task discovery.');
}

function registerConcepts(server) {
  const mimeType='application/json';
  const read=params=>url=>({contents:[{uri:url.href,mimeType,
    text:JSON.stringify(api.execute('catalog',{concepts:params}))}]});
  server.registerResource('design-concepts',guide.uri('index'),{
    title:'Design concepts by visual need',mimeType,
    description:'Browse techniques and IDs. Use catalog with concepts.task to combine them for a design brief.'
  },read({}));
  for(const {id,title,need} of guide.entries) {
    server.registerResource('concept-'+id,guide.uri(id),{title,description:need,mimeType},read({id}));
  }
  if(guide.hasPreviews) {
    const template=new ResourceTemplate(guide.comparisonURI('{id}'),{list:undefined});
    server.registerResource('concept-comparison',template,{
      title:'Concept comparison',mimeType:'image/webp',
      description:'Optional labelled A/B image. Use comparison.uri from a concept record. Panel A is above panel B.'
    },async (url,{id})=>{
      // Only a published ID can select a file. No caller-supplied path or URL.
      if(!guide.ids.includes(id)||url.href!==guide.comparisonURI(id))throw Error('Unknown concept comparison.');
      const file=new URL('../concepts/previews/'+id+'.webp',import.meta.url);
      const blob=await readFile(file,'base64');
      return {contents:[{uri:url.href,mimeType:'image/webp',blob}]};
    });
  }
}

const refused=Symbol('invalid tool arguments');
function inputSchema(name,params) {
  const shape={};
  for(const [key,required] of Object.entries(params)) {
    let schema=parameters[key];
    if(name==='export'&&key==='options')
      schema=options.extend({views:z.array(z.enum(views)).min(1).optional()});
    shape[key]=required?schema:schema.optional();
  }
  // Keep the SDK's strict Zod validation and published input schema. The SDK
  // normally flattens validation issues into text before the handler runs.
  // Carry failures to the handler as a marker a JSON client cannot supply.
  const schema=z.strictObject(shape)['~standard'];
  return {'~standard':{...schema,async validate(input){
    const result=await schema.validate(input);
    if(!result.issues?.length)return result;
    return {value:{[refused]:{input,issue:result.issues[0]}}};
  }}};
}
async function explainRefusal(name,{input,issue}) {
  const {spec,options}=input;
  const model=spec?.model;
  const job=name==='render'||name==='export';
  // Only fully formed envelopes for supported models could reach the job
  // queue. Ask its validation stage alone. Malformed envelopes and commands
  // unsupported by a room or placement are rejected by the dispatcher.
  const checkJob=job&&Object.hasOwn(input,'spec')&&
    Object.keys(input).every(k=>Object.hasOwn(api.methods[name].params,k))&&
    !(room&&model===room.model)&&!(placement&&model===placement.model&&name==='export');
  try {
    if(checkJob) {
      if(model!=null)api.engine(model);
      const {default:jobs}=await import('./jobs.cjs');
      jobs.prepare(name,spec,options);
    } else {
      // Status validates the same ID as cancel without changing the job.
      await api.execute(name==='cancel'?'status':name,input);
    }
  } catch(error) {
    if(error?.issue)return api.issue(error);
  }
  // If the SDK has a tighter constraint than the engine, still refuse it.
  const keys=[...issue.path,...(issue.keys||[]).slice(0,1)];
  const path=keys.map(key=>'/'+String(key).replace(/~/g,'~0').replace(/\//g,'~1')).join('');
  return {code:'INVALID_VALUE',path,message:issue.message,...(issue.values?{allowed:issue.values}:{})};
}
function response(data,isError=false) {
  return {content:[{type:'text',text:JSON.stringify(data)}],structuredContent:data,isError};
}

serveStdio(()=>{
  const server=new McpServer({name:'nocturne-cabinet',title:'Materials Explorer',version:'1.1.0'},{
    instructions:(guide?
      'For visual design briefs and critiques, proactively call catalog with {"concepts":{"task":"short English description of the desired effect"}} before choosing settings. Do this even if the user names no techniques. '+
      'Choose only relevant ideas. Browse concepts:{} for unfamiliar needs, inspect concepts:{id}, or refine a combination with concepts:{ids:[...]}. Add concepts.spec for an existing design or concepts.host for defaults. '+
      'Adapt the brief to the subject and constraints. Follow sequence and together, preserve locks, treat prompts as examples and use the visual checks. Read comparison.uri for an optional A/B image. For controls check testWith and describe. Leave guidanceOnly ideas conceptual. ':'')+
      (Object.hasOwn(api.methods.catalog.params,'library')?'Call catalog with library:{} to discover designs across models. ':'')+
      (room?'For the observatory use catalog with model '+room.model+'. Resolve or diff supplies the matching room frames. ':'')+
      'Use describe for model names, paths and IDs. Use the model parameter on new, describe, schema, catalog, references and recipe. Existing specs select their own model. Render and export return job IDs. Poll status for results.'
  });
  if(guide)registerConcepts(server);
  for(const [name,{description,params}] of Object.entries(api.methods)) {
    const readOnlyHint=!['render','export','cancel'].includes(name);
    server.registerTool(name,{
      ...(guide&&name==='catalog'?{title:'Discover design concepts, materials and controls'}:{}),
      description:description+(guide&&['new','patch'].includes(name)?
        ' For a visual brief, first use catalog with concepts.task to choose suitable techniques.':''),
      inputSchema:inputSchema(name,params),
      annotations:{readOnlyHint,destructiveHint:name==='cancel',openWorldHint:false}
    },async input=>{
      try {
        if(input[refused])return response({error:await explainRefusal(name,input[refused])},true);
        const result=await api.execute(name,input);
        if(name==='sweep') return response({specs:result});
        if(name==='references') return response({references:result});
        const reply=response(result);
        if(name==='catalog'&&input.concepts?.id&&result.comparison?.uri) {
          reply.content.push({type:'resource_link',name:'compare-'+result.id,title:result.title,
            description:result.comparison.labels.join(' / '),uri:result.comparison.uri,mimeType:'image/webp'});
        }
        return reply;
      } catch(error) {
        return response({error:api.issue(error)},true);
      }
    });
  }
  return server;
},{onerror:error=>process.stderr.write(error.message+'\n')});
process.stdin.once('end',api.shutdown);
process.stdin.once('close',api.shutdown);
