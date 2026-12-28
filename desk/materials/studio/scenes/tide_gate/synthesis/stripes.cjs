'use strict';
// node scenes/tide_gate/synthesis/stripes.cjs PATH_TO_REACH
// Compare physical Beam switches with an on-frame subtraction and with the print.
const path=require('node:path');
const assert=require('node:assert/strict');
const meter=require('../air/reach/meter.cjs');
const rays=require('../air/reach/rays.json');
const {round}=require('./groups.cjs');
const contrast=(a,b)=>(a-b)/(a+b);
async function inspect(dir){
  const result={};
  let reference;
  for(const mood of ['day','dawn','night']){
    const hour=result[mood]={};
    for(const slot of ['open','original','wind']){
      for(const state of mood==='day'?['off']:slot==='open'?['on']:['on','off']){
        const id=[mood,slot,'inlet',state,1827,24].join('-');
        const f=meter.load(path.join(dir,'final'),id);
        const {meta:m}=f,raw=meter.stripes(f),print=await meter.display(f,f.png);
        reference??=m;
        for(const k of ['crop','rect','size','seed','samples','ev','volumeBounces','device','version'])
          assert.deepEqual(reference[k],m[k],k);
        const variant=slot==='wind'?'wall':slot;
        assert.equal(m.state,variant);
        if(variant!=='open')assert.equal(m.variant,rays.integrals[variant].source);
        assert.equal(m.lights.Beam,state==='on');
        for(const [k,v] of Object.entries(m.lights))if(k!=='Beam')assert.equal(v,mood!=='day');
        const bands={};
        for(const [mark,r] of Object.entries(raw)){
          const {white,blue}=r;
          const [bw,bb]=f.bands[mark].Beam;
          assert.equal(bw,white.beam);assert.equal(bb,blue.beam);
          assert(white.n>0&&blue.n>0);
          const unlit=contrast(white.mean-bw,blue.mean-bb);
          if(state==='off')assert.equal(r.mean,unlit);
          bands[mark]={n:[white.n,blue.n],white:white.mean,blue:blue.mean,contrast:r.mean,blocks:r.blocks,
            print:print[mark].mean,beam:[bw,bb],subtract:unlit};
        }
        hour[variant+'-'+state]={id,receipt:m.receipt,bands};
      }
    }
  }
  return JSON.parse(JSON.stringify(result,(_,n)=>typeof n==='number'?round(n):n));
}
if(require.main===module)inspect(process.argv[2]).then(r=>console.log(JSON.stringify(r,null,2)))
  .catch(e=>{console.error(e);process.exitCode=1;});
module.exports={inspect};
