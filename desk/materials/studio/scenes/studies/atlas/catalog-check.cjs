'use strict';
// Run from Studio. No knowledge of the atlas should be needed to start a search.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const {test} = require('node:test');
const {execute} = require('../../../composer/operations.cjs');
const studio = path.resolve(__dirname,'../../..');
const compare = [
  ['paper', 'finish'], ['How do I make stationery look realistic?', 'finish'],
  ['Overlapping sheets of paper', 'lift'], ['A curled page', 'lift'],
  ['Light through thin paper', 'scattering'], ['backlit paper','scattering'],
  ['torn paper fibers', 'fibres'], ['The paper edge looks too sharp', 'fibres'],
  ['leather','leather'], ['The leather grain on the strap looks like scales', 'leather'],
  ['attachments','attachment'], ['How do I attach leather to a panel?', 'attachment'],
  ['The upholstery has an abrupt seam at the corner', 'attachment']
];
test('search and task lead to native pictures and a retrievable section without naming the object', () => {
  for (const [phrase, id] of compare) for (const key of ['task','q']) {
    const plan = execute('catalog',{concepts:{[key]:phrase}});
    const check = plan.checks?.find(c=>c.comparison?.id===id);
    assert.ok(check?.evidence,phrase+' / '+key);
    assert.ok(check.methods.includes(plan.items[0].id),phrase);
    const [page,hash] = check.href.split('#');
    assert.ok(fs.readFileSync(path.join(studio,page),'utf8').includes('id="'+hash+'"'),check.href);
    const {images,labels} = check.comparison;
    assert.equal(new Set(labels).size,2);
    assert.equal(new Set(images).size,2);
    for(const image of images) assert.ok(fs.statSync(path.join(studio,image)).isFile());
    const report = execute('catalog',check.evidence);
    assert.ok(report.available && report.text.length>200,phrase);
    assert.ok(report.text.includes('.webp'),phrase);
  }
});
test('a joint, its finish and the paper can be requested together or held fixed', () => {
  for(const key of ['task','q']) {
    const ids = (phrase,filters) => (execute('catalog',{concepts:{[key]:phrase,...filters}})
      .checks||[]).map(c=>c.comparison?.id).filter(Boolean).sort();
    assert.deepEqual(ids('paper, leather and attachments'),['attachment','finish','leather']);
    assert.deepEqual(ids('leather attachment',{limit:1}),['attachment']);
    assert.deepEqual(ids('leather attachment',{group:'surface'}),['leather']);
    assert.deepEqual(ids('leather attachment',{group:'world'}),[]);
    assert.deepEqual(ids('Keep the leather fixed. Change the paper only.'),['finish']);
    assert.deepEqual(ids('Keep the paper unchanged. Make the leather feel real.'),['leather']);
    for (const phrase of ['The lamp is switched on but the paper stays dark.',
        'Scattering light through fog above paper sheets', 'Check the email attachments.',
        'The brass handle attachment is floating.', 'A research paper on astronomy',
        'Leaves are falling off the trees.','Keep the leather fixed. Move the camera.'])
      assert.deepEqual(ids(phrase),[],phrase);
  }
});

test('a fresh MCP client follows the evidence from an unqualified term', async t => {
  const local = require('node:module').createRequire(require.resolve('../../../composer/package.json'));
  const {Client} = local('@modelcontextprotocol/client');
  const {StdioClientTransport} = local('@modelcontextprotocol/client/stdio');
  const client = new Client({name:'material-study-check',version:'1.0.0'});
  t.after(() => client.close());
  await client.connect(new StdioClientTransport({command:process.execPath,args:[local.resolve('./mcp.mjs')]}));
  async function catalog(params) {
    const reply = await client.callTool({name:'catalog',arguments:params});
    assert.ok(!reply.isError);
    assert.deepEqual(reply.structuredContent,execute('catalog',params));
    return reply.structuredContent;
  }
  for(const task of ['paper','leather','attachments']) {
    const result = await catalog({concepts:{task}});
    const link = result.checks.find(c=>c.evidence);
    const notes = await catalog(link.evidence);
    assert.ok(notes.available && notes.text.includes('.webp'));
    console.log(task,'→',link.title,'→',notes.title);
  }
});
