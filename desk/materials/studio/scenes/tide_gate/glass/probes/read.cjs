'use strict';
// Reuse Studio's uncompressed, 32-bit multilayer EXR reader.
const {read} = require('../../../trial/surfaces.cjs');
const [file, side, height=side] = process.argv.slice(2);
const exr = read(file,+side,+height);
for (const c of ['R','G','B']) {
  const values = exr['Linear.'+c];
  process.stdout.write(Buffer.from(values.buffer,values.byteOffset,values.byteLength));
}
