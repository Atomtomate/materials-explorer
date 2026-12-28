'use strict';
// A sensitivity check on display-code distance. See REPLAY.md for the two sources.
const coneMap=[
  [.4122214708,.5363325363,.0514459929],
  [.2119034982,.6806995451,.1073969566],
  [.0883024619,.2817188376,.6299787005]
];
const opponentMap=[
  [.2104542553,.7936177850,-.0040720468],
  [1.9779984951,-2.4285922050,.4505937099],
  [.0259040371,.7827717662,-.8086757660]
];
const project=(map,v)=>map.map(row=>row.reduce((sum,w,k)=>sum+w*v[k],0));
function oklab(codes) {
  const values=codes.map(code=>{
    const v=code/255;
    return v<=.04045?v/12.92:((v+.055)/1.055)**2.4;
  });
  return project(opponentMap,project(coneMap,values).map(Math.cbrt));
}
function distance(first,second) {
  const other=oklab(second);
  const [L,a,b]=oklab(first).map((x,i)=>x-other[i]);
  return {delta:Math.hypot(L,a,b),light:Math.abs(L),ab:Math.hypot(a,b)};
}
module.exports={oklab,distance};
