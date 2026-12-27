'use strict';
const {suite}=require('../trial/prints.cjs');
const chamber=suite({
  S:require('./stage.cjs'),render:require('./gouache.cjs').render,
  files:['../chamber/gouache.cjs','surfaces.cjs'],
  version:'nocturne.observatory@1',destination:'observatory',symbol:'StarGlassObservatory',
  profiles:{draft:{width:1344,samples:16},final:{width:2304,samples:48}},
  lampSources:['Reading lamp','Lamp return','Light on the table rim'],
  controls:require('./controls.cjs')
});
module.exports=chamber;
if(require.main===module)chamber.run(process.argv.slice(2)).catch(err=>{console.error(err);process.exitCode=1;});
