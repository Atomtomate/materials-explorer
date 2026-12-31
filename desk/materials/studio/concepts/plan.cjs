'use strict';
const {byId} = require('./library.js');
const {suggest} = require('./matcher.js');

// These are interactions between techniques, independent of any host or sample.
// Keep alternatives explicit rather than recommending every effect in a stack.
const interactions = [
  ['extinction','airlight','Measure the direct beam first. A dark patch beside it shows how much light the medium sends towards the eye.'],
  ['extinction','absorption','Count absorption only once in the extinction coefficient. Use a single distance unit across the sample.'],
  ['airlight','phase','Hold density, camera and light fixed. Compare scattering directions before changing the depth of the haze.'],
  ['volume','airlight','Compare the same lit markers in clear air and in mist. Do not combine a haze overlay with the same physical veil.'],
  ['volume','condensation','Separate a small droplet plume from the room fog. Keep clear space above the rim before the first visible curl.'],
  ['vapor','condensation','Design the droplet distribution first. A change to ray sampling should preserve the distribution.'],
  ['clouds','phase','Hold the cloud field and bounce limit fixed when testing a different phase function.'],
  ['dust','particles','Reserve explicit particles for visible specks. Reduce the unresolved load if these particles also account for the haze.'],
  ['dust','airlight','Lock the fine haze. Add the larger flecks only once, then compare them with a different sampling seed.'],
  ['absorption','transmission','Measure bulk tint with an index-matched boundary first. Restore both faces and check refracted path length.'],
  ['frost','absorption','Compare against clear faces at the same absorption. A blurred edge alone cannot establish extra absorption.'],
  ['frost','roughness','Hold the gap behind the pane fixed. Apply roughness to the transmitting boundary and check the smallest distinct lines.'],
  ['water','absorption','Convert the measured absorption to the scene distance unit before judging a long water path.'],
  ['ocean','water','Use a calm surface to establish the water path. Restore the moving waves before judging focused light.'],
  ['emission','bloom','Meter the illuminated card before spreading bright pixels. Use the same exposure for both prints.'],
  ['emission','lighting','Check the contribution of the emitting surface with the helper lights fixed. Avoid counting its light twice.'],
  ['emission','fluorescence','Link the added response to the exciting light. Keep an ordinary reflection control in view.'],
  ['fluorescence','afterglow','Hold the weak viewing light steady and remove the excitation. Compare the immediate change with the later fade.'],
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
  ['base','figure','Settle the base first. A body that lacks folds and worn cloth stays weak after every finishing step.'],
  ['base','hair','Judge the bare model before adding hair. Good strands draw attention to a weak face.'],
  ['figure','camera','Fix the crop first. The size of the face in the final image decides which model is good enough.'],
  ['figure','garment','Pose the body before the last clothing check. A fit that is clean in the rest pose can fail at the hip or knee.'],
  ['figure','hair','Match the detail of the hair to the skin. Fine strands around a smooth face draw attention to the face.'],
  ['figure','scattering','Set the depth of light in skin in millimetres. It shows most on ears and other thin parts lit from behind.'],
  ['figure','contact','Rest the lowest sole on the ground and check its shadow. A figure that floats by a centimetre looks pasted in.'],
  ['figure','gaze','Aim the head and both eyes at something in the scene before adding their highlights.'],
  ['hair','lighting','Put one light behind the head to show the strands, and keep a softer one in front for the face.'],
  ['gaze','specular','Place the light so its reflection sits near the top of the iris and leaves the pupil clear.'],
  ['animal','fur','Judge the bare model first. A coat softens an outline but cannot repair a head or a leg.'],
  ['animal','contact','Set each foot, or the lowest side of a lying animal, on the ground before judging the surface.'],
  ['fur','lighting','Check the direction of the coat under a low side light. A front light hides it.'],
  ['shading','hierarchy','Simplify the secondary forms first and compare the primary reading in both treatments.']
];

// Keep the shortlist in rank or caller order. Sequence the directions by
// dependency, e.g. orient the light before tuning the width of a highlight.
const order = [
  'hierarchy','camera','shading','terrain','noise','city','foliage','ocean',
  'base','figure','animal','garment',
  'pbr','textures','height','normals','wear','hdri','lighting','contact',
  'shadows','occlusion','planar','ssr','specular','roughness','scattering','hair','fur','gaze',
  'absorption','transmission','frost','water','emission','fluorescence','afterglow',
  'clouds','extinction','volume','airlight','phase','vapor','condensation','rays','dust',
  'particles','blur','anamorphic','bloom','grade'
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
