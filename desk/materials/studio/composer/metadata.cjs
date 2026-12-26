'use strict';
// Rebuild the static JSON siblings of the browser and Node contract.
const fs = require('node:fs');
const path = require('node:path');
const cabinet = require('./design.js');

for (const name of ['schema','catalog']) {
  fs.writeFileSync(path.join(__dirname, name + '.json'), JSON.stringify(cabinet[name], null, 2) + '\n');
}
