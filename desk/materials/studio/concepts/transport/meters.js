/* Display the readings gathered from the untouched EXR files. The path-
 * length and clock tools calculate models separately from rendered values. */
(() => {
  'use strict';
  const E = BenchEvidence, R=E.readings, F=E.frames;
  const pct = n=>(100*n).toFixed(1)+'%';
  const num = n=>n.toFixed(3);
  const mark = (id,name)=>R[id].marks[name].Y;
  const row = (a,b,marks)=>marks.map(([label,key])=>[label,num(mark(a,key)),num(mark(b,key))]);
  const valve = [['Behind curl','veil'],['Cup lip','mouth'],['To the left','background']];
  const star = [['Lit paper','lit'],['In shadow','shadow'],['Beside shadow','outside']];
  const cloud = [['Core','core'],['Underside','base'],['Upper edge','edge']];
  const sample = [['Ordinary','refTop'],['Prompt','promptTop'],['Stored','storedTop']];
  const air = [['Near','nearDark'],['Middle','midDark'],['Far','farDark']];
  const Y = rgb=>rgb[0]*.2126+rgb[1]*.7152+rgb[2]*.0722;
  const chart = [['Open',.5-126/414,.5],['II',.5,.5],['III',.5+126/414,.5]];
  const regions = (id,marks)=>marks.map(([label,key])=>[label,...F[id].parameters.marks[key]]);
  const power = tag=>F[tag].parameters.response[2];
  const bulk = 'For each path, subtract the black surround from the central white patch. Divide by the equivalent difference on the open chart. Compare this with exp(−aL) using absorption a per metre and length L in metres. The three narrow wavelength samples are illustrative RGB inputs.';
  const physical = 'The readings use the untouched scene-linear Combined pass. Y is the weighted sum of linear RGB with weights 0.2126, 0.7152 and 0.0722. It is relative to this scene, not a reading in lux.';
  const rowContrast = i=>['Near','Middle','Far'].map((l,k)=>[l,pct(R[i[0]].contrast[k]),pct(R[i[1]].contrast[k])]);
  const airProof = 'Contrast is (bright − dark) / (bright + dark) using two patches on each marker. The meter shows the dark patches. The stars themselves are the bright reference.';
  const map = {
    extinction: () => ({
      heads:['Cell','Direct','A · black','B · black'],
      rows:['0.6 m','1.2 m'].map((l,i)=>[l,pct(R.sink.direct[i][0]),
        ...['sink','veil'].map(id=>num(Y(R[id].patches[i+1].black)))]),
      unit:'Model · camera Y',points:chart,
      note:'The calculated direct fraction is the same in A and B. The last two columns measure the dark surround that the camera actually sees.',
      method:'Use exp(−0.85L) for both cells, with L in metres. Read the dark annulus around the white centre. Light from elsewhere can reach this ring through scattering. '+physical
    }),
    airlight: () => ({
      heads:['Marker','Clear air','Mist'],rows:rowContrast(['dry','mist']),unit:'Local contrast',
      points:regions('mist',air),note:'Each value compares the bright star with a dark patch on the same face.',
      method:airProof+' '+physical
    }),
    phase: () => ({
      heads:['Dark field','Even','Forward'],rows:row('mist','forward',air),unit:'Linear Y',
      points:regions('mist',air),note:'The meter follows the same three dark patches. Bright stripes between them can change independently.',
      method:'The phase function changes the probability of light scattering into each direction. Density and path length are unchanged. '+physical
    }),
    dust: () => ({
      heads:['Fleck','First seed','Repeat'],unit:'Change in Y',
      rows:E.spots.slice(0,3).map((q,i)=>['0'+(i+1),'+'+num(q.gain),(q.repeat>=0?'+':'')+num(q.repeat)]),
      points:E.spots.slice(0,3).map(({x,y},i)=>['0'+(i+1),(x+.5)/E.size[0],(y+.5)/E.size[1]]),
      note:'Three of the six strongest separated increases in the first pair. Read the same 3 × 3 patches again under a fresh sampling seed.',
      method:'Choose separated patches using only the first pair. Subtract the clear-of-flakes reading from the flake reading in each pair. The repeat uses seed '+E.repeatsSeed+' with identical flake geometry. This selection does not estimate the number of visible particles. '+physical
    }),
    condensation: () => ({
      heads:['Position','Still air','Droplets'],rows:row('still','steam',valve),unit:'Linear Y',
      points:regions('steam',valve),note:'Watch the patch behind the rising curl. The rim and the open space to the left serve as controls.',
      method:'A three-dimensional noise field controls the droplet density. The model adds scattering only. Compare against the same area light with the volume removed. '+physical
    }),
    clouds: () => ({
      heads:['Patch','One','Up to eight'],rows:row('single','bank',cloud),unit:'Linear Y',
      points:regions('single',cloud),note:'The path limit is a maximum. Different rays can scatter different numbers of times.',
      method:'Seven overlapping density lobes and two scales of noise build one cloud. Only the volume bounce budget changes. Compare the projected centre and underside, then the edge. '+physical
    }),
    absorption: () => ({
      heads:['Glass path','650 nm','550 nm','450 nm'],unit:'Internal fraction',
      rows:['window','lowiron'].flatMap((key,i)=>R[key].observed.map((rgb,j)=>
        [(i?'Low Fe':'Std')+' · '+(j?60:6)+' mm',...rgb.map(pct)])),points:chart,
      note:'Open on the left, 6 mm in the middle and 60 mm on the right. The extra globe view uses a different, designed tint at 5 and 20 mm.',
      method:'For the window samples, a = 4πk / λ using Rubin’s tabulated imaginary index k and wavelength λ in metres. '+bulk
    }),
    transmission: () => ({
      heads:['Plate','Crown','Flint'],unit:'Index only',
      rows:[['Face reflection',...[R.crown,R.flint].map(q=>pct(q.oneFace))],
            ['Straight view',...[R.crown,R.flint].map(q=>pct(q.plate))],
            ['Side shift',...[R.crown,R.flint].map(q=>q.shiftMm.toFixed(2)+' mm')]],points:chart,
      note:'First row calculated for one interface at normal incidence. The next two rows use the straight and tilted plates in the rendered image.',
      method:'Use ((n−1)/(n+1))² for one face in air. The two-face reading includes the surroundings. Locate the longest bright chord through the right disc. Snell’s law predicts shifts of '+R.crown.predictedMm.toFixed(2)+' and '+R.flint.predictedMm.toFixed(2)+' mm for these plates.'
    }),
    frost: () => ({
      heads:['Test','Smooth','Frosted'],unit:'Centre chart',
      rows:[['Line contrast',pct(R.crown.lineContrast),pct(R.frost.lineContrast)],
            ['White patch',num(Y(R.crown.patches[1].white)),num(Y(R.frost.patches[1].white))]],
      points:[['Rules',.5-23/414,.5],['Disc',.5,.5],['Rules',.5+23/414,.5]],
      note:'Signed contrast compares twelve line positions with their gaps. Near zero, a slightly brighter gap can give a negative reading. The second row measures the central white patch.',
      method:'Measure the middle chart at normal incidence. Compute (bright − gap) / (bright + gap) at each line before averaging. A disordered edge can lose contrast while passing light. '+physical
    }),
    water: () => ({
      heads:['Path','650 nm','550 nm','450 nm'],unit:'Internal fraction',
      rows:[['Open','100%','100%','100%'],...R.water.observed.map((rgb,i)=>[i?'10 m':'1 m',...rgb.map(pct)])],
      points:chart,note:'The red, green and blue channels are proxies for three measured wavelengths. They are read before any display processing.',
      method:bulk
    }),
    emission: () => ({
      heads:['Paper patch','Off','On'],rows:row('unlit','beacon',star),unit:'Linear Y',
      points:regions('beacon',star),note:'The fin blocks part of the light. The shielded and open patches on the right are close together on the same paper.',
      method:'Measure the same three regions in both frames. Repeat with seed '+E.repeatsSeed+'. The on-minus-off increase beside the shadow on that repeat is '+
        num(E.again.beacon.marks.outside.Y-E.again.unlit.marks.outside.Y)+'. '+physical
    }),
    bloom: () => ({
      heads:['Measure','Untreated','Bloom'],unit:'One source frame',
      rows:[['Ring · 0–255',...E.halo.codes.map(v=>v.toFixed(1))],
        ['Paper input Y',num(mark('beacon','lit')),num(mark('beacon','lit'))]],
      points:regions('beacon',[['Source','bead'],['Paper','lit']]),
      note:'The first row measures the processed picture. The second is the same input pixel region, before the two outputs diverge.',
      method:'Take the mean weighted sRGB code in a ring 3.8–5.4% of the frame width from the bead centre. It measures the visible effect only. The paper Y measurement comes from the original linear file.'
    }),
    fluorescence: () => ({
      heads:['Upper tip','Reflected','Response'],rows:row('blue','excited',sample),unit:'Linear Y',
      points:regions('blue',sample),note:'The left star is the control. Blue light reaches the upper halves. A nearby surface can pick up reflected green.',
      method:'A narrow-angle blue source and a physical flag set the illumination. A keyed RGB term on the two exposed tips illustrates conversion. '+physical
    }),
    afterglow: () => ({
      heads:['Upper tip','Just off','12 s later'],rows:row('release','later',sample),unit:'Linear Y',
      points:regions('release',sample),note:'Light recorded by the camera includes reflected light. The decay clock below shows only the programmed emission.',
      method:'After 12 s the added strength falls from '+power('release').toFixed(1)+' to '+power('later').toFixed(1)+' in the illustrative model. '+physical
    })
  };
  globalThis.BenchMeters = {read:id=>map[id](),pct};
})();
