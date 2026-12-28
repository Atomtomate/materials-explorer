'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const {spawnSync} = require('node:child_process');

test('checkpoint prerequisites cannot vanish through capitalization or a misplaced note', t => {
  const root = path.resolve(__dirname, '../../workstreams');
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'explorer-cards-'));
  t.after(() => fs.rmSync(temp, {recursive:true, force:true}));
  for (const file of ['status.cjs','MATERIALS.md','COMPONENTS.md','DIMENSIONS.md','SCENES.md','INTEGRATION.md']) {
    fs.copyFileSync(path.join(root,file),path.join(temp,file));
  }
  const run = () => spawnSync(process.execPath,['status.cjs','--json'],{cwd:temp,encoding:'utf8'});
  const check = run();
  assert.equal(check.status,0,check.stderr);
  const gates = path.join(temp,'INTEGRATION.md');
  const write = body => fs.writeFileSync(gates,'## Checkpoints\n'+body+'\n');
  write('- [ ] I0 Check the scene. Needs S0.\n\n## Evidence\nProof attached.');
  assert.deepEqual(JSON.parse(run().stdout).integration.gates[0].needs,['S0']);
  for (const typo of ['needs S0.', 'NEEDS S0.', 'Needs S0']) {
    write('- [ ] I0 Check the scene. '+typo);
    assert.match(run().stderr,/invalid Needs list for I0/);
  }
  write('- [ ] I0 Check the scene. Needs S0.\nProof attached.');
  assert.match(run().stderr,/invalid task/);
});
