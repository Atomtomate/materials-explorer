// Node loads the same five definitions packed for offline browsers by compile.js.
'use strict';
module.exports = {
  dimensions: require('../dimensions/catalog.json'),
  scene: require('./hosts.json'),
  component: require('../components/gauge.json'),
  materials: require('../materials/manifest.json'),
  environments: require('../environments/manifest.json')
};
