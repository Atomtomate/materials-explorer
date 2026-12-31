/* One vocabulary for the offline viewer, the gallery and Node callers. */
(() => {
  'use strict';
  const groups = {
    surface: 'Give surfaces detail',
    light: 'Shape light and shadow',
    reflection: 'Control reflections',
    world: 'Build a landscape',
    air: 'Show air and motion',
    medium: 'Pass light through matter',
    camera: 'Direct the eye',
    living: 'Bring in people and animals'
  };

  // IDs follow the creators’ caption order. Different wording can name the same technique.
  const sources = {
    rally: {
      title: 'Snow rally', author: '@holcdenis', url: 'https://www.instagram.com/reel/DhbFapateJF/',
      terms: {
        noise: 'Procedural noise', normals: 'Normal maps', roughness: 'Roughness',
        occlusion: 'Ambient occlusion', hdri: 'HDRI sky', shadows: 'Soft shadows',
        planar: 'Planar reflection', scattering: 'Subsurface scattering', particles: 'Particles',
        volume: 'Volumetric light', blur: 'Motion blur', grade: 'Color grade'
      }
    },
    jet: {
      title: 'Jet flight', author: '@twentyai.xyz', url: 'https://www.instagram.com/reel/DhZoMfENj_c/',
      terms: {
        pbr: 'PBR materials', terrain: 'Ridged fractal terrain', foliage: 'Procedural foliage',
        particles: 'Particle simulation', city: 'Procedural city', ssr: 'Screen-space reflections',
        ocean: 'Ocean wave spectrum', vapor: 'Ray-marched vapor', clouds: 'Volumetric clouds',
        rays: 'God rays', anamorphic: 'Anamorphic lens'
      }
    }
  };

  const examples = {
    cabinet: { title: 'Music cabinet', concepts: ['lighting', 'specular', 'contact'] },
    cuff: { title: 'Wrist cuff', concepts: ['pbr', 'roughness', 'wear'] },
    dial: { title: 'Volume dial', concepts: ['shading', 'hierarchy', 'specular'] }
  };

  const concepts = [
    {
      id: 'roughness', title: 'Roughness', group: 'surface', aliases: 'gloss shiny matte too polished dull',
      need: 'Soften a sharp glint',
      cues: ['too shiny', 'too glossy', 'glossy', 'shiny', 'mirror finish', 'satin', 'dull', 'matte', 'polished', 'shine', 'harsh highlights', 'reflective', 'gloss', 'mirror smooth', 'glossy finish', 'muted reflections', 'glaze', 'satin finish', 'sheen'],
      apply: 'Adjust reflection width with roughness, holding the material and light fixed. Use local overrides to separate polished and satin parts.',
      verify: 'Does the highlight spread or tighten without recoloring the surface or changing adjacent parts?',
      description: 'A tight glint makes brass look polished. Rougher brass spreads that light over a wider area.',
      prompt: 'Vary only the roughness of the brass gauge housing from polished to satin. Keep the light, wear and buckles fixed.',
      check: 'Watch the bright arc around the dial spread out. The two buckles should stay sharp.',
      related: ['pbr', 'textures', 'shadows', 'specular'],
      study: ['Edit gauge roughness', '../library/index.html?tool=finish&field=gauge.roughness']
    },
    {
      id: 'pbr', title: 'PBR materials', group: 'surface', aliases: 'physically based rendering metallic metalness alloy plastic',
      need: 'Make metal read as metal',
      cues: ['plastic', 'plasticky', 'fake metal', 'realistic materials', 'metal', 'metallic', 'physically based', 'alloy', 'brass', 'copper', 'nickel', 'chrome', 'pbr', 'metalness', 'feels real', 'look real', 'feel real', 'realism', 'photorealistic', 'believable materials', 'ceramic', 'steel', 'iron', 'gold', 'silver'],
      apply: 'Choose the material family and its response to light before tuning the finish. Separate exposed metal from paint, oxide and other coatings.',
      verify: 'Under a second light, can you still distinguish metal from the surrounding nonmetal surfaces?',
      description: 'Physically based rendering describes how a surface responds to light. Bare metal tints its reflections, while leather gets much of its color from scattered light.',
      prompt: 'Use PBR materials for the gauge. Swap the brass case for nickel, keeping the leather, roughness, lighting and brass buckles unchanged.',
      check: 'Compare the color of the case with the buckles. The nickel loses the warm tint while the buckles keep it.',
      related: ['roughness', 'textures', 'specular', 'shading'],
      study: ['Compare shared alloys', '../library/index.html?study=shared-alloy']
    },
    {
      id: 'textures', title: 'Texture maps', group: 'surface', aliases: 'albedo base colour color UV grain wood channels packed maps',
      need: 'Line up grain and gloss',
      cues: ['texture', 'grain', 'timber', 'wood', 'wooden', 'leather', 'map channels', 'textured', 'albedo', 'uvs', 'surface maps', 'base color', 'base colour', 'uv', 'material maps', 'tactile', 'fabric', 'weave', 'embroidery', 'textile'],
      apply: 'Align the scale, crop and orientation of the surface maps. Read base color as color data and physical property maps as linear data.',
      verify: 'Do scratches and grain line up across channels, with no baked highlight that stays put under a moving light?',
      description: 'Several images can describe the same patch of timber. One supplies its color, another tells the shader where a reflection should break up.',
      prompt: 'Use aligned texture maps for the tabletop. Read base color as sRGB and roughness as linear data. Match the crop, grain direction and physical scale across channels.',
      check: 'Trace a scratch from color to roughness. The marks should line up even where their brightness differs.',
      related: ['height', 'normals', 'roughness', 'wear'],
      study: ['Inspect wood and brass maps', '../studies.html#textures']
    },
    {
      id: 'normals', title: 'Normal maps', group: 'surface', aliases: 'surface normals grain pores relief tangent space',
      need: 'Catch light on fine scratches',
      cues: ['pores', 'fine detail', 'fine scratches', 'tangent space', 'normal map', 'fine grooves', 'normals', 'scratch', 'scratches', 'hairline', 'fine lines', 'stitching', 'micro detail', 'catch the light'],
      apply: 'Use fine changes in surface normals for detail that should catch light without changing the silhouette. Match tangent orientation to the surface.',
      verify: 'Does a raking light reveal believable relief without flipped grooves or seams?',
      description: 'A normal map tilts the direction used for shading at each point. Fine scratches catch moving light while the outline of the board stays straight.',
      prompt: 'Add a subtle tangent-space normal map to the timber. Match its orientation to the grain and rake a light across it to check the grooves.',
      check: 'The blue and purple map encodes directions. Check the ridges around the knot against the color map before turning or mirroring the board.',
      related: ['height', 'textures', 'lighting'],
      study: ['Inspect the Normal GL channel', '../catalog/index.html#Wood098']
    },
    {
      id: 'height', title: 'Height maps', group: 'surface', aliases: 'bump displacement relief wood depth',
      need: 'Give grain depth',
      cues: ['embossed', 'engraved', 'carved', 'relief', 'displacement', 'bump', 'deep grooves', 'raised grain', 'embossing', 'engraving', 'height field', 'grooves', 'carving'],
      apply: 'Use height for relief, choosing bump shading for shallow features and displacement only when the edge needs to move.',
      verify: 'Are deep cuts recessed and raised edges proud at the intended scale?',
      description: 'A grayscale map records relative height. A bump shader reads its slopes to shade fine relief. Displacement can move the surface itself.',
      prompt: 'Drive a shallow bump from the timber height map. Keep the plank edge straight and reserve geometric displacement for deep chips.',
      check: 'Compare the light and dark fibers with the colored grain. Confirm the height convention before treating a dark cut as a groove.',
      related: ['normals', 'textures', 'noise'],
      study: ['Compare height channels', '../studies.html#textures']
    },
    {
      id: 'wear', title: 'Wear masks', group: 'surface', aliases: 'damage polish scratches dirt ageing aging patina',
      need: 'Show where hands have rubbed',
      cues: ['weathered', 'worn', 'handled', 'wear', 'patina', 'scratched', 'aged', 'ageing', 'tarnished', 'grimy', 'scuffed', 'distressed', 'damaged', 'vintage', 'antique', 'oxidized', 'dirty', 'erosion', 'chipped', 'scrapes'],
      apply: 'Place polish, scratches and deposits according to handling and exposure. Keep protected regions distinct from contact areas.',
      verify: 'Does the wear pattern explain how someone uses the object?',
      description: 'A mask limits wear to places where hands rub or deposits collect. This gives neighboring parts different histories under the same light.',
      prompt: 'Use a wear mask to polish the raised brass rim and retain dark deposits in protected seams. Leave the straps and buckles alone.',
      check: 'Look for variation along the rim and in the grooves. An even coat of grime would hide the difference.',
      related: ['roughness', 'noise', 'textures'],
      study: ['Edit gauge wear', '../library/index.html?tool=finish&field=gauge.wear']
    },
    {
      id: 'scattering', title: 'Subsurface scattering', group: 'surface', aliases: 'SSS translucent snow wax skin glow',
      need: 'Pass light through thin edges',
      cues: ['sss', 'waxy', 'wax', 'translucent', 'thin edges', 'backlit snow', 'skin', 'light through wax', 'subsurface', 'milky', 'translucency'],
      apply: 'Let a small amount of light diffuse through the material. Tie the scattering distance to its thickness and the scale of the object.',
      verify: 'Do thin backlit edges soften while deep recesses retain shadow?',
      description: 'Light can enter a material, scatter and leave nearby. This softens shadow edges inside wax, snow or skin, especially near thin backlit edges.',
      prompt: 'Give the snow a short subsurface scattering distance. Let warm light through thin ridges and preserve the cool shadows in deep tracks.',
      check: 'Look for light spreading just inside the shadowed edge. A halo outside the silhouette would suggest bloom.',
      related: ['volume', 'shadows', 'pbr']
    },
    {
      id: 'lighting', title: 'Lighting', group: 'light', aliases: 'key fill direction window lamp illumination cabinet highlights',
      need: 'Bring out a flat shape',
      cues: ['looks flat', 'feels flat', 'flat lighting', 'flat shape', 'key light', 'fill light', 'relight', 'daylight', 'backlight', 'backlit', 'light direction', 'window light', 'lamplight', 'illumination', 'too dark', 'lighting', 'light', 'side light', 'from the side', 'rim light', 'sunlight', 'dusk', 'sunset', 'sunrise', 'flat looking', 'too bright', 'overexposed', 'underexposed', 'too dim', 'bright lights', 'lamp light', 'studio light', 'add depth', 'relighting'],
      apply: 'Establish the main light direction first. Use fill to reveal the shadow side while keeping a readable difference between planes.',
      verify: 'Can you read the form and locate the light without relying on surface decoration?',
      description: 'The angle, size and color of a light shape what stands out. Try another lighting rig before changing a finish that looks flat.',
      prompt: 'Show the same music cabinet in cool window light and warm lamplight. Lock the camera, glass and brass finish between views.',
      check: 'Follow the window across the dial glass and the shadows beneath the drawer pulls. The cabinet stays in place.',
      related: ['shadows', 'hdri', 'specular', 'grade', 'emission'],
      study: ['Edit cabinet lighting', '../index.html?part=scene&field=scene.lighting']
    },
    {
      id: 'shadows', title: 'Soft shadows', group: 'light', aliases: 'hard penumbra area light source size',
      need: 'Soften hard shadow edges',
      cues: ['soft shadow', 'hard shadow', 'harsh shadow', 'sharp shadow', 'shadow edge', 'penumbra', 'source size', 'area light', 'soft light', 'shadows', 'cast shadows', 'shadow softness', 'harsh shadows', 'diffuse shadows', 'blurred shadows'],
      apply: 'Change the apparent size of the light to tune the shadow edge. Let it soften with distance from the caster.',
      verify: 'Is the edge tighter at the point of contact than farther from it?',
      description: 'A wider light can reach around an edge from more directions. The transition from light to shade grows softer as the shadow falls farther from the object.',
      prompt: 'Increase the key light’s width at a fixed distance and power. Soften the cast shadow while keeping a narrow dark seam where the strap meets the surface.',
      check: 'Compare the edges under the cuff. The larger light also widens the reflection in the glass.',
      related: ['contact', 'lighting', 'roughness'],
      study: ['Change the source size', '../library/index.html?tool=light&field=light.sizeMm']
    },
    {
      id: 'contact', title: 'Contact shadows', group: 'light', aliases: 'floating ground weight gap joint seat cast shadow',
      need: 'Ground a floating object',
      cues: ['floating', 'floats', 'hovering', 'detached', 'grounded', 'grounding', 'weightless', 'pasted on', 'sits on', 'sit on', 'contact', 'gap underneath', 'float', 'hover', 'sit convincingly', 'sit flush', 'feel heavy', 'weight', 'on the ground', 'anchored', 'attach', 'unattached', 'attached', 'hovering above', 'anchor'],
      apply: 'Check the physical fit against the supporting surface. Place a short shadow at the contact and let the rest of the cast shadow follow the light.',
      verify: 'When the object moves, does the dark seam stay only where the surfaces meet?',
      description: 'A tight shadow at the point of contact helps a fitting feel attached. As the handle lifts, the gap grows and the cast shadow moves away.',
      prompt: 'Seat the brass feet against the drawer. Cast a close shadow at each foot and let the swinging grip cast a separate shadow that moves as it lifts.',
      check: 'Track the mounting feet as the grip rises. A painted outline would follow the grip everywhere.',
      related: ['occlusion', 'shadows', 'camera'],
      study: ['Lift the drawer pull', '../reflections/contact.html']
    },
    {
      id: 'occlusion', title: 'Ambient occlusion', group: 'light', aliases: 'AO SSAO ORM corners crevices seams depth',
      need: 'Darken sheltered corners',
      cues: ['ao', 'ssao', 'cavity', 'crevices', 'dark corners', 'recesses', 'joints', 'seams', 'indirect light', 'occlusion', 'cracks', 'nooks', 'corner shading', 'contact darkening', 'ambient shadows'],
      apply: 'Reduce indirect light in sheltered corners over a short distance. Preserve exposed surfaces and direct highlights.',
      verify: 'Are recesses clearer without a dirty outline or a second layer of the same shadow?',
      description: 'A recess sees less of the surrounding light than an open face. An occlusion map estimates that loss of indirect light.',
      prompt: 'Use restrained ambient occlusion in the joints. Keep the open faces clear and avoid darkening the direct highlight or counting the same shadow twice.',
      check: 'Look between the spheres and along the wall. For a counterexample, the amber burl map stores occlusion in solid white across its red channel. It adds no shading.',
      related: ['contact', 'textures', 'lighting'],
      study: ['Inspect the amber burl ORM map', '../catalog/index.html#amber']
    },
    {
      id: 'hdri', title: 'HDRI sky', group: 'light', aliases: 'panorama environment map image based lighting HDR IBL',
      need: 'Light an object from its surroundings',
      cues: ['hdri', 'ibl', 'sky lighting', 'panorama', 'environment lighting', 'environment map', 'surroundings'],
      apply: 'Use a directional environment to illuminate the scene and supply reflections. Rotate it to place bright and dark regions deliberately.',
      verify: 'Do the reflections and light direction agree on glossy and diffuse objects?',
      description: 'A high dynamic range panorama surrounds the object with directional light. The sky outdoors and bright windows indoors both give polished metal something to reflect.',
      prompt: 'Light the brass with an HDRI sky. Rotate the panorama until the bright band describes the curve without crossing the lettering. Keep exposure fixed.',
      check: 'These indoor panoramas use the same principle. Compare the room in the mirror sphere, its softer reflection in brass and the broad light on matte gray.',
      related: ['specular', 'lighting', 'roughness'],
      study: ['Inspect the room lighting', '../reflections/index.html#sources']
    },
    {
      id: 'specular', title: 'Specular reflection', group: 'reflection', aliases: 'glare highlights glass metal shiny hot spot',
      need: 'Shape glare on a curve',
      cues: ['glare', 'glint', 'glints', 'highlight', 'highlights', 'hot spot', 'hotspot', 'reflections', 'reflection', 'glossy', 'gloss', 'sparkle', 'specular', 'reflecting', 'reflected', 'reflect', 'neon', 'catch light', 'dazzling'],
      apply: 'Position a bright or dark reflection to describe the contour. Shift the light or viewpoint to move glare away from important details.',
      verify: 'Does the contour read without a hot spot hiding the focal detail at a second angle?',
      description: 'A bright strip on a curve is often an image of its surroundings. A light card adds a bright band and a dark flag cuts one out.',
      prompt: 'Shape the specular reflection on the pull with a tall light card and a dark flag. Preserve the alloy and keep the handle distinct from its backplate.',
      check: 'Trace the curved grip under the two lighting setups. A clean change from light to dark makes its round section easier to read.',
      related: ['roughness', 'hdri', 'pbr', 'planar', 'transmission'],
      study: ['Compare the lighting setups', '../reflections/index.html#cards/handle/control']
    },
    {
      id: 'planar', title: 'Planar reflection', group: 'reflection', aliases: 'lake mirror flat water wet road',
      need: 'Mirror a scene on a lake',
      cues: ['mirror', 'mirrored', 'calm water', 'still water', 'lake', 'puddle', 'wet road', 'mirror like', 'flat reflection', 'planar', 'wet asphalt', 'wet pavement', 'wet street', 'reflective floor'],
      apply: 'For a broad flat reflector, use a view mirrored about its plane and clip the hidden side. Add surface distortion only where needed.',
      verify: 'Does the reflection meet the object at the surface and survive camera movement?',
      description: 'A mirrored camera can render a second view across a flat plane. A still lake can then show scenery beyond the main camera’s frame.',
      prompt: 'Use a planar reflection for the still lake. Mirror the camera across the waterline, clip geometry below the plane and disturb the reflection only with small ripples.',
      check: 'Check the base of the reflected ridge against the shore. Large waves break the assumption of a single flat mirror.',
      related: ['ssr', 'ocean', 'specular']
    },
    {
      id: 'ssr', title: 'Screen-space reflections', group: 'reflection', aliases: 'SSR water wet missing edge screen space',
      need: 'Reflect nearby objects in real time',
      cues: ['ssr', 'screen space', 'off screen', 'missing reflection', 'real time reflections', 'screen edge', 'screen space reflection', 'reflection cuts off'],
      apply: 'Use visible depth and color for local reflections. Fade unreliable samples into another reflection source at screen edges and occlusions.',
      verify: 'Do reflected objects persist or fade plausibly as they leave the frame?',
      description: 'A screen-space reflection searches the visible depth and color buffers. It can pick up nearby detail but loses objects hidden from the camera.',
      prompt: 'Add screen-space reflections to the water. Fade uncertain hits near the frame edge into an environment reflection, then pan past the shoreline to test the transition.',
      check: 'The sun leaves the frame in the second view. Its reflection vanishes without another source of color to fill the gap.',
      related: ['planar', 'hdri', 'ocean']
    },
    {
      id: 'noise', title: 'Procedural noise', group: 'world', aliases: 'repetition random variation texture breakup seed fractal',
      need: 'Break up a repeating pattern',
      cues: ['repetitive', 'repeating', 'tiled', 'tiling', 'repeats', 'too uniform', 'too smooth', 'variation', 'irregular', 'noise', 'snowdrifts', 'less regular', 'repeated', 'break up', 'procedural variation'],
      apply: 'Break up repetition with seeded variation at the scale of the subject. Layer weaker fine detail over the larger pattern.',
      verify: 'Does the variation stay attached as the view changes, with the main shapes still legible?',
      description: 'A repeatable function can vary height, color or density across space. Broad changes set the shape and finer layers break up regular edges.',
      prompt: 'Layer seeded procedural noise at two scales. Use broad rolls for the snowdrifts and weaker fine detail for the crust. Keep the track smooth.',
      check: 'Follow the skyline. The smaller variations should preserve the main hills and stay fixed when the camera moves.',
      related: ['terrain', 'height', 'wear', 'clouds']
    },
    {
      id: 'terrain', title: 'Ridged fractal terrain', group: 'world', aliases: 'mountains ridge valley landscape heightfield',
      need: 'Form sharp mountain crests',
      cues: ['ridgelines', 'mountains', 'mountain', 'landscape', 'terrain', 'valley', 'ridges', 'hills', 'peaks', 'mountainous', 'cliffs', 'coastline', 'landforms'],
      apply: 'Establish the landform and route, then layer progressively finer ridges. Control height around places that need a usable surface.',
      verify: 'Is the silhouette recognizable at a distance, with plausible slopes near the route?',
      description: 'Folding noise around a center value creates sharp crests. Combining several scales produces smaller spurs along the larger mountain ranges.',
      prompt: 'Build ridged fractal terrain with a few broad peaks and progressively weaker ridges. Flatten the valley floor along the route.',
      check: 'Look for crests that branch at several sizes. Uniform sawteeth will make the mountain range look like a fence.',
      related: ['noise', 'height', 'foliage']
    },
    {
      id: 'foliage', title: 'Procedural foliage', group: 'world', aliases: 'trees forest vegetation grass scatter instancing',
      need: 'Scatter trees in clusters',
      cues: ['trees', 'pine', 'pines', 'forest', 'vegetation', 'grass', 'woodland', 'plants', 'foliage', 'canopy', 'bushes', 'leaves', 'jungle'],
      apply: 'Group vegetation by slope and exposure. Vary scale within groups and leave clearings along important sightlines.',
      verify: 'Are there convincing gaps, clusters and changes in density without a visible grid?',
      description: 'Placement rules can scatter related plants in clusters. Slope, altitude and moisture help decide where a forest opens into a clearing.',
      prompt: 'Scatter instanced pines in irregular groups on gentle slopes. Vary their size, keep the shoreline clear and thin the forest above the tree line.',
      check: 'Check the empty spaces between trees. There should be clearings as well as clumps, with no regular rows.',
      related: ['terrain', 'noise', 'city']
    },
    {
      id: 'city', title: 'Procedural city', group: 'world', aliases: 'buildings streets blocks skyline urban',
      need: 'Vary a skyline by district',
      cues: ['city', 'skyline', 'urban', 'buildings', 'streets', 'town', 'cityscape', 'skyscrapers'],
      apply: 'Set the street and block layout first. Cluster heights by district and reserve a few distinct landmarks.',
      verify: 'Can you identify districts and follow the route at the intended viewing distance?',
      description: 'Rules for streets, lots and building heights turn a small set of parts into districts with distinct silhouettes.',
      prompt: 'Lay out a procedural waterfront city in blocks. Keep a low quay, cluster taller towers near the station and leave streets open to the water.',
      check: 'Look for a few recognizable landmarks and gaps between blocks. Random height alone makes every district look alike.',
      related: ['foliage', 'noise', 'hierarchy']
    },
    {
      id: 'ocean', title: 'Ocean wave spectrum', group: 'world', aliases: 'sea water waves wind ripples swell',
      need: 'Layer ripples over swells',
      cues: ['ocean', 'sea', 'swells', 'waves', 'ripples', 'choppy water', 'surf', 'stormy sea', 'choppy ocean', 'coastal water'],
      apply: 'Distribute wind energy across long swells and short ripples. Use the large waves for shape and fine chop to break up reflections.',
      verify: 'Is there a coherent wind direction without a single repeating wave?',
      description: 'A wave spectrum distributes energy across wavelengths and directions. Long swells move the silhouette while short ripples break the sun into glints.',
      prompt: 'Build a wind-driven ocean wave spectrum with long swells and smaller directional chop. Keep the distant horizon steady and break up the reflection in the foreground.',
      check: 'Look for several scales moving in a consistent wind direction. A single repeated sine wave reads as a pattern.',
      related: ['planar', 'ssr', 'normals', 'water']
    },
    {
      id: 'volume', title: 'Volumetric light', group: 'air', aliases: 'fog steam haze mist atmosphere scattering lighting',
      need: 'Reveal depth with mist',
      cues: ['steam', 'mist', 'misty', 'haze', 'hazy', 'fog', 'foggy', 'atmosphere', 'atmospheric', 'volumetric lighting', 'light in the air', 'atmospheric depth', 'volumetric', 'smoke', 'diffuse mist', 'light through fog', 'suspended in the air'],
      apply: 'Use directional light through a restrained scattering medium to separate depth layers. Keep the line of sight to the subject clear.',
      verify: 'Does the air reveal depth without washing out the subject?',
      description: 'Light scattered by mist makes the space between objects visible. Backlight can separate a silhouette from the background even when its front stays dark.',
      prompt: 'Backlight a thin volume of steam behind the signal panel. Keep the air in front of the pointer clear and hold lens power and camera position fixed.',
      check: 'The station changes its whole environment, including light and air. To isolate steam, hold the light fixed and vary medium density.',
      related: ['rays', 'vapor', 'clouds', 'lighting', 'airlight', 'condensation'],
      study: ['Compare light and steam', '../library/index.html?study=station-light']
    },
    {
      id: 'rays', title: 'God rays', group: 'air', aliases: 'crepuscular shafts sunbeams light beams',
      need: 'Send shafts through gaps',
      cues: ['sunbeams', 'sun rays', 'light shafts', 'sun shafts', 'beams', 'rays', 'shafts of light', 'crepuscular', 'light rays', 'shafts', 'sun streaks'],
      apply: 'Send directional light through a few openings into scattering air. Anchor each visible shaft to a gap and a common light direction.',
      verify: 'Can you trace the shafts back to plausible openings with shadow between them?',
      description: 'Gaps in clouds or trees let sunlight through in shafts. Scattering in the intervening air makes the lit paths stand out against neighboring shadows.',
      prompt: 'Let a low sun break through cloud gaps into light haze. Align the god rays with those gaps and soften their edges as they cross the valley.',
      check: 'Trace each shaft toward the light. The dark spaces between beams give the bright paths their shape.',
      related: ['volume', 'clouds', 'foliage']
    },
    {
      id: 'clouds', title: 'Volumetric clouds', group: 'air', aliases: 'sky cloud cover billows weather',
      need: 'Give clouds depth',
      cues: ['clouds', 'cloudy', 'overcast', 'storm clouds', 'cloud cover', 'stormy sky', 'cloud layer', 'billowing'],
      apply: 'Build broad cloud masses with shaded interiors, thinner sunlit edges and openings that support the composition.',
      verify: 'Do overlapping masses retain depth from another viewpoint?',
      description: 'A three-dimensional density field gives clouds depth. Sunlit edges, shaded interiors and gaps change as a camera flies alongside them.',
      prompt: 'Build a broken layer of volumetric clouds with broad shaded cores, soft sunlit edges and a clear corridor above the valley.',
      check: 'Look at the cloud’s shaded underside with one or several scattering events. Keep the shape and lights fixed, then check depth from a second viewpoint.',
      related: ['noise', 'vapor', 'rays', 'phase', 'airlight']
    },
    {
      id: 'vapor', title: 'Ray-marched vapor', group: 'air', aliases: 'raymarching vapour fog mist wisps condensation',
      need: 'Build wisps of fog',
      cues: ['vapor', 'vapour', 'wisps', 'wisp', 'wispy', 'condensation', 'ray marching', 'ray marched', 'fog bank', 'low fog'],
      apply: 'Sample a varying density along view rays, accumulating light and attenuation up to the nearest opaque surface.',
      verify: 'Do wisps obscure distant detail smoothly, without bands or leaking through the foreground?',
      description: 'A ray marcher samples air at intervals along the view ray. Accumulated scattering and absorption give even a thin trail of vapor a sense of thickness.',
      prompt: 'Ray-march a low bank of vapor across the lake. Vary its density along the shore, stop at opaque surfaces and keep the foreground clear.',
      check: 'Thicker wisps should hide more of the far bank. Check for stripes where the sample steps are too large.',
      related: ['volume', 'noise', 'clouds', 'condensation']
    },
    {
      id: 'particles', title: 'Particle simulation', group: 'air', aliases: 'particles spray dust snow sparks emitter',
      need: 'Throw up spray or dust',
      cues: ['spray', 'sparks', 'dust', 'debris', 'snowfall', 'snowflakes', 'particle', 'particles', 'splash', 'snow rally', 'snow spray', 'rain', 'raindrops', 'flecks', 'embers', 'flurries'],
      apply: 'Emit small elements from a visible source. Tie velocity, spread, drag and lifetime to the force that releases them.',
      verify: 'Can you identify the origin and direction of the motion from the distribution of particles?',
      description: 'Small points with position, velocity and lifetime can describe snow, dust or spray. Their paths show the direction and speed of the force that released them.',
      prompt: 'Emit a short burst of particles where the runner strikes the snow. Carry them downwind, let gravity bend their paths and fade them before they disappear.',
      check: 'The spray should start at a clear point of contact. Larger flecks settle while finer ones travel farther.',
      related: ['blur', 'vapor', 'noise', 'dust']
    },
    {
      id: 'blur', title: 'Motion blur', group: 'air', aliases: 'speed shutter streaks velocity panning',
      need: 'Suggest speed',
      cues: ['fast', 'speed', 'motion', 'moving', 'streaks', 'shutter', 'panning', 'velocity', 'blur', 'high speed', 'sense of speed', 'action shot'],
      apply: 'Use exposure time and relative screen motion to control streaks. Keep the tracked subject and any fixed overlay readable.',
      verify: 'Do the streaks follow motion and respect depth boundaries?',
      description: 'Movement during an exposure leaves a streak. When the camera tracks a subject, nearby scenery can streak past while the subject stays sharp.',
      prompt: 'Track the moving subject and add directional motion blur to the passing foreground. Keep the distant ridgeline legible and the interface sharp.',
      check: 'Compare the near trees with the distant hills. Blur should follow screen motion and grow with distance traveled during the exposure.',
      related: ['particles', 'camera', 'hierarchy']
    },
    {
      id: 'camera', title: 'Camera angle', group: 'camera', aliases: 'view tilt perspective composition framing glare readability zoom close-up macro magnification',
      need: 'Choose a view that shows the fit',
      cues: ['angle', 'framing', 'perspective', 'viewpoint', 'camera', 'low view', 'high view', 'composition', 'cropped', 'foreshortening', 'view', 'viewing angle', 'crop', 'view angle', 'product shot', 'silhouette', 'zoom', 'zooming', 'zoomed', 'close-up', 'closeup', 'macro', 'magnification', 'viewing distance'],
      apply: 'Choose the camera angle for the information that matters most. Inspect a second view to check fit, occlusion and reflections.',
      verify: 'Can you see the critical feature at the final size without a misleading overlap?',
      description: 'A high view makes the reading easier to see. Lowering the camera reveals the curve of the leather and the gap under the gauge.',
      prompt: 'Show the cuff from a high view for the pointer and a low view for the fit. Keep the leather, light and reading fixed.',
      check: 'Compare the reflection over the pointer, then inspect the space between the leather and the oak.',
      related: ['hierarchy', 'contact', 'specular'],
      study: ['Compare the cuff on oak', '../../../../output/nocturne/bench-study/index.html?compare=camera']
    },
    {
      id: 'shading', title: 'Shading styles', group: 'camera', aliases: 'print flat physical illustration stylized rendering style',
      need: 'Simplify a complex image',
      cues: ['stylized', 'stylised', 'flat colors', 'flat shading', 'illustration', 'graphic style', 'cartoon', 'printed', 'cel shading', 'shading', 'comic', 'toon', 'flat colours', 'illustrated', 'line art'],
      apply: 'Choose a consistent shading convention for the purpose of the image. Compare flat and physical treatments on the same geometry.',
      verify: 'Are important edges clear and material differences intentional in the chosen style?',
      description: 'Flat bands of color simplify a mechanism into a graphic. Physical shading brings reflections and changes of depth back into view.',
      prompt: 'Compare print and physical shading on the volume dial. Keep the copper trim, window light and number of gears fixed.',
      check: 'Look at the separation between the teeth of the gears and the copper rim. Check the scale in both versions.',
      related: ['pbr', 'hierarchy', 'specular']
    },
    {
      id: 'hierarchy', title: 'Visual hierarchy', group: 'camera', aliases: 'legibility readability contrast clutter small detail scale focal point',
      need: 'Keep small controls legible',
      cues: ['readable', 'readability', 'hard to read', 'legible', 'legibility', 'tiny', 'small', 'cluttered', 'busy', 'contrast', 'focal point', 'stand out', 'interface', 'icon', 'thumbnail', 'px', 'unreadable', 'hierarchy', 'lost in', 'gets lost', 'focal', 'clutter', 'disappears', 'hard to see', 'hard to tell', 'at a glance', 'clear reading', 'too much detail', 'draw attention', 'emphasis', 'visually clear', 'easy to read'],
      apply: 'Set the primary reading at the final display size first. Use contrast, scale and reduced secondary detail to protect it.',
      verify: 'At a glance, is the intended feature the first thing you see, even at the smallest size?',
      description: 'Contrast and detail compete for attention. At the size of an interface control, a clear pointer can matter more than an intricate mechanism.',
      prompt: 'Keep the pointer and endpoints legible at 96 × 48 pixels. Compare a simple housing with an exposed movement at the same reading and light.',
      check: 'These enlarged views show the construction. Use the actual-size comparison to see which details compete with the pointer.',
      related: ['shading', 'camera', 'grade'],
      study: ['Check at actual size', '../library/comparison.html?host=control&size=actual']
    },
    {
      id: 'grade', title: 'Color grading', group: 'camera', aliases: 'colour grading color grade palette cinematic post processing mood tone',
      need: 'Shift the mood of a shot',
      cues: ['color grading', 'colour grading', 'color grade', 'colour grade', 'color palette', 'palette', 'mood', 'tonal', 'warmer', 'cooler', 'washed out', 'cinematic', 'grading', 'moody', 'warmth', 'cool tones', 'warm tones', 'colour palette', 'tone', 'desaturated'],
      apply: 'After setting the lighting, shape contrast and the color relationship between highlights and shadows across the whole image.',
      verify: 'Are key colors still distinct and both shadows and highlights free of clipping?',
      description: 'A grade adjusts the rendered image as a whole. Separating cool shadows from warm highlights can bring a subject forward without moving a light.',
      prompt: 'Apply a restrained color grade with cool shadows and warm highlights. Preserve the pale sky and leave enough separation between the dark hills.',
      check: 'The palette changes across the frame. The direction of each shadow and the position of each reflection should stay fixed.',
      related: ['lighting', 'hierarchy', 'anamorphic']
    },
    {
      id: 'anamorphic', title: 'Anamorphic lens', group: 'camera', aliases: 'optics widescreen flare oval bokeh cinematic',
      need: 'Stretch out-of-focus lights',
      cues: ['anamorphic', 'widescreen', 'lens flare', 'oval bokeh', 'bokeh', 'horizontal flare', 'flares', 'lens streaks'],
      apply: 'Choose a wide composition, then use restrained oval defocus and horizontal flare around intense light sources.',
      verify: 'Are in-focus shapes undistorted and the optical accents confined to plausible sources?',
      description: 'An anamorphic lens compresses the horizontal field when recording. After desqueezing, oval defocus and horizontal flares can give the shot a distinctive look.',
      prompt: 'Frame a wide anamorphic shot. Keep the horizon level, let distant out-of-focus points form vertical ovals and limit the horizontal flare to the brightest light.',
      check: 'Compare the distant lights and the flare across the sun. The in-focus sun should remain round in the finished image.',
      related: ['camera', 'grade', 'blur']
    },
    {
      id: 'extinction', title: 'Light extinction', group: 'air', aliases: 'attenuation optical depth Beer Lambert direct beam distance air loss',
      need: 'Show how much of a beam survives',
      cues: ['extinction', 'attenuation', 'optical depth', 'light loss', 'loss of light', 'beam transmission', 'direct beam', 'beer lambert', 'light fades with distance'],
      apply: 'Place a bright and dark mark at known distances. Start in clear air. Compare the direct beam before adding light scattered in from the side.',
      verify: 'Does the same optical depth give the same unscattered fraction, even when the dark marks look different?',
      description: 'Absorption removes light from a ray. Scattering redirects it. Both reduce the original beam. Only part of what reaches a camera may have travelled straight through.',
      prompt: 'Hold the chart, lamp and exposure fixed. Replace a uniform absorber with a scatterer of equal extinction and compare the dark surround.',
      check: 'Read the middle and right targets against the left. The two samples agree on direct loss. Look for light returned to the line of sight.',
      related: ['airlight', 'absorption', 'water', 'phase']
    },
    {
      id: 'airlight', title: 'Light in mist', group: 'air', aliases: 'fog atmospheric perspective depth haze washed blacks airlight in scattering contrast',
      need: 'Let distant dark shapes fade into haze',
      cues: ['airlight', 'atmospheric perspective', 'aerial perspective', 'in scattering', 'misty distance', 'foggy distance', 'hazy distance', 'distant haze', 'fading into fog', 'air scattering', 'scattering in air', 'mist bank', 'fading contrast', 'washed out blacks'],
      apply: 'Set a clear reference. Scatter light through the space between near and far markers and watch the dark gaps as closely as the bright ones.',
      verify: 'Do distant dark marks lift while nearby detail remains readable at the same exposure?',
      description: 'Light entering the line of sight can brighten shadows seen across a misty space. This can lower contrast even as light from the object itself weakens.',
      prompt: 'Slightly veil the far beacon with window light in mist. Keep the nearest black ring easy to read.',
      check: 'Compare the three black faces. Look for unequal changes with distance before adjusting the overall contrast.',
      related: ['extinction', 'phase', 'volume', 'dust']
    },
    {
      id: 'phase', title: 'Scattering direction', group: 'air', aliases: 'phase function Henyey Greenstein forward scatter backward anisotropic haze backlight',
      need: 'Make haze respond to the light direction',
      cues: ['phase function', 'phase angle', 'forward scattering', 'forward scatter', 'backscatter', 'back scattering', 'henyey greenstein', 'backlit haze', 'directional scattering', 'volume anisotropy', 'anisotropic scattering', 'backlit mist'],
      apply: 'Set the medium and its extent first. Change how strongly scattering favours the incoming direction, keeping the light and camera in place.',
      verify: 'Does the veil change most along paths near the light direction, with direct extinction held fixed?',
      description: 'A phase function distributes scattered light across directions. Forward scattering favours paths continuing close to the incident beam. The source position matters.',
      prompt: 'Compare even scattering with forward scattering in the same backlit mist. Leave the openings and all three markers in place.',
      check: 'Compare a bright lane with its neighbouring gap. A change in the distribution of light need not mean that there is more mist.',
      related: ['airlight', 'rays', 'clouds', 'extinction']
    },
    {
      id: 'dust', title: 'Airborne dust', group: 'air', aliases: 'dust motes airborne flecks specks dust particles shafts aerosol haze',
      need: 'Distinguish a dusty veil from individual motes',
      cues: ['dust motes', 'motes', 'dust in the air', 'floating dust', 'sunlit dust', 'dusty air', 'dusty beam', 'dust in sunlight', 'suspended dust', 'dust in a sunbeam', 'dust particles', 'aerosol'],
      apply: 'Set the fine haze first, then add a sparse set of larger flecks only where they catch the light.',
      verify: 'Do isolated flecks keep their positions across sampling seeds while the underlying veil stays stable?',
      description: 'A medium can represent particles too small to resolve. Larger flakes can be separate shapes that catch light. Giving both layers the full dust load exaggerates the effect.',
      prompt: 'Show a few still motes in the window beam. Leave the fine background haze and the dark gaps between the shafts alone.',
      check: 'Find the same speck twice with a different sampling seed. Check the neighbouring shadow before adding any more.',
      related: ['particles', 'airlight', 'rays', 'phase']
    },
    {
      id: 'condensation', title: 'Airborne condensation', group: 'air', aliases: 'steam tea kettle cup plume breath droplets condensed vapour vapor curl',
      need: 'Make a wisp rise from a hot cup',
      cues: ['steam plume', 'curl of steam', 'wisp of steam', 'steaming cup', 'steam rising', 'steam from', 'steam above', 'steam over', 'tea steam', 'steam escapes', 'condensing steam', 'condensed droplets', 'visible breath', 'water vapour', 'water vapor'],
      apply: 'Begin a small droplet cloud just above the source. Let it thin out as it rises, and light it from behind or from one side.',
      verify: 'Can you see through the plume, find the small gap above the liquid and follow the curl to a soft end?',
      description: 'The white part of a steam plume consists of tiny suspended droplets. The water vapour itself is invisible in this view. Condensation on a cold pane is a surface problem.',
      prompt: 'Raise one broken curl above a hot cup. Keep it off the rim and let it disappear before reaching the upper rail.',
      check: 'Watch the dark strips behind the curl. A fixed prop and light should stay readable as the droplets enter the scene.',
      related: ['vapor', 'airlight', 'clouds', 'water']
    },
    {
      id: 'absorption', title: 'Bulk absorption', group: 'medium', aliases: 'light loss glass types clear tinted low iron soda lime thickness Beer Lambert transmission spectrum fluid absorption',
      need: 'Deepen a tint as the optical path grows',
      cues: ['absorption', 'absorbing glass', 'light through glass', 'tinted glass', 'thick glass', 'coloured glass', 'colored glass', 'low iron', 'soda lime', 'glass types', 'types of glass', 'internal transmittance', 'glass type', 'glass tint', 'tinted window', 'absorbing medium', 'beer lambert law', 'green glass edge', 'bulk tint'],
      apply: 'Compare a short and long path through the same material. Use a neutral surface and state the length unit before fitting any absorption.',
      verify: 'Does the colour change with distance through the material while the open reference stays neutral?',
      description: 'Different wavelengths can be absorbed at different rates inside a medium. An edge viewed through a long piece of clear glass can look much greener than the face.',
      prompt: 'Compare standard and low-iron window glass over 6 and 60 mm paths. Keep the targets identical and compare the white centres first.',
      check: 'Look at the red square under the rightmost star. Then check whether the thin middle sample changes as much.',
      related: ['transmission', 'frost', 'water', 'extinction']
    },
    {
      id: 'transmission', title: 'Glass interfaces', group: 'medium', aliases: 'refraction transmission index fresnel crown dense flint glass reflection IOR optical glass types',
      need: 'Bend the view through clear glass',
      cues: ['refraction', 'refractive index', 'index of refraction', 'refract', 'refracting', 'fresnel', 'ior', 'crown glass', 'flint glass', 'n bk7', 'n sf11', 'glass transmission', 'glass plate', 'tilted glass', 'bent lines', 'glass types'],
      apply: 'Keep bulk absorption off. Compare a clear plate face-on and tilted. Set its refractive index and check both the reflection and displacement.',
      verify: 'Does the tilted plate move the lines while the straight view keeps them centred?',
      description: 'A boundary can reflect light and bend the transmitted ray. A tilted parallel plate shifts the image sideways. Matching the index to the surroundings helps isolate bulk loss.',
      prompt: 'Change only the refractive index between crown and dense flint values. Look through both a normal and inclined plate at the same ruled target.',
      check: 'Compare the gap between the central disc and the fixed brass ring. Judge the shift separately from the dimming.',
      related: ['absorption', 'specular', 'frost', 'pbr']
    },
    {
      id: 'frost', title: 'Frosted glass', group: 'medium', aliases: 'ground glass surface diffusion frosting diffuse transmission etched frosted window rough translucent glass blur',
      need: 'Blur detail behind a rough pane',
      cues: ['frosting', 'frosted', 'ground glass', 'etched glass', 'frosted pane', 'rough glass', 'hazy glass', 'frosted window', 'diffuse transmission', 'glass diffuser', 'frost a window'],
      apply: 'Set the pane and the gap to the target. Raise surface roughness with the absorption fixed and inspect a series of fine rules.',
      verify: 'Do the closest lines merge before larger shapes disappear, without adding any bulk tint?',
      description: 'A rough boundary spreads transmitted directions. Nearby and distant objects behind it can blur by different amounts. Light missing from a fine white line may reach a nearby dark one.',
      prompt: 'Soften an engraved chart behind ground glass. Keep the outer ring sharp and the pane colourless.',
      check: 'Compare the fine lines on either side of the centre with the large white disc. The brass surround remains uncovered.',
      related: ['transmission', 'roughness', 'absorption', 'specular']
    },
    {
      id: 'water', title: 'Light in water', group: 'medium', aliases: 'water absorption fluids liquids water column depth pure water sediment underwater turbidity caustics path length fluid loss',
      need: 'Lose warm colours over a longer water path',
      cues: ['underwater', 'deep water', 'pure water', 'water absorption', 'light through water', 'under water', 'light in water', 'water depth', 'water column', 'liquid absorption', 'fluid absorption', 'loss in fluid', 'loss in liquid', 'coloured liquid', 'turbidity', 'sediment', 'water tank', 'aquarium', 'water caustics', 'caustics in water'],
      apply: 'Start with pure water at two known path lengths. Add suspended material in a separate trial before shaping the water surface.',
      verify: 'Does a long water path suppress red more strongly than blue at the selected wavelengths?',
      description: 'In pure water, different visible wavelengths survive different distances. Suspended particles, dissolved colour and focusing by a moving surface can change the appearance again.',
      prompt: 'Pass the chart through 1 m and 10 m of pure water. Keep the interface out of this first test and watch the red patch.',
      check: 'Compare the open and longest paths. Keep the water path length distinct from the physical depth below a surface.',
      related: ['absorption', 'extinction', 'phase', 'ocean']
    },
    {
      id: 'emission', title: 'Surface emission', group: 'light', aliases: 'self luminous light emitting materials mesh source stars in globe bead lamp glow lights paper',
      need: 'Let a small bright object light its neighbours',
      cues: ['emission', 'emissive', 'self luminous', 'self illumination', 'light emitting', 'mesh light', 'emitter material', 'radiant bead', 'glowing bead', 'glowing stars', 'stars glow', 'glowing paint', 'give off light', 'emit light', 'light from stars', 'stars in the globe', 'glowing objects'],
      apply: 'Turn on a single emitting surface with the helper lights fixed. Check the nearest matte receiver before applying any lens effect.',
      verify: 'Does the paper receive light, and does an opaque fin interrupt it in the right place?',
      description: 'A surface can send light into the scene. The brightness of the source in a picture alone tells little about the light reaching other objects.',
      prompt: 'Let one opal star illuminate the paper behind it. Use a small brass fin to interrupt its light. Keep the rest of the dial and camera unchanged.',
      check: 'Look to the right of the bead for a cast shadow on paper. Compare the paper with the source off, then inspect the bead itself.',
      related: ['bloom', 'fluorescence', 'afterglow', 'lighting']
    },
    {
      id: 'bloom', title: 'Lens glow', group: 'camera', aliases: 'bloom glare halo optical spread compositing glow around a light star',
      need: 'Soften a bright point in the final image',
      cues: ['bloom', 'blooming', 'halo', 'glow around', 'glow effect', 'optical glow', 'glare node', 'camera glow', 'lens glow', 'post glow', 'halation'],
      apply: 'Use the same rendered frame twice. Spread only the brightest highlights on one copy and inspect the nearest thin line.',
      verify: 'Can you see a wider halo while the input light on the paper remains identical?',
      description: 'A compositor can spread bright pixels over their neighbours. A visible halo can come from the image treatment even in empty air.',
      prompt: 'Give the central star a small halo. Keep the rays of the compass and the thin shadow on the paper distinct.',
      check: 'Wipe across the edges of the bead. Find a fine line that weakens in the glow, then check it again on the untreated frame.',
      related: ['emission', 'anamorphic', 'airlight', 'specular']
    },
    {
      id: 'fluorescence', title: 'Fluorescence', group: 'light', aliases: 'fluorescent UV light ultraviolet blacklight excitation fluorescence photoluminescence blue lamp dye ink pigment fluarecent fluorecent flourescent',
      need: 'Make a marking respond to an exciting light',
      cues: ['fluorescent', 'fluoresce', 'fluorescing', 'fluorecent', 'flourescent', 'fluarecent', 'fluorescence', 'photoluminescence', 'excitation', 'blacklight', 'black light', 'ultraviolet', 'uv light', 'uv lamp', 'reactive ink', 'uv reactive', 'glows under', 'glow under', 'excited dye'],
      apply: 'Keep an ordinary sample beside the reactive one. Separate reflected blue from the added response, then remove the excitation and watch the marking.',
      verify: 'Does the added prompt response follow the illuminated area and disappear when the source turns off?',
      description: 'A fluorescent marking absorbs light and emits light, often at longer wavelengths. The study illustrates prompt response to blue light with a controlled RGB mask.',
      prompt: 'Shine blue light on the upper halves of three enamel stars. Let the middle one respond immediately. Leave the first as an ordinary reflection control.',
      check: 'Compare the top points of the left and middle stars under unchanged blue light. Open the switch-off view to check how long each response lasts.',
      related: ['afterglow', 'emission', 'absorption', 'bloom']
    },
    {
      id: 'afterglow', title: 'Persistent afterglow', group: 'light', aliases: 'phosphorescence phosphorescent glow in the dark stored charge delayed luminous paint persistent luminescence photoluminescence',
      need: 'Keep a charged mark legible after dark',
      cues: ['afterglow', 'phosphorescence', 'phosphorescent', 'glow in the dark', 'luminous paint', 'charge the paint', 'charged paint', 'stored light', 'stored energy', 'delayed emission', 'persistent luminescence', 'photoluminescence', 'still glows', 'stays lit', 'continues to glow', 'glow fades', 'lingering glow'],
      apply: 'Mark the area exposed to the exciting light. Remove that light and compare the same mark immediately and later under a fixed weak viewing light.',
      verify: 'Does the charged area fade while an ordinary mark and a prompt response stay at their baseline?',
      description: 'A persistent mark gives off light after excitation ends. A timed fade can illustrate this behaviour. Persistence alone cannot identify the microscopic process behind it.',
      prompt: 'After switching off the blue source, leave just the exposed half of the right-hand star glowing. Let its excess brightness fade with time.',
      check: 'Compare the right and middle stars after switch-off. Check the lower points to distinguish direct emission from light reflected by nearby surfaces.',
      related: ['fluorescence', 'emission', 'bloom']
    },
    {
      id: 'base', title: 'Base model', group: 'living', aliases: 'starting model body mesh source asset realism realistic wax plastic doll skin folds wrinkles worn cloth',
      need: 'Stop a character looking computer made',
      cues: ['computer graphics', 'computer made', 'computer generated', 'skin looks like plastic', 'plastic skin', 'waxy skin', 'skin looks waxy', 'wax doll', 'wax figure', 'like a doll', 'like a mannequin', 'shop dummy', 'skin folds', 'skin wrinkles', 'clothes look like plastic', 'cloth looks like plastic', 'unrealistic skin', 'base mesh', 'base model', 'starting model'],
      apply: 'Before finishing a model, render it bare and close beside a good reference in the same light. If it lacks folds, uneven colour or worn surfaces, look for another model.',
      verify: 'In a plain close view, can you find folds, uneven colour and wear that are already part of the model?',
      description: 'Light, shaders and hair can only show detail that the model or its textures hold. A weak start stays visible after every later step.',
      prompt: 'Render the bare model beside a reference, with the same light, lens and size. List what the reference has and the model lacks. Do not add materials or hair until the choice of model is settled.',
      check: 'Look at the forehead and the skin under the eyes, then at the collar. One face has deep furrows and one is even. One jacket is scuffed and one is smooth.',
      related: ['figure', 'textures', 'lighting', 'scattering']
    },
    {
      id: 'figure', title: 'Human figure', group: 'living', aliases: 'person people character MPFB MakeHuman MetaHuman Rocketbox body rig pose crowd',
      need: 'Put a believable person in the scene',
      cues: ['human', 'person', 'people', 'woman', 'women', 'man', 'men', 'child', 'children', 'mannequin', 'passenger', 'bystander', 'pedestrian', 'uncanny', 'waxwork', 'crowd of', 'a crowd', 'the crowd', 'realistic person', 'realistic people', 'add people', 'group of people', 'human character', 'character model', 'digital human', 'portrait of a', 'standing figure', 'seated figure', 'lone figure', 'two figures', 'three figures'],
      apply: 'Render the bare body at the size you need, beside a good reference. If skin folds or worn cloth are missing, change the body before finishing it. Give it a true height, a pose with its weight on the ground and clothes that suit the scene.',
      verify: 'At the final size, does the person stand on the ground at the right height, with no part more detailed than the rest?',
      description: 'The body you start from sets the limit. Finishing cannot add skin folds or worn cloth that it lacks. The distance to the camera decides which faults show.',
      prompt: 'Place one adult stand-in 4 m from the camera. Use a free MPFB body at 1.66 m with a relaxed standing pose, soles on the ground and clothes from the CC0 packs.',
      check: 'Compare the two framings. Look at the skin and the edge of the hair first, because those give a computer-made person away soonest.',
      related: ['base', 'garment', 'hair', 'gaze', 'scattering', 'camera']
    },
    {
      id: 'garment', title: 'Clothing fit', group: 'living', aliases: 'clothes garment poke-through intersect hem collar body mask',
      need: 'Stop skin showing through clothes',
      cues: ['clothes', 'clothing', 'outfit', 'costume', 'trousers', 'corset', 'leather jacket', 'her jacket', 'his jacket', 'their jacket', 'her skirt', 'long skirt', 'dressed in', 'in uniform', 'wearing a uniform', 'railway uniform', 'skin shows through', 'skin pokes through', 'body pokes through', 'poke through', 'clothes clip', 'cloth intersects', 'clothing fits'],
      apply: 'Dress the figure in its rest pose. Hide the skin that cloth surrounds, keep the skin near openings, then pose it and look from the final camera.',
      verify: 'With the final pose and smoothing applied, is there any skin inside the cloth or a gap at a collar, cuff or hem?',
      description: 'A garment lies a few millimetres above the body. Bending a joint or smoothing the cloth can push skin through it.',
      prompt: 'Check the dressed figure in its final pose. Hide covered skin, keep the neck, wrists and ankles whole, and leave the cloth unchanged.',
      check: 'Look for two torn patches of skin low on the front of the skirt. They should be gone in the checked view, with the hem unchanged.',
      related: ['figure', 'textures', 'contact']
    },
    {
      id: 'hair', title: 'Strand hair', group: 'living', aliases: 'hairstyle groom curves melanin scalp hairline frizz curls beard',
      need: 'Make hair look like separate strands',
      cues: ['hair', 'hairstyle', 'curly hair', 'long hair', 'windblown hair', 'beard', 'moustache', 'ponytail', 'braided hair', 'frizz', 'flyaway', 'hair strands', 'loose strands of hair', 'helmet hair', 'backlit hair'],
      apply: 'Grow strands from the scalp at a real thickness. Clump and curl them first, then add a little frizz. Colour them with pigment instead of a painted texture.',
      verify: 'With a light behind the head, does the edge break into fine lit strands, and does every root meet the scalp?',
      description: 'A strand is about 0.07 mm wide and lets light pass through. Thousands of them give a soft bright rim that a textured sheet cannot.',
      prompt: 'Replace the hair mesh with strands that follow the same style. Use a radius of 0.036 mm and a copper pigment. Seat the roots on the scalp and keep the light fixed.',
      check: 'Compare the outline against the sky and the parting near the face. The mesh keeps one smooth edge where the strands separate.',
      related: ['figure', 'fur', 'lighting', 'scattering']
    },
    {
      id: 'gaze', title: 'Eye highlights', group: 'living', aliases: 'eyes iris cornea tear film pupil sclera look stare catchlight',
      need: 'Bring lifeless eyes to life',
      cues: ['gaze', 'cornea', 'eyeball', 'catchlight', 'iris of the eye', 'iris colour', 'iris color', 'flat iris', 'dead eyes', 'lifeless eyes', 'glassy eyes', 'flat eyes', 'their eyes', 'her eyes', 'his eyes', 'eyes look', 'eyes of the', 'eye contact', 'tear film'],
      apply: 'Give the eye a clear, sharp reflecting surface over the iris. Aim both eyes at one point and place a light or window where it can reflect in them.',
      verify: 'Is there a small sharp highlight in each eye that moves with the light, and do both eyes look at the same point?',
      description: 'A living eye is wet. People notice the small reflection of a lamp or window even when the eye is only a few pixels wide.',
      prompt: 'Add a clear reflecting film to the outer shell of the eyes. Keep the iris, the gaze and the light unchanged.',
      check: 'Find the small bright spots near the top of each iris. They are missing from the eyes as shipped.',
      related: ['figure', 'specular', 'lighting', 'animal']
    },
    {
      id: 'fur', title: 'Fur', group: 'living', aliases: 'coat pelt groom undercoat guard hair whiskers mane animal hair',
      need: 'Give an animal a natural coat',
      cues: ['fur', 'furry', 'pelt', 'mane', 'undercoat', 'whiskers', 'shaggy', 'guard hair', 'animal hair', 'matted fur'],
      apply: 'Combine a dense short undercoat with fewer, longer guard hairs. Lay both away from the nose, keep the face and feet short, and take the colour from the animal’s own texture.',
      verify: 'Does the coat lie back along the body and break the outline without hiding the face, joints or feet?',
      description: 'Most coats have two layers. The short one hides the skin and the longer one catches the light and gives the direction.',
      prompt: 'Add a two-layer coat to the fox. Point it away from the nose, shorten it on the face and legs, and keep the body and light fixed.',
      check: 'Follow the lit edge along the back and tail. Then look at the head, where strands cannot hide a simple shape.',
      related: ['animal', 'hair', 'lighting']
    },
    {
      id: 'animal', title: 'Animal model', group: 'living', aliases: 'creature bird gull fish horse dog cat rat insect scan taxidermy wildlife rig',
      need: 'Add a realistic animal',
      cues: ['animal', 'creature', 'wildlife', 'bird', 'gull', 'seagull', 'pigeon', 'sparrow', 'owl', 'raven', 'horse', 'pony', 'cow', 'sheep', 'deer', 'rabbit', 'dog', 'puppy', 'cat', 'kitten', 'fox', 'wolf', 'rat', 'fish', 'insect', 'crab', 'octopus', 'taxidermy'],
      apply: 'Start from a scanned or finished animal with a licence you can record. Set its real length, then fix the surface response before adding anything else.',
      verify: 'Beside an object of known size, are its length, stance and surface right for that species?',
      description: 'A scan carries the colour and small irregularities of a real animal. A generated body has to invent them.',
      prompt: 'Place a textured fish on the wet stone at its real length. Add a thin film of water and keep the texture, camera and light fixed.',
      check: 'Compare the highlights along the head and back. The colours and scales should stay the same.',
      related: ['fur', 'gaze', 'textures', 'contact']
    }
  ];

  const byId = new Map(concepts.map(c => [c.id, c]));
  // Both the catalogue and the reader open the same two plates. Each field
  // guide chapter may also have extra controls or time steps.
  const bench = {
    extinction: ['Direct loss', 'Matched extinction', 'Absorb', 'Scatter', 'sink', 'veil'],
    airlight: ['Mist and distance', 'Three beacons', 'Clear air', 'Mist', 'dry', 'mist'],
    phase: ['Scattering angle', 'Window slots', 'Even · g = 0', 'Forward · g = 0.66', 'mist', 'forward'],
    dust: ['Haze and motes', 'Two scales of dust', 'Haze', 'Add motes', 'forward', 'motes'],
    condensation: ['Steam above a cup', 'Condensation', 'Still air', 'Droplets', 'still', 'steam'],
    clouds: ['Inside a cloud', 'Same cloud field', 'One scatter', 'Up to eight', 'single', 'bank'],
    absorption: ['Two window glasses', 'Open · 6 mm · 60 mm', 'Standard', 'Low iron', 'window', 'lowiron'],
    transmission: ['Glass at an angle', 'Open · 0° · 39°', 'Crown index', 'Flint index', 'crown', 'flint'],
    frost: ['A rough boundary', 'Clear glass', 'Smooth', 'Frosted', 'crown', 'frost'],
    water: ['Through pure water', 'Open · 1 m · 10 m', 'No absorption', 'Pure water', 'open', 'water'],
    emission: ['A bead lights paper', 'One light source', 'Bead off', 'Bead on', 'unlit', 'beacon'],
    bloom: ['A halo on the print', 'One exposure', 'Untreated', 'Bloom', 'beacon', 'beacon-halo'],
    fluorescence: ['Under blue light', 'Response model', 'Reflection', 'Add response', 'blue', 'excited'],
    afterglow: ['After switch-off', 'Response model', 'Just off', '12 s later', 'release', 'later']
  };
  for (const [id, [title]] of Object.entries(bench)) {
    byId.get(id).study = [title + ' · Light in matter', 'transport/index.html#study=' + id];
  }
  // Same order as the bench records: title, subject, labels and plates.
  const figures = {
    base: ['Choose the base by its worst close view', 'Two old men, same light and camera', 'MakeHuman base, fully finished', 'Einar · Blender Studio, CC BY', 'base-standin', 'einar-portrait'],
    figure: ['Pick the body by distance', 'One CC0 figure', 'Head and shoulders', 'Full height', 'hair-strands', 'figure'],
    garment: ['Check clothes in the final pose', 'Skirt in a standing pose', 'As the pack dresses it', 'Covered skin hidden', 'pose-dressed', 'pose-checked'],
    hair: ['Turn a hair mesh into strands', 'The same hairstyle', 'Textured mesh', 'Strands', 'hair-shell', 'hair-strands'],
    gaze: ['Give the eye a wet surface', 'MPFB high-poly eyes', 'As shipped', 'Tear film', 'eyes-shipped', 'eyes-film'],
    fur: ['Comb a coat away from the nose', 'Low-detail fox', 'Bare model', 'Two-layer coat', 'fur-bare', 'fur-coat'],
    animal: ['Start from a finished animal', 'Textured barramundi', 'As imported', 'Wet film', 'scan-imported', 'scan-wet']
  };
  for (const [id, [title]] of Object.entries(figures)) {
    byId.get(id).study = [title + ' · People and animals', 'figures/index.html#' + id];
  }
  const shelves = {transport: ['Light in matter', bench], figures: ['People and animals', figures]};
  const examplesFor = id => Object.keys(examples).filter(key => examples[key].concepts.includes(id));
  const hasStudy = c => Boolean(c.study || examplesFor(c.id).length);
  const normalize = value => value.toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();

  function find(query = '', collection = 'all') {
    const source = Object.hasOwn(sources, collection) && sources[collection];
    const shelf = Object.hasOwn(shelves, collection) && shelves[collection][1];
    const pool = shelf ? Object.keys(shelf).map(id => byId.get(id))
      : source ? Object.keys(source.terms).map(id => byId.get(id))
      : collection === 'studies' ? concepts.filter(hasStudy) : concepts;
    const search = normalize(query);
    if (!search && query.trim()) return [];
    if (!search) return pool.slice();
    const words = search.split(' ');
    return pool.filter(c => {
      const text = normalize([c.title, c.id, c.need, groups[c.group], c.aliases, ...c.cues, c.description, c.prompt,
        c.study?.[0], c.study?.[1].split('field=')[1], ...examplesFor(c.id).map(key => examples[key].title),
        ...Object.values(sources).filter(s => s.terms[c.id]).map(s => s.terms[c.id])].join(' '));
      return words.every(word => text.includes(word));
    });
  }

  const library = { groups, concepts, byId, bench, figures, shelves, examples, examplesFor, sources, hasStudy, find };
  if (typeof module === 'object' && module.exports) module.exports = library;
  else globalThis.DesignConcepts = library;
})();
