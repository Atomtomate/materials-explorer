// One clock for the offline viewer, the agent API and the Cycles builder.
// The host/assembly documents in library/scenes keep their existing contract.
(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.Observatory = api;
})(globalThis, function () {
  'use strict';
  function freeze(o) {
    if (o && typeof o === 'object') {
      Object.values(o).forEach(freeze);
      Object.freeze(o);
    }
    return o;
  }
  const model = 'nocturne.room@1';
  const room = {
    id: 'nocturne.star-glass@1', title: 'The Star Glass', seed: 23,
    camera: {id:'east-window@1', eyeMm:[0,310,1200], horizontalGateMm:36,
      gatePx:[1672,940.5], focalPx:1750, horizonPx:300, exposureEV:1},
    elements: ['Cobalt press','Star glass','Writing table','Atlas','Observatory','Books and plants','Armchair']
  };
  // Art direction for one fictional observatory. Clock labels are local to the
  // room. These are individually composed observations, not solar ephemerides.
  // time / name / sun bearing from -Z / elevation / sun strength / sun K /
  // luminous sky / warm horizon / haze / eastern return / ambient / reading light
  const chart = [
    ['00:00','Midnight',        -23,-41, 0,    0, 0,    0,    0,    0,    0,    true],
    ['04:30','Before dawn',       1,-14, 0,    0, .003, .006, .06,  .02,  .04,  true],
    ['05:15','Daybreak',          7, -7, 0,    0, .06,  .14,  .29,  .06,  .13,  true],
    ['05:45','Rose horizon',     11, -2, 0,    0, .21,  .59,  .77,  .29,  .34,  true],
    ['06:15','First light',      15,  3, 5.2, 3450, .68,  .68,  1,   1,    .86,  false],
    ['07:30','Low sun',          28, 12, 8.5, 4330, .88,  .28,  1,   .9,   .99,  false],
    ['09:00','Morning',          42, 24, 9.4, 5140, .97,  .1,   1,   .63,  1,    false],
    ['10:30','High window',      60, 38, 9.2, 5570, 1,    0,    1,   .32,  1,    false],
    ['12:00','Noon',             79, 49, 8.3, 5870, 1,    0,    1,   .12,  1,    false],
    ['14:30','Afternoon',       109, 43, 7.1, 5510, .9,   .025, 1,   .14,  .92,  false],
    ['16:30','Long shadows',    132, 29, 6,   4740, .74,  .11,  .98, .36,  .81,  false],
    ['17:45','Amber light',     146, 16, 5.6, 3840, .53,  .27,  .92, .48,  .63,  false],
    ['18:30','Golden hour',     155,  8, 4.1, 3080, .34,  .49,  .82, .34,  .48,  false],
    ['19:15','Sunset',          165,  1, 1.8, 2350, .13,  .69,  .69, .18,  .24,  true],
    ['19:45','Afterglow',       170, -4, 0,    0, .045, .36,  .41,  .07,  .14,  true],
    ['20:15','Blue hour',       176, -9, 0,    0, .018, .09,  .19,  .02,  .075, true],
    ['21:00','Star rise',       183,-15, 0,    0, .003, .018, .054, 0,    .026, true],
    ['22:30','Night watch',     199,-29, 0,    0, 0,    0,    .008, 0,    .006, true]
  ];
  const entries = chart.map(([time,name,azimuth,elevation,energy,kelvin,day,after,haze,returnLight,ambient,lamp]) =>
    ({time,name,azimuth,elevation,energy,kelvin,day,after,haze,returnLight,ambient,lamp}));
  const keys=['mood.time','mood.lamp'];
  const choices=['auto','on','off'];
  const round = x => Math.round(x*1e6)/1e6;
  const lerp=(a,b,t)=>round(a+(b-a)*t);
  const mix=(a,b,t)=>a.map((v,i)=>lerp(v,b[i],t));
  const fail=(field,msg)=>{
    const err = new Error(field+' — '+msg);
    err.field=field;
    throw err;
  };
  function shape(obj, allowed, field, required=true) {
    if (!obj || typeof obj!=='object' || Array.isArray(obj) ||
        ![null,Object.prototype].includes(Object.getPrototypeOf(obj))) fail(field,'expected a record');
    for (const k of Object.keys(obj)) if (!allowed.includes(k)) fail(field+'.'+k,'unknown field');
    if (required) for (const k of allowed) if (!Object.hasOwn(obj,k)) fail(field+'.'+k,'missing field');
  }
  function parse(input) {
    if(typeof input==='string') {
      if(input.length>4096) fail('room','design is too large');
      input=JSON.parse(input);
    }
    shape(input,['model','scene','mood','locks'],'room');
    if(input.model!==model) fail('model','unsupported room version');
    if(input.scene!==room.id) fail('scene','unknown study');
    shape(input.mood,['time','lamp'],'mood');
    const {time,lamp}=input.mood;
    if(!entries.some(x=>x.time===time)) fail('mood.time','choose a time from this study');
    if(!choices.includes(lamp)) fail('mood.lamp','choose auto, on or off');
    if(!Array.isArray(input.locks)||input.locks.length>2||new Set(input.locks).size!==input.locks.length||
       Array.from(input.locks).some(k=>!keys.includes(k))) fail('locks','invalid or duplicate lock');
    return {model,scene:room.id,mood:{time,lamp},locks:keys.filter(k=>input.locks.includes(k))};
  }
  function create(time='06:15', lamp='auto'){
    return parse({model,scene:room.id,mood:{time,lamp},locks:[]});
  }

  function lighting(stop, lamp) {
    const {azimuth,elevation,energy,kelvin,day,after,haze,ambient,returnLight}=stop;
    const a=azimuth*Math.PI/180, e=elevation*Math.PI/180;
    const d=[Math.sin(a)*Math.cos(e),Math.sin(e),-Math.cos(a)*Math.cos(e)].map(round);
    const {gatePx,focalPx,horizonPx}=room.camera;
    const sunPixel=energy>0&&d[2]<-.1?
      [round(gatePx[0]/2-focalPx*d[0]/d[2]),round(horizonPx+focalPx*d[1]/d[2])]:null;
    const warm=round(Math.min(1,returnLight*1.6+after*.56));
    const aDay=ambient;
    const grazed=mix([.206,.462,1],[1,.49,.157],warm);
    const lampOn=lamp==='auto'? stop.lamp : lamp==='on';
    const panels=[];
    const panel=(name,at,target,size,power,rgb)=>panels.push({name,at,target,size,power:round(power),rgb});
    panel('Skylight',[1420,1380,-1560],[0,128,-420],[2250,1310],
      lerp(4100000,12300000,aDay),mix([.136,.349,1],[.231,.54,1],day));
    panel('West window',[-950,580,600],[-320,200,0],[300,930],lerp(306000,1010000,aDay),[.433,.67,1]);
    panel('Linen return',[300,530,1160],[0,117,0],[1100,1020],lerp(341000,727000,aDay),[1,.681,.438]);
    panel('Edge',[-720,400,310],[-330,197,0],[46,412],lerp(178000,320000,aDay),[1,.51,.17]);
    panel('Strip',[330,670,700],[-330,278,0],[66,610],lerp(457000,729000,aDay),[1,.65,.31]);
    panel('Vault',[190,1660,1020],[-320,83,-2900],[1900,1560],lerp(9400000,45600000,aDay),[.276,.456,1]);
    panel('Desk sky',[-175,810,555],[-230,40,0],[1810,910],lerp(855000,4310000,aDay),[.243,.466,1]);
    panel('East gallery',[1880,round(884+elevation*9),round(-1095+azimuth*9)],[-130,73,-932],
      [24,31],4210000+220000000*returnLight,grazed);
    panel('Bedside',[-911,525,-1538],[-1770,-146,-3300],[820,530],lerp(1460000,8100000,aDay),[1,.434,.156]);
    panel('Books',[24,392,-1200],[-42,-126,-2587],[1391,1297],lerp(900000,4480000,aDay),[.379,.55,1]);
    panel('Ring light',[-910,722,-484],[-295,243,-12],[89,472],lerp(497000,1540000,aDay),[1,.49,.196]);
    panel('Rim',[1036,477,113],[-231,310,-150],[124,612],lerp(1700000,7630000,aDay),
      mix([.253,.474,1],[1,.623,.314],warm));
    return {
      sun:{azimuth,elevation,energy,kelvin,direction:d,diameter:1.55,specular:.21},
      sky:{day,after,haze,sunPixel,disc:round(Math.min(1,energy/4)),strength:lerp(.83,.51,day),
        background:mix([.02,.04,.12],[.29,.51,.98],aDay),worldGain:.31},
      panels, pilots:{power:lerp(255000,134000,aDay),rgb:[1,.403,.086]},
      reading:{on:lampOn,source:lamp==='auto'?'mood.time':'mood.lamp',
        power:lampOn?515000:0,emission:lampOn?18:0,rgb:[1,.481,.181]}
    };
  }
  function resolve(input) {
    const spec=parse(input), index=entries.findIndex(x=>x.time===spec.mood.time);
    const stop=entries[index], rig=lighting(stop,spec.mood.lamp);
    const frame=stop.time.replace(':','')+(rig.reading.on?'-on':'-off');
    return {spec,room,index,name:stop.name,rig,frame};
  }
  function patch(input, edits) {
    const old=resolve(input);
    shape(edits,keys,'edits',false);
    const doc=parse(old.spec);
    for(const k of Object.keys(edits)) doc.mood[k.slice(5)]=edits[k];
    const next=resolve(doc);
    for(const key of doc.locks) {
      const field=key.slice(5);
      if(old.spec.mood[field]!==doc.mood[field]||
        (field==='lamp' && old.rig.reading.on!==next.rig.reading.on)) fail(key,'locked by this study');
    }
    return next.spec;
  }
  function lock(input,key,yes){
    const doc=parse(input);
    if(!keys.includes(key)||typeof yes!=='boolean') fail('locks','invalid lock choice');
    doc.locks=keys.filter(k=>k===key?yes:doc.locks.includes(k));
    return doc;
  }
  function format(doc) {
    const {mood,locks}=parse(doc);
    return [mood.time,mood.lamp,...locks.map(k=>k.slice(5))].join(',');
  }
  function read(str) {
    const [time,lamp,...locks]=str.split(',');
    return parse({...create(time,lamp),locks:locks.map(k=>'mood.'+k)});
  }
  return freeze({room,entries,model,parse,create,resolve,patch,lock,format,read});
});
