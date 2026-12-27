// Horizontal gate widths and room points match render.SHOTS, in millimetres.
// Dimensions, samples and builder dispatch are recorded in proof.GATES.
(() => {
  'use strict';
  const labels = ['Coarse mesh', 'Dense mesh', 'Control C'];
  const count = [283236, 1009236, 1009236];
  function view(id, label, camera, light, samples, focus, description, records) {
    return {id,label,camera,light,samples,focus,description,frames:records.map(([note,stats],i) => {
      const key = 'abc'[i];
      return {id:key,label:labels[i],triangles:count[i],file:'form/'+id+'-'+key+'.webp',note,stats};
    })};
  }
  const study = {
    views:[
      view('head','Head','241 mm wide · orthographic','Inspection bench',32,[.429,.104],
        'At the top bend, compare the outside curve and the reflection running down the tube. Move the detail to the bell to check how each flute divides the highlight.',[
          ['The eight-sided tube turns in visible steps. Each of the 24 shallow ribs gets 12 angular intervals.',{'Neck sides':8,'Peak contour error':'2.135 px'}],
          ['A 64-sided tube carries a smoother reflection through the bend. The rim was already quite round across its diameter.',{'Neck sides':64,'Peak contour error':'0.038 px'}],
          ['Fine circumferential tooling follows the shoulder. A separate lacquer reflection crosses it. Both layers move with the shade.',{'Brush':'Radial about local Z','Clear layer':'IOR 1.49'}]
        ]),
      view('pivot','Pivot','83 mm wide · orthographic','Inspection bench and strip',32,[.439,.49],
        'Inspect the slot floor and the screw seats above it. For the largest contour change, move the detail down to the exposed crank beneath the wheel.',[
          ['The crank is a round tube sampled on eight sides. On the exposed edge, 23 contour probes find a maximum error of almost nine pixels.',{'Crank stations':41,'Peak contour error':'8.898 px'}],
          ['The 64-sided crank follows the same centreline. The machined centre screw already had a detailed profile, which stays fixed.',{'Crank stations':121,'Peak contour error':'0.022 px'}],
          ['The scale has a satin blue finish. Oxide collects beside the screws and between the teeth where a finger cannot polish it away.',{'Screw head':'Ø8.6 mm','Slot depth':'0.76 mm'}]
        ]),
      view('desk','Desk','Cropped observatory gate','19:45 · lamp on',24,[.684,.283],
        'The room lights, eye, compositing and atlas remain fixed. This narrower lens gate reveals the lamp against the evening sky. Inspect the neck first, then move the detail to the band and weight.',[
          ['Each piece has its working position and the outer hem already has a hollow return.',{'Angle':'0°','Weight centre':'76 mm'}],
          ['The denser brass still carries the earlier finish. Look for changes in the reflected strips on the narrow bends.',{'Angle':'0°','Weight centre':'76 mm'}],
          ['The panel and bulb keep the same aim. A cream reflector meets the brass return around the opal bulb.',{'Angle':'0°','Weight centre':'76 mm'}]
        ])
    ],
    macros:[
      {id:'hem',label:'The rolled hem',file:'form/hem-c.webp',span:42,target:[441.4,235.1,-18.35],
        note:'In control C the star centres stand 0.15 mm proud. Look below the enamel for the dark seam where the brass curls back on itself.'},
      {id:'clutch',label:'The friction joint',file:'form/clutch-c.webp',span:43.5,target:[526,275.9,-40],
        note:'The tool slot has rounded end walls and a dark floor. Compare its brushed dome with the smaller seated bolts on either side of the stop.'},
      {id:'seat',label:'The socket shoulder',file:'form/seat-c.webp',span:59,target:[453.3,276,-76.8],
        note:'Fine circular tool marks run across the brass shoulders. A blue sleeve carries a 56-tooth grip with polished crests and darker roots.'}
    ],
    enamel:{
      pairs:[
        {label:'Shade band',control:'../review/hem-smooth.webp',trial:'../review/hem-fired.webp',
         note:'Follow the reflection at the left of the band. The pigment stays continuous between the two brass edges.'},
        {label:'Socket band',control:'../review/seat-smooth.webp',trial:'../review/seat-fired.webp',
         note:'The grip shields the enamel at its edges. Inspect the thin blue strips above and below the teeth.'}
      ],
      bolt:{file:'../review/bolt.webp',note:'A 12 mm field across the right stop. The slot is 0.29 mm wide with a floor 0.276 mm below the two shoulders.'}
    },
    optics:[
      {label:'Dawn · off',control:'../review/unlit-amber.webp',trial:'../review/unlit-cream.webp',
       note:'Both sources are at zero. Compare the lower curve of the glass to the matte reflector behind it. The original amber pigment makes the two read as one surface.'},
      {label:'Midnight · on',control:'../review/lit-amber.webp',trial:'../review/lit-cream.webp',
       note:'The glass and reflector follow the two existing emission settings. The reading panel and exposure stay fixed. The thin brass edge survives the bloom.'}
    ],
    sources:[
      {label:'Construction and measurements',href:'README.md'},
      {label:'Louis Poulsen · Spun shade',href:'https://www.louispoulsen.com/en/c/indoor-lighting/pendants/doo-wop-pendant'},
      {label:'Fabrika Edisona · 0.8 mm brass',href:'https://f-ed.com.ua/en/plafon-latun-d-120-1/'},
      {label:'Canadian Conservation Institute · Brass',href:'https://www.canada.ca/en/conservation-institute/services/conservation-preservation-publications/canadian-conservation-institute-notes/dezincification-brass.html'},
      {label:'PBRT · Reflection models',href:'https://www.pbr-book.org/4ed/Reflection_Models'},
      {label:'BYK · Orange peel and reflection',href:'https://media.byk-instruments.com/shop/Misc/Catalog/BYK-Gardner-Product-Catalog-2018.pdf#page=35'},
      {label:'Blender · Tangent',href:'https://docs.blender.org/manual/en/4.2/render/shader_nodes/input/tangent.html'},
      {label:'Blender · Principled BSDF',href:'https://docs.blender.org/manual/en/4.5/render/shader_nodes/shader/principled.html'}
    ]
  };
  if (typeof module !== 'undefined') module.exports = study;
  else window.LAMP_FORM = study;
})();
