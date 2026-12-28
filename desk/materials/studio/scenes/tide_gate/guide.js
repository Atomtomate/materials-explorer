/* Reading order and sight lines. Measurements come from the component reports. */
((data)=>{
  if(typeof module==='object'&&module.exports) module.exports=data;
  else globalThis.GateGuide=data;
})({
  watches:{
    dawn:{name:'Dawn',symbol:'rise',chapter:'First passage',
      observe:'Follow the gold reflection between the buoys. Under the signal, the same low sun catches a strand of cotton.'},
    day:{name:'Day',symbol:'sun',chapter:'Sounding the channel',
      observe:'Look past the striped staff. The edge of each submerged step loses contrast as the stone descends.'},
    night:{name:'Night',symbol:'moon',chapter:'Second watch',
      observe:'The nearer tower sends an amber beam across the gap. A blue-white beam points back from the farther shore.'}
  },
  circuits:[
    ['Star','Compass star','Ice blue on ivory','star','#93d6ff',22.4,32.6],
    ['Pilot','Gauge panel','Sight glasses and work lamp','lamp','#ffbd6a',24.3,66.1],
    ['Cabin','Ferry cabin','Amber below the sails','sail','#f39762',61.2,59.7],
    ['Buoys','Channel buoys','Three amber markers','buoy','#ffd591',91.7,56.5],
    ['Beam','Gate light','Blue over the sea smoke','gate','#8bdae5',69.95,37.3],
    ['Near','Near tower','Gold beam at 123 m','tower','#f1b269',74.2,40.8],
    ['Far','Far tower','Cool beam at 194 m','tower','#a9cbff',80.8,44.0],
    ['Watch','Observatory','Windows below the dome','dome','#ffca87',35.7,16.3]
  ],
  stops:{
    air:{short:'Sea smoke',number:'01',symbol:'mist',position:[65.8,49.5],
      question:'When does mist hide a boat?',look:'Follow the dark rail just below the cabin lights. Compare it with the white stripe on each marker.',
      start:['control','field'],tile:'field',benches:['airlight','extinction','phase','condensation'],
      pairs:[['Drift','control','field'],['Direction','control','angle'],['Height','control','height'],
        ['Clear air','clear','field'],['Night beam','unlit','beam']]},
    sky:{short:'Cloud and sunlight',number:'02',symbol:'sun',position:[85.7,14.4],
      question:'Does a bright cloud let more light through?',look:'Watch the shadow in the largest billow. Then close the gap where sunlight reaches the water.',
      start:['single','open'],tile:'context',benches:['clouds','phase','airlight'],
      pairs:[['Scattering','single','open'],['Opening','open','closed'],['Self-shadow','unshadowed','single'],
        ['Clear sky','clear','open']]},
    water:{short:'Tidal shelf',number:'03',symbol:'waves',position:[83.1,88.3],
      question:'How far down can we read the steps?',look:'Trace the blue rim from the shallowest landing into the harbour. The pale streak under the spring is a separate test.',
      start:['control','still'],tile:'field',benches:['water','transmission','extinction'],
      pairs:[['Depth','control','still'],['Ripples','still','field'],['Aeration','quiet','spring'],
        ['Pure water','control','pure'],['Tint','pure','mouth'],['Scattering','loss','still'],['Later phase','field','drift']]},
    glass:{short:'Crown glass',number:'04',symbol:'glass',position:[12.3,22.9],
      question:'Can a faceted globe keep a scale legible?',look:'Read the smallest dark bars through the centre. Look for a second edge on the ticks at the right shoulder.',
      start:['cut','film'],tile:'field',benches:['transmission','absorption','frost'],
      pairs:[['Coating','cut','film'],['Shoulder cuts','control','cut'],['From the side','angle-bare','angle-field'],
        ['Dew','edge-dry','edge-wet'],['Whole shell','control','field']]},
    signal:{short:'Compass star',number:'05',symbol:'star',position:[23.3,34.4],
      question:'Is the star lighting the ivory?',look:'Watch the inward curve of the crescent. A bright point tells less than its effect on a surface beside it.',
      start:['control','field'],tile:'field',benches:['emission','bloom','fluorescence','afterglow'],
      pairs:[['Illumination','control','field'],['Bloom','bloom-fine','bloom-wide'],['Switch off','pump','cut'],
        ['Persistence','five','minute']]},
    fluids:{short:'Working fluids',number:'06',symbol:'levels',position:[29.2,66.3],
      question:'Can we read both liquid levels?',look:'Start with the meniscus in the narrow tube. Check the nearest scale mark, then compare the air bubbles in the oil.',
      start:['off','field'],tile:'field',benches:['absorption','transmission','frost','water'],
      pairs:[['Pilot','off','field'],['Dyes','control','field'],['Meniscus','flat','field'],
        ['Air pockets','solid','field'],['Side view','field','angle']]},
    dust:{short:'Dry signal locker',number:'07',symbol:'louvre',position:[21.4,86.9],
      question:'Which flecks come from the rope?',look:'Look just above the brass brake, to the right of the winding drum. Close the louvre. A few fibres still catch light through the front.',
      start:['closed','field'],tile:'field',benches:['dust','phase','extinction'],
      pairs:[['Louvre','closed','field'],['Fine dust','control','air'],['Fibres','air','field'],
        ['Shaded fibres','closed-air','closed'],['New seed','field','repeat']]}
  },
  decisions:{
    air:{
      title:'Keep the mist low along the cliff',
      why:'Bending the mist away from the hull keeps the bow and the nearer tower distinct. With the gate lamp off at dawn, local hull contrast rose from 0.641 to 0.922.',
      limit:'The lower bank costs 0.052 stops of contrast beside the nearest lamp at night. The beam between the towers survives. Keep any higher fog as a separate experiment.',
      proof:['detail=drift-night&zoom=lamp','Follow the amber lamp']
    },
    sky:{
      title:'Keep the repaired cloud shells',
      why:'Two cloud boundaries met in the night sky and let through a false stripe of starlight. With the same density in trimmed shells, transmission there fell from 81.7% to 44.9%. The independent estimate was 44.9%.',
      limit:'The gap opens the sky at a cost. Brass on dark blue loses some of its silhouette. Keep the solar path open when adding texture to the lower edge.',
      proof:['study=sky','Follow the shadow']
    },
    water:{
      title:'Shield the lamp below the water',
      why:'A louvred opal light restores blue to the two lowest treads. The open hood puts more light on the stone but hides the step edges. The indigo glaze stays visible from above.',
      limit:'From the low dock I still cannot trace the entire top step. Keep the four-depth survey separate from the wide view. The daytime lamp contributes no light.',
      proof:['detail=lamp-return&zoom=slot','Switch the submerged lamp']
    },
    glass:{
      title:'Keep the blue backing and the small return',
      why:'All 30 marks survive the 55° shoulders. In a blind comparison I preferred the quieter blue backing at every hour. At dawn one return per octant adds a small bright catch on the right.',
      limit:'The two other reviewers preferred the quieter reflection on clear glass at night. The tiny bright point is sensitive to the sun angle and position of the rail.',
      proof:['detail=globe-dawn&zoom=eastreturn','Catch the morning sun']
    },
    signal:{
      title:'Judge the star by the ivory',
      why:'In the ninth harbour the star sends 2.04 times as much blue to the near ivory marks as to the far ones at night. The same light group contributes zero in daylight.',
      limit:'Keep the larger jewel. Its daylight silhouette needs its own test. The painted emission model cannot identify a fluorescent compound.',
      proof:['study=signal','Switch the star']
    },
    fluids:{
      title:'Keep the curved backing',
      why:'The narrower tube loses its colour off axis. Bringing the backing around the glass restores both levels in the left view. A heavy sleeve darkens them again.',
      limit:'Compare a smooth insert with the brighter slotted one. Look at the top of the oil and the roundness of its bubbles before choosing the finish.',
      proof:['detail=cartridge','Read from the left']
    },
    dust:{
      title:'Keep the irregular fibres',
      why:'The shutter removes about 86% of the light in the shaft. With the original size variation, an occasional larger tuft gives the air depth. Uniform sizes make small flecks easier to count on a small print.',
      limit:'Keep a fixed angular aperture when comparing resolutions. At matched area the same 26 of 31 centres pass the integrated-light test.',
      proof:['detail=locker&marks=203','Find the large tuft']
    }
  },
  sections:{
    glass:[['By the pivot',['globe','globe-dawn','globe-night']],['Shoulder angle',['cuts','shoulder']]],
    sky:[['Reflected sky',['sky-light','sky-light-dawn','sky-light-night']]],
    air:[['At the waterline',['bank','drift-dawn','drift-night']]],
    signal:[
      ['Light on the landing',['launch','petals','departure','cleat','clock']],
      ['Inside the camera',['lens','lens-dawn']]
    ],
    water:[
      ['What reaches the stone',['direct','routes','passage','sight','return','length']],
      ['Absorption checks',['manifold','manifold-lamp','crossing','crossing-dawn','crossing-night']],
      ['What reaches the eye',['glare','patterns','shallows','shelter','airship']],
      ['Geometry and colour',['turn-day','turn-dawn','turn-shelf','indigo','indigo-close','approach']],
      ['Light under water',['lamp-return','inspection','inspection-dawn']],
      ['Water in motion',['coast','coast-dawn','coast-night','lee','lee-shift']],
      ['Original landing',['spacing','count','reversal']]
    ]
  },
  concepts:{
    extinction:'Light loss',airlight:'Airlight',phase:'Direction of scatter',dust:'Dust',
    condensation:'Condensation',clouds:'Inside a cloud',absorption:'Coloured glass',
    transmission:'Refraction',frost:'Frosted glass',water:'Deep water',emission:'Emission',
    bloom:'Bloom',fluorescence:'Fluorescence',afterglow:'Afterglow'
  },
  paintings:[
    ['first-light','First light','A working port under the rings. The large celestial gate echoes the brass circles of the signal.'],
    ['water-and-glass','Water and glass','The spring, sight glasses and submerged stairs introduce several light paths in a single view.'],
    ['dawn-art','Dawn','The towers face each other across low sea smoke. Their lamps are still burning.'],
    ['day-art','Day','The local lights have gone out. Sunlight reveals the shoal below the surface.'],
    ['night-art','Night','The compass star, cabin windows and lamps mark three different distances.']
  ]
});
