'use strict';
// A separate model keeps existing single-gauge documents and render keys stable.
// Load on demand so the standalone instrument distribution still works.
const I=require('../library/station/engine.js');
const S=require('../library/station/runtime.js');
const worker='library/station/worker.py';
const R=require('./scene-renderer.cjs').createRenderer({
  I,S,pack:require('../library/station/previews.js'),worker,
  extraInputs:[worker,'library/station/host.json','library/station/panel.py','library/station/lamp.json',
    'library/station/lamp.py','library/station/materials.json','library/station/stock.py']
});
const E=require('./scene-export.cjs').createExporter({
  I,S,R,label:'station panel',filename:'station',recipeName:'Station finishes',
  format:'nocturne.station-package@1',describeAssembly:({instances})=>({instances}),
  extraCode:['library/station/catalog.json','library/station/schema.json','library/station/engine.js',
    'library/station/source.js','library/station/runtime.js','composer/station.cjs']
});
module.exports={I,S,R,E};
