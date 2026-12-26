'use strict';
// Keep the five reviewed inputs readable in Git. Build their archive on demand.
const fs = require('node:fs');
const path = require('node:path');
const JSZip = require('jszip');
const output = path.resolve(__dirname, '../../../../output/nocturne');
const names = ['BRIEF.md', 'platform.json', 'platform.webp', 'window.json', 'window.webp'];

async function handoff() {
  const archive = new JSZip();
  for (const name of names) {
    const data = fs.readFileSync(path.join(output, 'scene-trial', name));
    archive.file(name, data, {date: new Date('2026-12-26T00:00:00Z'), createFolders: false});
  }
  return archive.generateAsync({type: 'nodebuffer', compression: 'STORE'});
}

if (require.main === module) {
  handoff().then(bytes => {
    const file = path.join(output, 'Station-3A-handoff.zip');
    fs.writeFileSync(file, bytes);
    console.log(file);
  }).catch(error => { console.error(error); process.exitCode = 1; });
}
module.exports = {handoff};
