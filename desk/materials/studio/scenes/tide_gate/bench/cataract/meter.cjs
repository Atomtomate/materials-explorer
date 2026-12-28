'use strict'
// Use the same inlet windows on the small CPU swatch or a full linear print.
const { read } = require('../../../trial/surfaces.cjs')
const assert = require('node:assert/strict')
const fs = require('node:fs')
const windows = {
  turn: [413,485,214,238],
  flight: [420,492,238,270],
  tail: [438,498,270,306],
  core: [414,498,306,342],
  flare: [493,514,316,346]
}

function measure(pixel) {
  const values = {}
  for (const [region,[left,right,top,bottom]] of Object.entries(windows)) {
    const cells = []
    for (let y=top; y<bottom; y+=3) {
      for (let x=left; x<right; x+=3) {
        let v = 0
        for (let i=0; i<3; i++) {
          for (let j=0; j<3; j++) {
            const [r,g,b] = pixel(x+i,y+j)
            v += .2126*r + .7152*g + .0722*b
          }
        }
        cells.push(v/9)
      }
    }
    cells.sort((a,b)=>a-b)
    const p = k => cells[Math.floor(k*cells.length)]
    const mean = cells.reduce((a,b)=>a+b)/cells.length
    values[region] = [mean,p(.1),p(.9),p(.9)-p(.1)].map(n=>+n.toFixed(5))
  }
  return values
}

let ref
async function meter(file) {
  if (file.endsWith('.png')) {
    const sharp = require('node:module').createRequire(require.resolve('../../../../composer/package.json'))('sharp')
    const {info,data} = await sharp(file).removeAlpha().raw().toBuffer({resolveWithObject:true})
    assert.deepEqual([info.width,info.height,info.channels],[134,172,3])
    return measure((x,y)=>{
      const index = ((y-200)*134+x-383)*3
      return data.subarray(index,index+3)
    })
  }
  const shot = JSON.parse(fs.readFileSync(file+'.json','utf8'))
  assert.equal(shot.view,'inlet')
  assert.deepEqual(shot.size,[1024,576])
  if (!ref) ref = shot
  for (const key of ['mood','camera','exposure','samples','seed','lights','natural','fit']) {
    assert.deepEqual(shot[key],ref[key],key)
  }
  const same = xs=>xs.filter(k=>k!=='cataract')
  if (JSON.stringify(same(ref.craft))!==JSON.stringify(same(shot.craft)) ||
      JSON.stringify(shot.fittings)!==JSON.stringify(ref.fittings)) {
    console.warn('Other fittings also changed in',file)
  }
  const planes = read(file+'-print.exr',...shot.size)
  return measure((x,y)=>['R','G','B'].map(k=>planes['Linear.'+k][y*1024+x]))
}

async function main() {
  const files = process.argv.slice(2)
  assert(files.length,'Supply CPU crop PNGs or matching full print stems')
  assert(files.every(name=>name.endsWith('.png')===files[0].endsWith('.png')))
  for (const file of files) console.log(file,JSON.stringify(await meter(file)))
}
main().catch(e=>{console.error(e);process.exitCode=1})

