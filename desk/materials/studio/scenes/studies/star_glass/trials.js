// Each row names a pair of existing full-size, native Cycles renders.
(() => {
  const fine = 1537314, old = 567524;
  const room = (name,title,a,b,method,finding) => ({
    name, title, width:528, height:432, samples:32,
    counts:[a==='checkpoint'?old:fine, fine],
    control:'plates/physics-detail-'+a+'.webp', revised:'plates/physics-detail-'+b+'.webp',
    method:'06:15 · 1,280 px room camera. '+method, finding
  });
  const grip = (name,title,a,b,method,finding) => ({
    name, title, width:888, height:592, samples:40,
    counts:[a==='checkpoint'?old:fine, fine],
    control:'plates/physics-knurl-'+a+'.webp', revised:'plates/physics-knurl-'+b+'.webp',
    method:'7.8 mm field on one raised ridge of the winding head. '+method, finding
  });
  window.PHYSICAL_TRIALS = [
    room('Mesh density','How round is the shoulder?', 'checkpoint','density',
      'The same shaders cover both versions. The revised mesh samples the curved parts more finely and preserves the 32 main cut panels per row.',
      'The upper silhouette differs from a projected sphere by at most 0.159 px on the left and 0.014 px on the right at the sampled angles. Even with that improvement, the room views look much alike. The bright centre stays flat.'),
    grip('Grip shape','Can you see extra geometry at the bench?', 'checkpoint','density',
      'The grip alone changes from 3,520 to 11,320 triangles with the same gilding. The ends and central flare keep their dimensions.',
      'On the left, the bright reflection stops on a hard line. It rolls across the ridge on the right. More segments also smooth the lower silhouette, though short flats remain deep in the groove.'),
    grip('Tool marks','Which way did the tool move?', 'density','metal',
      'The finer geometry stays fixed. The right view replaces the old uneven gilt with a finish aligned to the actual spindle.',
      'The old highlight has an irregular hammered texture. The new one reveals fine grooves running around the barrel. Follow them into the darker metal below the ridge.'),
    room('Glass wall','What does the window reflect?', 'density','refraction',
      'The same star power and sky sit behind both walls. The right view uses a refracting glass surface, an absorbing wall about 5 mm thick and an air cavity.',
      'Look for a second reflection beside the gold line on the right. The rim turns a deeper blue, but a bright rectangle of window glare obscures the upper constellation. I kept this failed pass to show the trade-off.'),
    room('Coating','Keep the cut planes bright', 'refraction','coating',
      'Only the low-index film changes. The clear face has a 111.8 nm film on the right. Both sides retain the same bare polished shoulders.',
      'Below the upper gold figure the reflected window falls from 168 to 66 on a 0–255 brightness scale. The lower-right shoulder still catches the brass band.'),
    room('Assembly','The whole optical pass','checkpoint','combined',
      'This comparison includes finer geometry, refracting glass, the coating, a less luminous backing, two opal lights and turned metal. It precedes the final scale work.',
      'The two white discs give way to a cold core and a warmer companion. The window sits over the sky and the lower facets are darker. The wide view still needs the close camera to read tenths.')
  ];
})();
