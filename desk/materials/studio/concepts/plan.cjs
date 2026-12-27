'use strict';
const {byId} = require('./library.js');
const {suggest} = require('./matcher.js');

// These are interactions between techniques, independent of any host or sample.
// Keep alternatives explicit rather than recommending every effect in a stack.
const interactions = [
  ['pbr','roughness','Check whether the surface is bare metal or coated before adjusting the spread of reflected light. Compare finishes under one fixed rig.'],
  ['roughness','specular','Move the brightest reflection off the focal detail first. Then tune its width with roughness.'],
  ['roughness','lighting','Compare finishes under the same light before moving the light to test the result.'],
  ['roughness','shadows','A larger light broadens highlights as well as shadows. Set its size before judging surface roughness.'],
  ['roughness','wear','Use the wear mask to localize changes in roughness. Preserve the untouched finish elsewhere.'],
  ['pbr','wear','Distinguish polished bare metal from deposits and exposed coating layers.'],
  ['textures','normals','Use the same mapping for color and normal data, and reorient the normals if you turn the grain.'],
  ['textures','lighting','Rotate a grazing light across the grain. Highlights should move with the light while the base color detail stays in place.'],
  ['normals','lighting','Check the same relief under opposite light directions. If dents look raised, inspect the normal orientation before adding contrast.'],
  ['textures','noise','Vary the repeating pattern consistently across color and surface maps so the same knot, scratch or seam lines up.'],
  ['normals','height','Reserve height for larger relief and normals for finer slopes. Avoid counting the same relief twice.'],
  ['contact','shadows','Keep the contact seam tight while softening the shadow farther from the support.'],
  ['contact','occlusion','Check the fit with the direct shadow first. Use occlusion only for the missing indirect darkening.'],
  ['lighting','grade','Get a readable neutral exposure first, then grade the image without hiding that separation.'],
  ['lighting','volume','Set the light direction in clear air. Raise density gradually to separate the depth layers.'],
  ['lighting','contact','Set the direction of the main light and check the cast shadow against the contact point. A darker seam cannot fix a misplaced shadow.'],
  ['camera','hierarchy','Check the primary reading at the final crop and scale. Leave enough surrounding structure to identify its place.'],
  ['camera','height','Render the same edge at three closer distances. If it should change the outline or cast a shadow, check that the model carries the relief.'],
  ['camera','roughness','Follow the same reflected light from the whole object into a close-up. Check its width across polished and protected areas.'],
  ['camera','contact','Trace a joint from the full assembly to the contact point. Look for an underside and a shadow that narrows as the gap closes.'],
  ['camera','wear','At close range, trace fine marks back to a tool or a contact point. Return to the full view to check that the wear leaves the main shape clear.'],
  ['specular','hierarchy','Check the reading at final size under a second light so an attractive highlight cannot hide it.'],
  ['hdri','specular','Rotate the environment to place a bright band along the contour, then check it from another view.'],
  ['planar','ssr','Choose a planar pass for a dominant flat mirror or screen-space reflections for nearby detail. If combined, blend coverage to avoid duplicate reflections.'],
  ['planar','ocean','Use a plane for the broad reflection only while the surface stays nearly flat. Strong swells need a different reflection model.'],
  ['terrain','foliage','Use the terrain’s slope and elevation to locate clearings and change vegetation density.'],
  ['noise','terrain','Preserve the route and main silhouette when adding higher-frequency elevation detail.'],
  ['volume','rays','Use openings in the existing light path to produce shafts in the same medium. Avoid adding a second layer of haze.'],
  ['volume','hierarchy','Keep a low-density corridor in front of the primary reading. Judge it at the intended display size.'],
  ['clouds','rays','Align the bright shafts with gaps in the cloud layer and one shared sun direction.'],
  ['particles','blur','Derive streaks from particle velocity and exposure. Keep the point of emission recognizable.'],
  ['shading','hierarchy','Simplify the secondary forms first and compare the primary reading in both treatments.']
];

// Keep the shortlist in rank or caller order. Sequence the directions by
// dependency, e.g. orient the light before tuning the width of a highlight.
const order = [
  'hierarchy','camera','shading','terrain','noise','city','foliage','ocean',
  'pbr','textures','height','normals','wear','hdri','lighting','contact',
  'shadows','occlusion','planar','ssr','specular','roughness','scattering',
  'clouds','volume','vapor','rays','particles','blur','anamorphic','grade'
];

function combine(items, excluded = new Set()) {
  const ids = new Set(items.map(item => item.id));
  const fixed = new Set(items.filter(item => item.guidanceOnly === 'protected').map(item => item.id));
  const together = interactions.filter(([a,b]) => ids.has(a) && ids.has(b) && !fixed.has(a) && !fixed.has(b))
    .map(([a,b,advice]) => ({ids:[a,b], advice}));
  const next = new Map();
  const selected = items.map(item => byId.get(item.id));
  for (const c of selected) {
    for (const id of c.related) {
      if (ids.has(id) || excluded.has(id)) continue;
      if (!next.has(id)) {
        const {title,need} = byId.get(id);
        next.set(id, {id,title,need,via:[]});
      }
      next.get(id).via.push(c.id);
    }
  }
  const steps = selected.sort((a,b) => order.indexOf(a.id) - order.indexOf(b.id));
  return {
    sequence: steps.map(c => c.id),
    brief: steps.map(c => fixed.has(c.id)
      ? 'Keep the controls for “' + c.title + '” fixed. ' + c.verify
      : c.apply).join(' '),
    together,
    related: [...next.values()].sort((a,b) => b.via.length - a.via.length).slice(0, 4)
  };
}

module.exports = {suggest, combine, interactions, order};
