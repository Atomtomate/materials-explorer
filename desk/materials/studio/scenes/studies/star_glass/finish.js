// Classic script for file:// use. A is the left control, B the right comparison.
(() => {
  const crop = {width:896, height:640, samples:24, sharedSeed:true};
  window.FINISH_TRIALS = [
    {
      name:'Register', title:'Check the whole register',
      control:'plates/fired-register18.webp', revised:'plates/register18.webp',
      labels:['Fired', 'Revised'], width:1584, height:1152, samples:12, sharedSeed:true,
      method:'Drag the divider or switch between A and B. The closer views isolate changes around 40°.',
      note:'Follow the brass rim past the numeral, then check the gap between the vermilion pointer and the black zero stroke.'
    },
    {
      ...crop, name:'Roughness', title:'Spread the reflection',
      control:'plates/finish-fired.webp', revised:'plates/finish-rough.webp',
      labels:['Fired', 'Rougher'],
      method:'B increases the roughness of the reflective lobes by 0.125. The profile and room lighting stay fixed.',
      note:'The white rolls soften, but the blue still looks flat. At 42.5° the shoulder and centre differ by less than one brightness level on a 0–255 scale.'
    },
    {
      ...crop, name:'Light', title:'Trace the highlight',
      control:'plates/finish-fired.webp', revised:'plates/finish-fired-strip.webp',
      labels:['Room', 'Room + strip'], lighting:true,
      method:'Only this test changes the lighting. Both views show the same profile and finish.',
      note:'Switch from A to B. The strip brightens the brown band on the rim and casts a broad reflection across 40°.'
    },
    {
      ...crop, name:'Profile', title:'Curve the reading surface',
      control:'plates/finish-fired.webp', revised:'plates/finish-rolled.webp',
      labels:['Fired', 'Rolled lip'],
      method:'B adds a 0.366 mm rise behind the numbers and a 0.115 mm scoop between the polished beads. Both finishes and lights stay fixed.',
      note:'A broad reflection emerges above 40°. The shoulder and centre now differ by 21 brightness levels at 42.5°.'
    },
    {
      ...crop, name:'Glaze', title:'Keep the rolled edge',
      control:'plates/finish-rolled.webp', revised:'plates/finish-glaze.webp',
      labels:['Rolled lip', 'New finish'],
      method:'The same curved form carries a polished coat over a silver ground in B. Two sets of normals let the light reveal the buried turning and the smooth outer glaze.',
      note:'Look below the white rim. The broad highlight holds up on a phone. Enlarge the view to see finer lines running along the arc.'
    },
    {
      ...crop, name:'Inlays', title:'Catch the diamond edge',
      control:'plates/finish-glaze.webp', revised:'plates/finish-final.webp',
      labels:['Flat pin', 'Cut shoulders'],
      method:'Both sides keep the same blue surface. B cuts four shoulders into each small gold pin and softens reflections at the edge of the pale numerals.',
      note:'Follow the small gold mark at upper right. Its reflection should turn once at each face. Check that the open centres of 4 and 0 stay clear.'
    },
    {
      name:'Vernier', title:'Seat the travelling rule',
      control:'plates/glaze-register18.webp', revised:'plates/register18.webp',
      labels:['First glaze', 'Finer carrier'], width:1584, height:1152, samples:12, sharedSeed:true,
      method:'Inspect the lower right screw. B uses a finer tool finish on the carriage and a 0.178 mm rise under the three small figures.',
      note:'The highlight passes just below the ticks. The pointer still clears the zero line by 0.25 mm.'
    }
  ];
})();
