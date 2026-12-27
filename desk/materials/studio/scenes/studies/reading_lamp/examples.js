// The same flat records drive the offline viewer and the native plate renderer.
(function (root) {
  'use strict';
  const base = {angleDeg:0, shade:'bell', finish:'brass', reachMm:76};
  const cards = {
    atlas: ['Atlas', {}, 'The short arm brings the counterweight inside the window. At the middle setting the lamp keeps the original aim.'],
    original: ['Fixed', null, 'The original lamp carries a long straight rod, a plain hinge and a spherical weight.'],
    raised: ['Raised', {angleDeg:-12}, 'Raise the bell to throw light across the gutter. The counterweight drops towards the column.'],
    lowered: ['Lowered', {angleDeg:12}, 'Lower the bell over the right leaf. The counterweight rises and moves away from the stem.'],
    jade: ['Jade', {finish:'jade'}, 'Green enamel quiets the ribs. Look for the pale reflection that crosses the shoulder.'],
    ink: ['Ink', {finish:'ink'}, 'Blue enamel joins the waist and crown into one dark silhouette. The rolled edge catches the light.'],
    dome: ['Dome', {shade:'dome'}, 'A fuller shoulder lifts the widest part of the reflection. The aperture and the socket stay put.'],
    cone: ['Cone', {shade:'cone'}, 'The straight taper carries the highlight down the wall. The opening and the pressed crown stay put.'],
    short: ['70 mm', {reachMm:70}, 'Slide the weight inwards by 6 mm. More of the end rod projects past the weight.'],
    long: ['82 mm', {reachMm:82}, 'Slide the weight outwards by 6 mm. The locknut follows it towards the end cap.']
  };
  const labels = {
    profile: ['Lamp', 'Follow the curve from the shade to the pivot. Try the smaller widths to see which details still read.'],
    pivot: ['Pivot', 'Watch the red index travel between the two brass shoulders. The centre screw holds the friction stack.'],
    shade: ['Shade', 'Keep the rolled edge in view while changing either the metal profile or its finish.'],
    socket: ['Socket', 'With the shade removed on the inspection bench, follow the glass from the bulb up to the socket.'],
    foot: ['Foot', 'A flared pedestal meets the table on the same circular seat. The small red cap is a push switch.'],
    beam: ['Beam', 'Midnight with the lamp on. The reading panel turns with the shade. Coordinates mark its central ray on the curved page.'],
    dawn: ['Dawn', 'First light, 06:15. With the lamp off, compare the two silhouettes against the window.'],
    night: ['Night', 'Midnight, 00:00. With the lamp on, compare the rim, the counterweight and the pool of light.']
  };
  const room = ['atlas','original'];
  const shades = [...room,'dome','cone','jade','ink'];
  const poses = ['raised','lowered'];
  const examples = {
    profile:[...room,...poses,...shades.slice(2),'short','long'],
    pivot:[...room,...poses], shade:shades, socket:room, foot:room, beam:['atlas',...poses], dawn:room, night:room
  };
  const notes = {
    pivot:{
      atlas:'The red tongue is centred. Below, the fixed tip points to the red diamond. Each gold division spans 4°.',
      raised:'The tongue meets the right shoulder. The scale turns until one silver bar reaches the fixed tip at six o’clock.',
      lowered:'The tongue meets the left shoulder. The opposite silver bar reaches the tip. The screw slot holds its angle.',
      original:'A flat cap gives the original elbow a centre. There is no travel indicator or stop.'
    },
    shade:{
      atlas:'Fine turning lines cross the reflection on the flutes. Gilt stars sit above the rolled edge. The lining shares the shell.',
      original:'The first shade uses separate metal and lining meshes. Its bulb floats about 16 mm below the socket.'
    },
    socket:{
      atlas:'A short offset neck takes up the gap without shifting the optical centre. The brass nut under the crown holds the shade.',
      original:'The original globe stops short of its holder. The centre of the bulb is offset from the shade axis.'
    },
    foot:{
      atlas:'A dark recess separates the fasteners and the garnet button from the flared centre. The room clock still controls power.',
      original:'The first foot rises straight from the broad brass casting to a small collar.'
    },
    beam:{
      atlas:'The central ray meets the spiral page. Both the lamp centre and the area source match the fixed study.',
      raised:'At the upper stop the beam crosses the spine onto the constellation page.',
      lowered:'At the lower stop the central ray moves towards the outer edge of the spiral page.'
    },
    dawn:{
      atlas:'The shorter arm clears the edge of the picture. The navy waist traces the opening against the bright sky.',
      original:'The long arm runs through the edge of the frame. The weight sits outside the picture.'
    },
    night:{
      atlas:'The lit lining follows the rolled rim. The casting and weight remain visible against the deep blue of the window.',
      original:'The same source illuminates the same atlas. Look at the bright underside of the shade and the cut-off rod.'
    }
  };
  function stats(view, id, fields) {
    if (view === 'beam') {
      const [page,hit] = {raised:['Left','212.1, 44.5, 96.2'],atlas:['Right','307.9, 43.9, 53.9'],lowered:['Right','371.6, 31.7, 36.2']}[id];
      return {'Arm':fields.angleDeg+'°','Page':page,'XYZ · mm':hit};
    }
    if (['dawn','night'].includes(view)) return {'Source':view==='dawn'?'Off':'On','Lens':'37.68 mm','Exposure':'+1 EV'};
    if (view === 'foot') return {'Foot':'Ø 104 mm','Seat':'Ø 98 mm','Saucer gap':'22.77 mm'};
    if (view === 'socket') return {'Glass':'Ø 28 mm','Centre height':'233 mm','Gap':fields?'0 mm':'≈16 mm'};
    if (!fields) return {'Arm':'Fixed','Hinge':'Ø 30 mm','Foot':'Ø 104 mm'};
    if (view === 'pivot') return {'Arm':fields.angleDeg+'°','Travel':'24°','Bore':'Ø 8 mm'};
    if (view === 'shade') return {'Shape':fields.shade,'Finish':fields.finish,'Rim':'Ø 108.44 mm'};
    return {'Arm':fields.angleDeg+'°','Reach':fields.reachMm+' mm','Finish':fields.finish};
  }
  const views = Object.entries(examples).map(([id, names]) => ({
    id, label:labels[id][0], description:labels[id][1],
    frames:names.map(key=>{
      const [label, patch, fallback] = cards[key];
      const settings = patch && {...base,...patch};
      return {id:key, label, file:id+'-'+key+'.webp', settings, note:notes[id]?.[key]||fallback, stats:stats(id,key,settings)};
    })
  }));
  const book = {defaultId:'atlas',views};
  // Inspection-only controls. There is deliberately no component recipe for
  // a bench light or a replacement of individual material slots.
  for (const [view,id,label,method,note,change] of [
    ['shade','unbanded','Bare bands','hierarchy',
      'The two blue bands take the same spun brass as their surroundings. Watch the gilt stars disappear into the reflection.',
      'Brass bands'],
    ['pivot','clean','Clean','wear',
      'The contact trim and steel keep their fine tooling marks. Check the seats beneath the two small screws against the worn brass on Atlas.',
      'No deposits'],
    ['pivot','nostrip','No strip','specular',
      'The bench strip is off. Look at where the screw slot meets the steel and at the index between the shoulders.',
      'Strip off']
  ]) {
    views.find(v=>v.id===view).frames.push({id,label,file:view+'-'+id+'.webp',settings:null,
      diagnostic:true,method,note,stats:{'Test':method,'Change':change,'Arm':'0°'}});
  }
  // Projection from the beam camera, centre of the light to the first sheet hit.
  const rays = {
    raised:[[.61887,.21373],[.35750,.76189]],
    atlas:[[.63179,.25091],[.48390,.70396]],
    lowered:[[.65065,.28328],[.56973,.69810]]
  };
  for (const f of views.find(v=>v.id==='beam').frames) f.ray=rays[f.id];
  if (typeof module === 'object' && module.exports) module.exports = book;
  else root.LAMP_STUDY = book;
})(globalThis);
