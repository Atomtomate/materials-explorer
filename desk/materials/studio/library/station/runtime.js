/* Same Studio transport and image rules, with a separate station image index. */
(function(root){
  if(typeof module==='object'&&module.exports){
    module.exports=require('../runtime.js').forModel(require('./engine.js'),require('./previews.js'));
  }else root.StationStudio=root.InstrumentStudio.forModel(root.Station,root.StationPlates);
})(globalThis);
