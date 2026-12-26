#!/usr/bin/env node
import {McpServer} from '@modelcontextprotocol/server';
import {serveStdio} from '@modelcontextprotocol/server/stdio';
import {z} from 'zod/v4';
import C from './design.js';
import api from './operations.cjs';

const engines=api.models.map(api.engine);
const scenes=engines.slice(1);
const model=z.literal(api.models);
const scalar=z.union([z.string(),z.number(),z.null()]);
const locks=z.array(z.string());
const values=z.record(z.string(),scalar);
const cabinetSpec=z.strictObject({model:z.literal(C.catalog.model),values,locks});
const record=z.record(z.string(),z.unknown());
const sceneSpecs=scenes.map(scene=>z.strictObject({
  model:z.literal(scene.catalog.model),values,locks,instances:z.array(record),
  materials:record,environment:record,camera:record,output:record,seed:z.int()
}));
const spec=(scenes.length?z.discriminatedUnion('model',[cabinetSpec,...sceneSpecs]):cabinetSpec)
  .describe('A complete specification from new, patch, lock or validate.');

// Keep the editing fields discoverable in a single object. Where a path occurs
// in multiple catalogs, accept their union and check the selected model in
// the shared engine. The schema tool publishes the full per-model contract.
function fieldSchema(a) {
  let field=a.options?z.literal(a.options.map(o=>o.value)):a.type==='string'?z.string():
    (a.type==='integer'?z.int():z.number()).min(a.min).max(a.max).multipleOf(a.step);
  if(a.inherits) field=field.nullable();
  return field.describe(a.description);
}
const paths=[...new Set(engines.flatMap(e=>e.keys))];
const fields=z.strictObject(Object.fromEntries(paths.map(k=>{
  const choices=engines.filter(e=>e.keys.includes(k)).map(e=>fieldSchema(e.catalog.axes[k]));
  return [k,(choices.length===1?choices[0]:z.union(choices)).optional()];
})));
const views=[...new Set(engines.flatMap(e=>e.catalog.axes['scene.view'].options.map(o=>o.value)))];
const widths=scenes.length?[96,720,900,1120,1200,1600,2320]:[720,900,1120,1600,2320];
const options=z.strictObject({
  quality:z.enum(['preview','final']).optional(),
  width:z.literal(widths).optional()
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

function inputSchema(name,params) {
  const shape={};
  for(const [key,required] of Object.entries(params)) {
    let schema=parameters[key];
    if(name==='export'&&key==='options')
      schema=options.extend({views:z.array(z.enum(views)).min(1).optional()});
    shape[key]=required?schema:schema.optional();
  }
  return z.strictObject(shape);
}
function response(data,isError=false) {
  return {content:[{type:'text',text:JSON.stringify(data)}],structuredContent:data,isError};
}

serveStdio(()=>{
  const server=new McpServer({name:'nocturne-cabinet',version:'1.0.0'},{
    instructions:(Object.hasOwn(api.methods.catalog.params,'library')?'Call catalog with library:{} to discover designs across models. ':'')+
      'Start with describe for model names, paths and IDs. Use the model parameter on new, describe, schema, catalog, references and recipe. Existing specs select their own model. Render and export return job IDs. Poll status for results.'
  });
  for(const [name,{description,params}] of Object.entries(api.methods)) {
    const readOnlyHint=!['render','export','cancel'].includes(name);
    server.registerTool(name,{
      description,inputSchema:inputSchema(name,params),
      annotations:{readOnlyHint,destructiveHint:name==='cancel',openWorldHint:false}
    },async input=>{
      try {
        const result=await api.execute(name,input);
        if(name==='sweep') return response({specs:result});
        if(name==='references') return response({references:result});
        return response(result);
      } catch(error) {
        return response({error:api.issue(error)},true);
      }
    });
  }
  return server;
});
process.stdin.once('end',api.shutdown);
process.stdin.once('close',api.shutdown);
