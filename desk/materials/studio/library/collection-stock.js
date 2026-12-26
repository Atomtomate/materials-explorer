/* Design library stock, derived from the editors' own versioned catalogues.
 * Source studies are attribution links. They never become assignments. */
(function(root,factory){
  if(typeof module==='object'&&module.exports)module.exports=factory;
  else root.CollectionStock=factory;
})(globalThis,(()=>{
  'use strict';
  const original='cabinet-editor';
  const sourceURL=id=>'../catalog/index.html#'+id;
  const materialPaths={
    hardware:'materials.alloy',housing:'gauge.alloy',lampHousing:'lamp.alloy',
    leather:'materials.leather',lampLens:'lamp.lens'
  };
  const cabinetPaths={
    'materials.hardware.alloy':'metal','handles.left.alloy':'metal','handles.right.alloy':'metal',
    'plaque.alloy':'metal','dial.alloy':'metal','ornaments.alloy':'metal',
    'backing.hide':'leather','frame.wood':'wood','ornaments.enamel':'enamel','ornaments.jewel':'gemstone'
  };
  const unique=(list,value)=>{if(!list.includes(value))list.push(value)};
  const materialId=id=>'material.'+id;
  const environmentId=id=>'environment.'+id;

  // The original cabinet has no versioned material slots. Match its declared
  // option tokens by meaning. Ruby or amber stones never select a glass filter.
  function cabinetId(path,value){
    if(path==='scene.lighting')return environmentId('cabinet.'+value);
    if(cabinetPaths[path]==='metal'||path==='backing.hide')return materialId(value);
    if(path==='frame.wood'&&value==='table')return materialId('wood');
    return materialId('cabinet.'+value);
  }
  const descriptions={
    brass:['Housings and fittings','Warm brass with rubbed high points and darker deposits in the cuts.'],
    copper:['Housings and fittings','Reddish copper with a shared metal wear pattern and its own oxide colour.'],
    nickel:['Housings and fittings','Pale nickel brings out cool highlights on curved fittings and bezels.'],
    saddle:['Strap and backing','Warm brown hide. The cuff shows fine grain, while the music cabinet carries gold tooling.'],
    forest:['Strap and backing','Deep green dye on the strap, backing or panel pads. The original cabinet calls this colour Forest.'],
    oxblood:['Strap and backing','Dark red dye on leather, with a warmer nap at the worn edges.'],
    wood:['Timber frame','Worn tabletop grain follows the timber rails. The original cabinet also offers a choice of boards.'],
    face:['Gauge face','A dark enamel ground behind the pointer and scale.'],
    pointer:['Gauge hand','A narrow vermilion border keeps the moving hand visible against the face.'],
    cover:['Gauge crystal','A clear cover with subdued frontal reflections and a brighter edge at grazing angles.'],
    movement:['Gauge movement','Oiled bronze picks out the gear teeth and fittings. Its wear follows the gauge.'],
    steel:['Screw heads and bearings','Burnished screw heads and small mechanical fittings keep a fixed polish.'],
    shadow:['Recesses and washers','A matte black finish separates close layers and outlines the screw slots.'],
    ivory:['Gauge graduations and lettering','Light enamel marks the scale, the hand and engraved lettering.'],
    jewel:['Gauge pivots','Small red bearings at the centre of the dial and the wheel pivots.'],
    leatherEdge:['Cut leather edges','Raised fibres on exposed edges take their colour from the chosen hide.'],
    thread:['Stitching','Light waxed thread follows the punched seams of the hide.'],
    ground:['Studio ground','A dark work surface with extra fine scuffs beneath the wrist cuff.'],
    petrol:['Station panel','Deep blue-green enamel under a clear coat, with wear at raised edges.'],
    lampCore:['Signal burner','A warm opal button behind the pressed lens. The power setting controls its brightness.'],
    amber:['Signal lens','An amber filter over the reflector. Its colour remains visible when the burner is off.'],
    ruby:['Signal lens','Ruby glass casts a red reflection onto the rim as lamp power rises.'],
    green:['Signal lens','Green glass tints the light over the silvered reflector and the rim.']
  };
  const cabinetLights={
    window:'A warm upper-left window with a cool side strip and a low warm return.',
    lamp:'A warm lamp at the right and a cool skylight above the left side.',
    rake:'A narrow light skims the relief to show tooling and engraved edges.',
    flat:'One large frontal light gives an even view of colour and grain.'
  };
  // Only short attribution labels travel with the editor definitions. The
  // catalogue owns the images, licences, source notes and detailed verdicts.
  const sourceLabels={
    service:['Brass in use','Nocturne studio'],worked:['Handled brass','Nocturne studio'],
    door:['Knocker plate','Cleveland Museum of Art · 1964.33'],
    vessel:['Satin brass','Cleveland Museum of Art · 1939.425'],
    wine:['Spotted cup','Cleveland Museum of Art · 2000.1001.1'],
    jug:['Cast brass jug','Cleveland Museum of Art · 1985.22'],
    skin:['Gilt goatskin','Nocturne studio'],'hide-hub':['Distressed leather','Constellate desk'],
    table:['Worn tabletop','Nocturne studio'],
    wood_table_worn:['Worn wood table','Dimitrios Savva & Rico Cilliers · Poly Haven'],
    fine_grained_wood:['Fine-grained wood','Rob Tuytel · Poly Haven'],
    'walnut-hub':['Desk walnut','Constellate desk'],'oak-hub':['Three drawer fronts','Constellate desk'],
    plain:['Honey board','Nocturne studio'],Wood092:['Scratched board','ambientCG'],
    Wood066:['Open pores','ambientCG']
  };
  // The cabinet-only board has an assetChanges mapping but no instrument
  // material manifest. The test checks these terms against catalog/manifest.
  const boardStudies=[
    {id:'plain',license:'Project recipe',review:'Candidate',use:'Single-board finish for the original cabinet.'},
    {id:'Wood092',license:'CC0',review:'Reference',use:'Longitudinal grain and surface marks.'},
    {id:'Wood066',license:'CC0',review:'Detail only',use:'Fine pores.'}
  ];
  function sources(inputs){
    return inputs.map(input=>{
      const [title,source]=sourceLabels[input.id]??[input.id,''];
      return {...input,title,source,href:sourceURL(input.id)};
    });
  }
  function swatch(rgb){
    const channel=v=>v<.0031308?12.92*v:1.055*Math.pow(v,1/2.4)-.055;
    return '#'+rgb.map(v=>Math.round(channel(Math.max(0,Math.min(1,v)))*255)
      .toString(16).padStart(2,'0')).join('');
  }
  function item(id,kind,name,description,type){
    return {id,kind,name,description,type,tags:[type],models:[],hosts:[],controls:[],
      uses:[],usedBy:[],presets:[],links:[],changes:{},changesByHost:{},bindings:[],
      selectable:false,selectableHosts:[],provenance:[]};
  }
  function material(record,records,stationOnly){
    const {id,name,type,version,linearRGB}=record;
    const [region,description]=descriptions[id]??[name,'A '+type+' surface in the instrument library.'];
    const row=item(materialId(id),'material',name,description,type);
    Object.assign(row,{region,version,stockId:id});
    if(linearRGB)Object.assign(row,{linearRGB:linearRGB.slice(),swatch:swatch(linearRGB)});
    if(record.limitations)row.limitations=record.limitations;
    if(record.recipe)row.recipe=record.recipe;
    const recipe=records.get(record.recipe??record.bench?.recipe)??record;
    row.provenance=sources(recipe.inputs??[]);
    if(id==='leatherEdge')for(const source of row.provenance)
      source.use='Study of the adjacent hide. The cut edge uses the same dye with procedural fibres.';
    if(record.bench)for(const source of row.provenance)source.hosts=[record.bench.host];
    if(['brass','copper','nickel'].includes(id)){
      row.thumbnail='materials/'+id+'.webp';row.thumbnailPosition='left';
    }else if(id==='saddle'){
      row.thumbnail='materials/brass.webp';row.thumbnailPosition='right';
    }else if(id==='wood')row.thumbnail='../catalog/thumbs/table.webp';
    row.links.push({label:'Stock definition',href:stationOnly?'station/materials.json':'materials/manifest.json'});
    return row;
  }
  function cabinetMaterial(id,type,option){
    const board=type==='wood',jewel=type==='gemstone';
    const name=option.label+(board?'':jewel?' jewel':' enamel');
    const desc=board?'A honey-coloured board with a continuous grain along the cabinet frame.':
      jewel?option.label+' stones set into the original cabinet ornaments.':
      option.label+' glaze on both ornamental wings of the original cabinet.';
    const row=item(id,'material',name,desc,type);
    row.region=board?'Timber frame':jewel?'Ornament stones':'Enamel wings';
    if(board){
      row.provenance=sources(boardStudies);
      row.thumbnail='../catalog/thumbs/plain.webp';
    }
    row.links.push({label:'Cabinet controls',href:'../composer/catalog.json'});
    return row;
  }
  function environment(record){
    const row=item(environmentId(record.id),'environment',record.name,record.intent,'lighting');
    Object.assign(row,{version:record.version,stockId:record.id,region:'Whole scene',
      reference:record.reference,settings:{...record.values},exposureEV:record.exposureEV});
    row.links.push({label:'Lighting recipe',href:'environments/manifest.json'});
    if(record.reference)row.links.push({label:'Lighting reference',href:'references.html?reference='+record.reference});
    return row;
  }
  function addControl(row,catalog,host,path){
    const axis=catalog.axes[path];
    if(!axis)return;
    let control=row.controls.find(c=>c.path===path);
    if(!control){
      control={...axis,path,hosts:[]};
      row.controls.push(control);
    }
    unique(control.hosts,host);
  }
  function addBinding(row,catalog,host,component,slot,path,value){
    unique(row.models,catalog.model);
    unique(row.hosts,host);
    unique(row.usedBy,component);
    row.changesByHost[host]??={};
    const binding={host,component,slot,path,value};
    row.bindings.push(binding);
    if(!path)return;
    const axis=catalog.axes[path],primary=axis.inherits??path;
    if(axis.inherits){
      binding.inherits=axis.inherits;
      row.bindings.push({host,component,slot,path:primary,value,whenInherited:path});
    }
    if(!row.selectableHosts.includes(host)){
      row.selectableHosts.push(host);
      row.changesByHost[host]={[primary]:value};
    }
    addControl(row,catalog,host,primary);
    addControl(row,catalog,host,path);
    if(row.kind==='environment'){
      for(const [key,field] of Object.entries(catalog.axes))
        if(field.inherits===path)addControl(row,catalog,host,key);
    }else if(row.type==='metal'){
      for(const selector of new Set([primary,path])){
        for(const suffix of ['wear','roughness'])addControl(row,catalog,host,selector.replace(/alloy$/,suffix));
      }
    }else if(row.type==='leather'){
      addControl(row,catalog,host,host===original?'backing.roughness':'materials.leatherRoughness');
      if(host!==original)addControl(row,catalog,host,'materials.wear');
    }else if(path==='lamp.lens')addControl(row,catalog,host,'lamp.power');
  }
  function collect({cabinet:C,instrument:I,station:S}){
    const records=new Map(I.catalog.materials.map(m=>[m.id,m]));
    const shared=new Set(records.keys());
    for(const entry of S.catalog.materials)records.set(entry.id,entry);
    const rows=new Map();
    function insert(row){rows.set(row.id,row);return row}
    for(const record of records.values())insert(material(record,records,!shared.has(record.id)));
    for(const engine of [I,S]){
      const catalog=engine.catalog;
      for(const host of catalog.hosts){
        const {id}=host;
        const defaults=engine.create({'scene.host':id});
        for(const instance of defaults.instances){
          for(const [slot,ref] of Object.entries(instance.bindings)){
            const path=materialPaths[slot];
            if(path){
              for(const {value} of catalog.axes[path].options){
                const row=rows.get(materialId(value));
                addBinding(row,catalog,id,instance.component,slot,path,value);
              }
            }else{
              const row=rows.get(materialId(ref.id));
              addBinding(row,catalog,id,instance.component,slot,null,null);
            }
          }
        }
        for(const rig of catalog.environments){
          const row=rows.get(environmentId(rig.id))??insert(environment(rig));
          addBinding(row,catalog,id,host.component,'environment','environment.id',rig.id);
        }
      }
    }
    const catalog=C.catalog;
    for(const [path,type] of Object.entries(cabinetPaths)){
      const axis=catalog.axes[path],component='component.cabinet.'+axis.component;
      for(const option of axis.options){
        const id=cabinetId(path,option.value);
        const row=rows.get(id)??insert(cabinetMaterial(id,type,option));
        addBinding(row,catalog,original,component,path.split('.').at(-1),path,option.value);
      }
    }
    for(const {value,label} of catalog.axes['scene.lighting'].options){
      const id=cabinetId('scene.lighting',value);
      const row=insert(item(id,'environment',label,cabinetLights[value],'lighting'));
      row.region='Original cabinet';
      row.links.push({label:'Cabinet controls',href:'../composer/catalog.json'});
      addBinding(row,catalog,original,catalog.model,'lighting','scene.lighting',value);
    }
    for(const row of rows.values()){
      row.selectable=row.selectableHosts.length>0;
      const first=row.selectableHosts[0]??row.hosts[0];
      if(first!==row.hosts[0]){
        row.hosts=[first,...row.hosts.filter(h=>h!==first)];
        row.models=[catalog.model,...row.models.filter(m=>m!==catalog.model)];
      }
      if(row.hosts.includes(original)&&row.hosts.length>1){
        row.links.push({label:'Cabinet controls',href:'../composer/catalog.json'});
        if(row.type==='metal')row.description+=' In the original cabinet, both handles share this setting. The dial, plaque and ornaments have independent finishes.';
      }
      row.changes={...row.changesByHost[first]};
      for(const input of row.provenance)row.links.push({label:input.title,href:input.href});
      for(const word of [row.region,row.selectable?'Selectable':'Fixed'])unique(row.tags,word);
    }
    return [...rows.values()];
  }
  return collect;
})());
