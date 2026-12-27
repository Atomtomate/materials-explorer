window.LAMP_FINISH = {
  camera:'18× · 88 × 66 room pixels',
  samples:12,
  focus:[.545,.568],
  lights:[
    {id:'dawn',label:'Dawn',note:'06:15 with the lamp off. The window and sky reflect in both surfaces.'},
    {id:'rake',label:'Raking light',note:'The same room with one 15 × 265 mm strip. Look just to the left of the first pale dot.'}
  ],
  finishes:[
    {id:'current',label:'Straight',note:'A straight enamel field, fine orange peel and a pale lining. This is the control.'},
    {id:'rough',label:'Rougher',note:'Add 0.095 to both roughness inputs on the band and bell. Leave all else fixed.'},
    {id:'formed',label:'Lips',note:'Raise two polished borders. Separate the glaze from the blue ground and vary the brass buffing.'},
    {id:'pooled',label:'Crown',note:'Raise the centre of the blue by 0.255 mm and carry the gilt with it. Keep the same finishes.'},
    {id:'coined',label:'Facets',note:'Keep the curved field. Cut sixteen reflecting faces into each star, leaving the dots and diamonds smooth.'},
    {id:'earlier',label:'Early',note:'Earlier shared room, before the pale lining. A historical reference with other objects also revised.'},
  ],
  frames:[
    {light:'dawn',finish:'earlier',file:'../../inventory/proofs/lamp-hem-early.webp'},
    ...['current','rough','formed','pooled','coined'].map(finish=>({
      light:'dawn',finish,file:'evidence/finish/dawn-'+finish+'.webp'
    })),
    ...['current','formed','pooled','coined'].map(finish=>({
      light:'rake',finish,file:'evidence/finish/rake-'+finish+'.webp'
    }))
  ],
  findings:'Extra roughness softened the reflected window on the brass. The blue stayed almost even between the bright stars. A shallow crown bends the window across the band, leaving a dark blue shoulder and a second warm reflection near the lower edge.'
};
