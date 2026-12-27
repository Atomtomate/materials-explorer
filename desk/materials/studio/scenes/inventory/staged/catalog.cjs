'use strict';
// A new family is included only when its objects are found. Scores are
// importance, current detail and target detail for this particular room.
const groups=[
  ['Cobalt press','almanac.py#tape',[
    ['Guide|Curved guide','paper-guides','Paper guides and rollers',[2,3,3],'Guide the strip past the press die.'],
    ['Suns','printed-rays','Printed star rays',[2,2,3],'Mark the brighter observations on the strip.']
  ]],
  ['Cobalt press','almanac.py#vapour',[
    ['Boiler draught','boiler-jet','Boiler steam',[3,3,4],'Show the exhaust leaving the press beside the die.']
  ]],
  ['Star glass','binary.py#chamber',[
    ['Lapping edge','lapping','Polishing marks',[2,3,4],'Trace individual facets on the cut crystal.']
  ]],
  ['Star glass','binary.py#mount',[
    ['Engraved scale','dial-cuts','Engraved rim scale',[3,3,4],'Reinforce the graduations along the polished lip.'],
    ['Turned lip|Counterweight face','weight-trim','Counterweight trim',[2,3,3],'Pick out the edge of the balancing weight.'],
    ['Weight stem|Collar','weight-stem','Weight stem and collars',[2,3,3],'Join the suspended weight to its pivot.'],
    ['Turned bearing','bearing-cuts','Bearing tool marks',[2,3,4],'Show the turned finish on the adjusting knob.']
  ]],
  ['Writing table','lens.py#optics',[
    ['Turned cuts','loupe-marks','Loupe rim tool marks',[2,3,3],'Break up the polished rim of the magnifier.']
  ]],
  ['Observatory','nook.py#alcove',[
    ['West floor','west-floor','Raised floor',[2,2,2],'Lift the bunk above the main room.'],
    ['Step nosing','nosing','Step nosings',[2,2,3],'Mark the approach to the sleeping nook.'],
    ['Gable panels','gable-panels','Vertical gable panels',[2,2,3],'Divide the wall behind the bed.'],
    ['Fan vault','fan-vault','West fan vault',[3,2,3],'Close the wall above the arch.'],
    ['Celestial vault','celestial-vault','Gilded barrel rib',[3,3,3],'Frame the glass against the gallery above the shelves.'],
    ['Peg in the barrel','vault-pegs','Barrel rib pegs',[2,2,3],'Pin the gilded edge to the arch.'],
    ['Leg','bunk-legs','Bunk legs',[1,2,2],'Support the wooden bunk.'],
    ['Bedding','mattress','Mattress',[2,2,3],'Give the bedding thickness above the frame.'],
    ['Blanket seam','blanket-seams','Blanket seams',[1,2,3],'Follow the folds of the hanging blanket.'],
    ['Curtain tie','ties','Curtain ties',[2,2,3],'Gather the curtains on each side of the arch.'],
    ['Thread','curtain-thread','Curtain stitching',[1,2,3],'Follow the long creases in each hanging curtain.'],
    ['Silk border','silk','Silk borders',[2,2,3],'Outline the inside edges of the curtains.'],
    ['Wall shelf|Bracket','lantern-shelf','Bracketed lantern shelf',[2,3,3],'Hold the light beside the bed.']
  ]],
  ['Books and plants','nook.py#ivy',[
    ['Ivy veins','ivy-ribs','Ivy midribs',[2,3,3],'Mark the folds of the individual leaves.'],
    ['Ivy rim','ivy-edges','Ivy edge highlights',[2,2,3],'Pick out the lit side of each folded leaf.']
  ]],
  ['Traveller’s trunk','nook.py#trunk',[
    ['Travel trunk','trunk','Oak travelling trunk',[2,3,3],'Place a case below the desk between the foreground and the shelves.'],
    ['Trunk lid|Trunk lip','trunk-lid','Leather lid and lip',[2,2,3],'Show where the case opens.'],
    ['Brass end cap','trunk-corners','Brass corner caps',[1,2,3],'Protect the four corners of the lid.'],
    ['Trunk strap','trunk-straps','Securing straps',[2,2,3],'Carry the dark leather bands over the lid and down the front.'],
    ['Hasp|Catch','trunk-fasteners','Hasps and catches',[1,3,3],'Close the straps at the front of the case.'],
    ['Trunk handle|Handle pin','trunk-handle','Carrying handle and pins',[1,3,3],'Fasten the grip to the lid.']
  ]],
  ['Traces of use','nook.py#porcelain',[
    ['Cobalt band','cup-bands','Cobalt bands',[2,2,3],'Frame the painted sprigs near the lip and foot of the cup.']
  ]],
  ['Traces of use','pigment.py#lamplight',[
    ['Lamplight in the air','lit-dust','Dust in the lamp beam',[3,3,4],'Catch the reading light in a scattering volume above the pages.']
  ]],
  ['Traces of use','atelier.py#staging',[
    ['Tea tray rail|Tea tray rim','tea-rails','Travelling china guard',[3,3,4],'Surround the saucer with a protective rail.'],
    ['Porcelain stop|Porcelain stop finial|Bracket','tea-stops','China stops and brackets',[2,3,4],'Support the guard and restrain the china.'],
    ['Glaze losses','scratches','Press shoulder scratches',[3,3,4],'Show where handling has worn the lacquer.'],
    ['Collar rivet','collar-rivets','Press collar rivets',[2,3,3],'Fasten the raised collar around the press.']
  ]],
  ['Lighting','atelier.py#direct',[
    ['Warm door','warm-door','Warm doorway',[3,2,3],'Cast a tall warm reflection on the instrument.'],
    ['Lower edge','lower-edge','Lower edge light',[2,2,3],'Outline the lower edge of the press.'],
    ['Glancing light','glancing','Glancing light',[3,2,3],'Graze the brass and the writing surface.'],
    ['Blue corner','blue-corner','Blue corner fill',[2,2,3],'Cool the shadow side of the instrument.'],
    ['Edge of leaves','leaf-rim','Leaf rim light',[2,2,3],'Separate the ivy from the bookcase.'],
    ['Leaf edge','leaf-fill','Leaf fill light',[2,2,3],'Catch the front edges of the leaves.'],
    ['Book glimmer','book-glint','Light on book spines',[2,2,3],'Lift the bindings out of the shelf shadows.'],
    ['Chair rim','chair-rim','Chair rim light',[2,2,3],'Outline the chair against the cabinet.'],
    ['Chair sky','chair-sky','Chair skylight',[2,2,3],'Add a cool reflection to the upholstery.'],
    ['Leather piping','chair-piping','Leather piping light',[2,2,3],'Catch the upholstery seam at the edge of the chair.'],
    ['Left silk','silk-light','Curtain light',[2,2,3],'Light the silk beside the west arch.'],
    ['Pin light','pin-light','Pin light',[2,2,3],'Draw a narrow glint across the instrument.'],
    ['Sconce','sconce','Sconce fill',[2,2,3],'Spread lantern light over the bunk.'],
    ['Lamp return','lamp-return','Lamp bounce',[4,3,4],'Add warm reflected light only when the reading lamp is on.'],
    ['Eastern slats','east-sun','Eastern slats',[4,3,4],'Send low sunlight across the desk.'],
    ['Niche','niche','Niche light',[2,2,3],'Light the recessed display.']
  ]]
];

