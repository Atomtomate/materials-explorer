/* Classic scripts work from file://. Both the links and the downloadable
 * examples use complete documents from the project's three design engines. */
(() => {
  'use strict';
  function examples(cabinet, instrument, dial) {
    return [
      {
        id:'cabinet', title:'Music cabinet', topic:'Lighting',
        text:'Follow the reflection across the glass and the shadows under the drawer pulls as daylight gives way to lamplight.',
        alt:'Timber music cabinet with enamel moths, a star dial and two brass pulls',
        locked:'Shared handle alloy locked to brass', field:'scene.lighting',
        engine:cabinet, path:'', focus:'?part=scene&field=scene.lighting',
        values:{'dial.label':'Constellate'}, locks:['materials.hardware.alloy'],
        choices:[['window','Window','window'],['lamp','Lamp','lamp']]
      },
      {
        id:'cuff', title:'Wrist cuff', topic:'Gauge finish',
        text:'Switch the gauge from brass to nickel. The buckles stay brass because they use the cuff’s shared finish.',
        alt:'Round mechanical gauge reading 65% on a stitched leather cuff',
        locked:'Shared alloy locked to brass', field:'gauge.alloy',
        engine:instrument, path:'library/', focus:'?tool=finish&field=gauge.alloy',
        values:{'scene.host':'cuff'}, locks:['materials.alloy'],
        choices:[['brass','Brass',null],['nickel','Nickel','nickel']]
      },
      {
        id:'dial', title:'Volume dial', topic:'Rendering style',
        text:'See how the copper gears and the numbered scale read with flat bands of colour. Switch to physical shading to bring back the reflections.',
        alt:'Volume dial with a copper rim and exposed gears on either side',
        locked:'Trim alloy locked to copper', field:'view.style',
        engine:dial, path:'patterns/', focus:'',
        values:{'scene.light':'window','dial.detail':5,'trim.alloy':'copper'}, locks:['trim.alloy'],
        choices:[['print','Print','print'],['physical','Physical','physical']]
      }
    ].map(example => {
      const {id,engine,values,locks,field,choices} = example;
      const base = engine.create(values,locks);
      const variants = choices.map(([suffix,label,value]) => ({
        label, file:id+'-'+suffix+'.json', spec:engine.patch(base,{[field]:value})
      }));
      return {...example,variants};
    });
  }

  if (typeof module === 'object' && module.exports) {
    module.exports = examples;
    return;
  }
  const studio = '../../desk/materials/studio/';
  const dialog = document.querySelector('dialog');
  const template = document.getElementById('example');
  const gallery = document.getElementById('examples');
  // Keep the choices in this tab's history entry for reload and editor return.
  const selection = {...history.state?.constellate};
  const remember = () => history.replaceState({constellate:selection},'');

  function imageFor(example, variant) {
    const {id,alt,path} = example;
    const {spec,label} = variant;
    const file = id === 'cabinet' ? Studio.preview(spec) :
      id === 'cuff' ? InstrumentStudio.preview(spec) : Nocturne.resolve(spec).plate;
    if (!file) throw Error('Missing bundled preview for '+variant.file);
    const img = new Image();
    img.alt = alt+' · '+label;
    img.src = studio+path+file;
    return img;
  }

  // Cabinet photographs keep the two editable inscriptions in a separate layer.
  function lettering(spec) {
    const ns = 'http://www.w3.org/2000/svg';
    const layer = document.createElementNS(ns,'svg');
    layer.setAttribute('viewBox','0 0 1200 720');
    layer.setAttribute('aria-hidden','true');
    for (const label of Studio.labels(spec)) {
      const t = document.createElementNS(ns,'text');
      t.setAttribute('class',label.key.split('.')[0]);
      t.setAttribute('x',1200*label.x);
      t.setAttribute('y',720*label.y);
      t.setAttribute('font-size',1200*label.size);
      t.setAttribute('fill',label.color);
      t.setAttribute('text-anchor','middle');
      t.setAttribute('dominant-baseline','central');
      t.textContent = label.text;
      layer.append(t);
    }
    return layer;
  }

  examples(Cabinet,Instrument,Nocturne).forEach((example,n) => {
    const {id,topic,title,text,locked,engine,path,focus,variants} = example;
    const row = template.content.firstElementChild.cloneNode(true);
    const find = selector => row.querySelector(selector);
    row.id = id;
    find('.eyebrow').textContent = '0'+(n+1)+'   /   '+topic;
    find('h2').textContent = title;
    find('.description').textContent = text;
    find('.fixed span').textContent = locked;
    find('legend').textContent = title+' · '+topic;
    const frame = find('.frame');
    const edit = find('.edit');
    const save = find('.download');
    const photo = find('.photo');
    const images = variants.map(v=>imageFor(example,v));

    function show(i) {
      const {label,spec,file} = variants[i];
      selection[id] = file;
      frame.replaceChildren(images[i]);
      if (id === 'cabinet') frame.append(lettering(spec));
      edit.href = studio+path+engine.link(spec).replace('#',focus+'#');
      // Local file URLs can open JSON in a browser tab despite the download attribute.
      save.href = 'data:application/json;charset=utf-8,'+encodeURIComponent(JSON.stringify(spec,null,2)+'\n');
      save.download = file;
      edit.setAttribute('aria-label','Open in editor · '+title+' · '+label);
      save.setAttribute('aria-label','Save JSON · '+title+' · '+label);
      photo.setAttribute('aria-label','Enlarge '+title+' · '+label);
      photo.onclick = () => {
        dialog.querySelector('h2').textContent = title+' · '+label;
        dialog.querySelector('.large').replaceChildren(frame.cloneNode(true));
        dialog.showModal();
      };
    }

    const saved = Math.max(0,variants.findIndex(v=>v.file === selection[id]));
    variants.forEach((v,i) => {
      const label = document.createElement('label');
      const control = document.createElement('input');
      control.type = 'radio';
      control.name = id;
      control.value = v.file;
      control.checked = i === saved;
      control.addEventListener('change',()=>{
        show(i);
        remember();
      });
      const name = document.createElement('span');
      name.textContent = v.label;
      label.append(control,name);
      find('fieldset').append(label);
    });
    gallery.append(row);
    show(saved);
    const concepts = find('.concepts');
    concepts.setAttribute('aria-label', title+' concepts');
    for (const key of DesignConcepts.examples[id].concepts) {
      const link = document.createElement('a');
      link.href = studio+'concepts/index.html#concept='+key;
      link.textContent = DesignConcepts.byId.get(key).title;
      concepts.append(link);
    }
  });
  document.addEventListener('click',e=>{
    if (e.target.closest('a:not([download])')) remember();
  });
  window.addEventListener('hashchange',remember);
  dialog.addEventListener('click',e=>{ if (e.target === dialog) dialog.close(); });
})();
