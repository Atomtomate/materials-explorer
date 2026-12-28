'use strict';
// The gauge supplies the common stock, rig, component, axes and kinematics.
// Station checks options and numbers locally using the shared ranges and steps.
// It delegates caption validation and resolution of shared values to the gauge.
module.exports={
  dimensions:require('./catalog.json'),
  host:require('./host.json'),
  lamp:require('./lamp.json'),
  materials:require('./materials.json')
};