// The first packed trial kept two throws. Newer stages replace the original.
const secondThrow=['Armchair','nook.py#shawl',[
  ['Travel rug','travel-rug','Travel rug',[3,3,4],'Drape a second layer over the near arm.'],
  ['Gilt braid|Tassels','rug-trim','Travel rug braid and tassels',[2,3,3],'Finish the lower edge of the travel rug.'],
  ['Star in silk','rug-stars','Star embroidery on travel rug',[2,3,3],'Repeat the sky motif on the cloth.']
]];

// These effects modify existing surfaces and never add Blender objects.
const effects=[
  ['Writing table','slats','Sunlit stripes',[4,3,4],'Carry the east window across the desk.','pigment.py#table',
    'The varnish shader breaks bands of light along local scratches.'],
  ['Observatory','reflections','Gold reflections',[3,3,4],'Catch the edges of the wall and furnishings.','pigment.py#skywork',
    'The pigment shader mixes slanted marks with the surface grain.'],
  ['Atlas','spectrum','Spectrum on paper',[3,3,4],'Scatter colour over the left leaf.','pigment.py#paint',
    'The curved paper carries a patch of spectral light.'],
  ['Atlas','underprint','Indigo underprint',[3,3,4],'Unify the engraved plates across the fold.','pigment.py#page_ink',
    'A second ink layer follows the plate UVs and widens the spiral on the right page.'],
  ['Sky','storms','Planetary storms',[3,3,4],'Disturb the cloud bands on the planet.','air.py#strip',
    'Inclined vortices twist the bands on the sky plane.'],
  ['Sky','solar-rays','Solar rays',[3,3,3],'Extend sunlight beyond the disc.','air.py#strip',
    'Two angular patterns appear when the sun is in view.']
];
module.exports={groups,secondThrow,effects};
