// From studio: node reflections/test-shadow.cjs > .work/joins/geometry/shadow.json
// Compare the straight-on pull views from contact.py, with the lamp rig.
const path = require('node:path')
const sharp = require('../../../../tools/browser.cjs').dependency('sharp')
const root = path.join(__dirname, '../.work/joins')
const prefix = process.argv[2] || 'lamp-pull-set'
const files = {down:'', up:'-up', openDown:'-open', openUp:'-open-up', bare:'-bare'}
const width = 1350, height = 810, scale = width / 360
// Cabinet units, X right and Y up. The hanging grip tops out at y=70.01
// and the lifted one starts at y=76.80. Both leave the first strip exposed.
const patches = {
  betweenPoses: [240, 72, 264, 75],
  // The lifted shaft projects towards y=176. Sample the wood above the brass bead.
  upperMoulding: [288, 178, 312, 181],
  nearTopFilet: [288, 160, 304, 164],
  clearControl: [72, 72, 96, 75],
  // The lifted grip hides this wood. Use only its camera-invisible pass.
  lowerCore: [248, 82, 272, 92]
}
const decode = n => n <= .04045 ? n / 12.92 : ((n + .055) / 1.055) ** 2.4
const lut = Array.from({length:256}, (_, i) => decode(i / 255))
const round = (n, digits) => Number(n.toFixed(digits))
async function load(suffix) {
  const file = path.join(root, prefix + suffix + '.png')
  const {data, info} = await sharp(file).toColourspace('srgb').removeAlpha().raw().toBuffer({resolveWithObject:true})
  if (info.width !== width || info.height !== height || info.channels !== 3)
    throw new Error('Expected a 1350x810 RGB pull view in ' + file)
  return data
}
function measure(images, name, [x0, y0, x1, y1]) {
  // Include pixel centres inside the box. Pixel bounds are half-open.
  const edge = n => Math.ceil(n * scale - .5)
  const left = edge(x0 - 52), right = edge(x1 - 52)
  const top = edge(209 - y1), bottom = edge(209 - y0)
  const count = (right - left) * (bottom - top)
  const means = {}
  for (const [view, rgb] of Object.entries(images)) {
    if (name === 'lowerCore' && view === 'up') continue
    let total = 0
    for (let y = top; y < bottom; y++) for (let x = left; x < right; x++) {
      const i = 3 * (y * width + x)
      total += .2126 * lut[rgb[i]] + .7152 * lut[rgb[i+1]] + .0722 * lut[rgb[i+2]]
    }
    means[view] = total / count
  }
  const change = (a,b) => round(100 * (b / a - 1), 1)
  const vsBare = Object.fromEntries(Object.keys(means).filter(k => k !== 'bare')
    .map(k => [k, change(means.bare, means[k])]))
  const upOverDown = {cameraInvisible:round(means.openUp / means.openDown, 3)}
  if ('up' in means) upOverDown.visible = round(means.up / means.down, 3)
  return {xy:[x0,y0,x1,y1], pixelBox:[left,top,right,bottom], count,
    meanY:Object.fromEntries(Object.entries(means).map(([k,v]) => [k,round(v,6)])),
    percentVsBare:vsBare, upOverDown}
}
async function main() {
  const images = {}
  for (const [view, suffix] of Object.entries(files)) images[view] = await load(suffix)
  const samples = Object.fromEntries(Object.entries(patches).map(([key, box]) => [key,measure(images,key,box)]))
  console.log(JSON.stringify({
    source:prefix+'{,-up,-open,-open-up,-bare}.png at 1350x810, 0 and 52 degrees',
    method:'Mean relative display luminance of decoded sRGB pixels after tone mapping. XY uses cabinet units. Pixel boxes are left, top, right, bottom from the upper left, excluding right and bottom.',
    limits:'A local appearance comparison including reflections, bounce and denoising. Bare removes all fittings and retains the cuts. Open hides hardware from camera rays only. Lower core is behind the raised grip. Ratios do not measure scene irradiance or isolate direct light.',
    samples
  }, null, 2))
}
main().catch(error => { console.error(error.message); process.exitCode = 1 })
