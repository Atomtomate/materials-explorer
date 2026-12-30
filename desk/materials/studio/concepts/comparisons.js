/* Resolve the exact bundled scenes by their authored changes so rebaking the
 * plates never leaves hash-based filenames in this library. */
((factory) => {
  if (typeof module === 'object' && module.exports) {
    module.exports = factory(require('../composer/previews.js'), require('../library/previews.js'),
      require('../library/station/previews.js'), require('./library.js'));
  } else globalThis.ConceptComparisons = factory(CabinetPlates, InstrumentPlates, StationPlates, DesignConcepts);
})((cabinet, instrument, station, library) => {
  'use strict';
  function plate(pack, changes) {
    const keys = Object.keys(changes);
    const match = pack.plates.find(p => Object.keys(p.changes).length === keys.length &&
      keys.every(key => p.changes[key] === changes[key]));
    if (!match) throw Error('Missing concept preview for ' + JSON.stringify(changes));
    return (pack === cabinet ? '../' : '../library/') + match.file;
  }
  const cuff = changes => plate(instrument, {'scene.host': 'cuff', ...changes});
  const panel = environment => plate(station, {'scene.host': 'station', 'environment.id': environment});
  const map = '../catalog/library/';
  const bench = '../../../../output/nocturne/bench-study/';
  const pair = (subject, left, right, a, b) => ({subject, labels: [left, right], images: [a, b]});
  const sketch = (left, right) => ({labels: [left, right]});

  return {
    roughness: pair('Brass gauge on leather', 'Polished · 0.05', 'Matte · 0.95',
      cuff({'gauge.roughness': 0.05}), cuff({'gauge.roughness': 0.95})),
    pbr: pair('Wrist cuff', 'Brass', 'Nickel', cuff(), cuff({'gauge.alloy': 'nickel'})),
    textures: pair('Worn timber', 'Base color', 'Roughness', '../plates/timber3.webp', '../plates/timber3-rough.webp'),
    normals: pair('Knotted board', 'Base color', 'Normal GL',
      map + 'Wood098_2K-JPG_Color.jpg', map + 'Wood098_2K-JPG_NormalGL.jpg'),
    height: pair('Worn timber', 'Base color', 'Height', '../plates/timber3.webp', '../plates/timber3-height.webp'),
    wear: pair('Brass gauge on leather', 'Clean', 'Worn', cuff({'gauge.wear': 0}), cuff({'gauge.wear': 1})),
    lighting: pair('Music cabinet', 'Window', 'Lamp', plate(cabinet, {}), plate(cabinet, {'scene.lighting': 'lamp'})),
    shadows: pair('Wrist cuff', '5 mm source', '300 mm source', cuff({'light.sizeMm': 5}), cuff({'light.sizeMm': 300})),
    contact: pair('Drawer pull', 'Hanging', 'Lifted',
      '../reflections/seats/lamp-pull-set.webp', '../reflections/seats/lamp-pull-set-up.webp'),
    occlusion: sketch('Open light', 'Occlusion'),
    hdri: pair('Mirror, brass and gray spheres', 'Workshop', 'Pump house',
      '../reflections/views/workshop-balls.webp', '../reflections/views/pump-balls.webp'),
    specular: pair('Brass drawer pull', 'Studio', 'Light & dark cards',
      '../reflections/views/control-handle.webp', '../reflections/views/cards-handle.webp'),
    volume: pair('Station 3A', 'Parlour window', 'Steam platform', panel('parlour'), panel('platform')),
    camera: pair('Cuff on oak', 'High view', 'Low view', bench + 'high-left.png', bench + 'low-left.png'),
    shading: pair('Copper volume dial', 'Print', 'Physical',
      '../patterns/plates/print-copper-window-5.webp', '../patterns/plates/physical-copper-window-5.webp'),
    hierarchy: pair('Gauge control', 'Simple', 'Open movement',
      plate(instrument, {'scene.host': 'control', 'gauge.construction': 1}),
      plate(instrument, {'scene.host': 'control'})),
    scattering: sketch('Opaque', 'Scattering'),
    planar: sketch('Still water', 'Mirrored scene'),
    ssr: sketch('Source in frame', 'Source cropped'),
    noise: sketch('One scale', 'Layered noise'),
    terrain: sketch('Rolling hills', 'Ridged peaks'),
    foliage: sketch('Bare shore', 'Pine forest'),
    city: sketch('Empty quay', 'City blocks'),
    ocean: sketch('Calm', 'Wind & swell'),
    rays: sketch('Haze', 'Sun shafts'),
    ...Object.fromEntries(Object.entries(library.shelves).flatMap(([folder,[,studies]]) =>
      Object.entries(studies).map(([id,[,subject,left,right,a,b]]) =>
        [id,pair(subject,left,right,...[a,b].map(name => folder+'/plates/'+name+'.webp'))]))),
    vapor: sketch('Clear air', 'Low vapor'),
    particles: sketch('Still snow', 'Spray'),
    blur: sketch('Short exposure', 'Long exposure'),
    grade: sketch('Neutral', 'Warm highlights'),
    anamorphic: sketch('Round bokeh', 'Oval & flare')
  };
});
