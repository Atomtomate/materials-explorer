'use strict';
// Saved WebPs are the default. --png switches explicitly to retained
// originals in scratch, which carry more precision at very small deltas.
const path=require('node:path');
const assert=require('node:assert/strict');
const studio=path.resolve(__dirname,'../../../../..');
const sharp=require('node:module').createRequire(path.join(studio,'composer/package.json'))('sharp');
const fs=require('node:fs');
const {createHash}=require('node:crypto');
const brass=require('./brass.cjs');
sharp.concurrency(1);
const average=t=>t.reduce((a,b)=>a+b)/t.length;
const sd=t=>Math.sqrt(average(t.map(x=>(x-average(t))**2)));
const span=t=>Math.max(...t)-Math.min(...t);
const rounded=v=>+v.toFixed(4);
const centres=[859,873,887,901,915,929].map(y=>[544,y]);

function sample(bytes){
  const read=(x,y,w,h)=>{
    const luma=[];
    assert(x>=0&&y>=0&&x+w<=1608&&y+h<=1140);
    for(let i=y;i<y+h;i++)for(let j=x;j<x+w;j++){
      const n=(i*1608+j)*3;
      luma.push(.2126*bytes[n]+.7152*bytes[n+1]+.0722*bytes[n+2]);
    }
    return luma;
  };
  const cell=(x,y,w,h)=>average(read(x-Math.floor(w/2),y-Math.floor(h/2),w,h));
  const centre=read(534,867,36,34),body=read(496,870,102,36);
  const channel255=[0,0,0];
  for(let y=867;y<901;y++)for(let x=534;x<570;x++)
    for(let c=0;c<3;c++)if(bytes[3*(1608*y+x)+c]===255)channel255[c]++;
  const rows=centres.map(([x,y])=>cell(x,y,24,8));
  const interior=[cell(544,862,24,8),...rows.slice(1)];
  const across=[487,517,547,577,607].map(x=>cell(x,885,16,10));
  const brass=[754,777,803,839,859].map(x=>cell(x,704,10,32));
  const [a,b,c,d,e]=brass;
  const lining=[[295,818,840,862],[375,830,862,894],[720,900,940,980],[815,930,962,994]]
    .map(([x,...y])=>y.map(v=>rounded(cell(x,v,17,9))));
  return {
    strikes:brass.map(rounded),dips:[(a+c)/2-b,(c+e)/2-d].map(rounded),
    body:rounded(average(body)),bodyWhite:body.filter(v=>v>=254).length,
    mean:rounded(average(centre)),sd:rounded(sd(centre)),at254:centre.filter(v=>v>=254).length,channel255,
    down:rows.map(rounded),across:across.map(rounded),
    interior:interior.map(rounded),rangeInside:rounded(span(interior)),
    rangeDown:rounded(span(rows)),rangeAcross:rounded(span(across)),
    liner:lining,patch330:[822,850,878].map(y=>rounded(average(read(330,y,20,10))))
  };
}

async function picture(file){
  const {data,info}=await sharp(file).removeAlpha().raw().toBuffer({resolveWithObject:true});
  assert.deepEqual([info.width,info.height,info.channels],[1608,1140,3]);
  return sample(data);
}

async function main(){
  const raw=process.argv.includes('--png');
  const verbose=process.argv.includes('--all');
  const names=process.argv.slice(2).filter(s=>!s.startsWith('--'));
  if(!names.length)names.push('dawn-part-opal','dawn-part-dense','dawn-part-metric','night-part-revised','night-part-opal');
  console.log(raw?'Native PNG, checked against render metadata':'Saved WebP, includes compression');
  console.log('Plate · two signed dips (display Y′) · globe mean · centre count at 254+ · spreads down, across and down inside the keeper');
  for(const name of names){
    assert(/^[a-z0-9-]+-part-[a-z]+$/.test(name));
    const file=brass.resolve(name,!raw);
    if(raw){
      const record=JSON.parse(fs.readFileSync(file.slice(0,-4)+'.json','utf8'));
      assert.equal(createHash('sha256').update(fs.readFileSync(file)).digest('hex'),record.pngSHA256);
    }
    const p=await picture(file);
    if(verbose)console.log(name,JSON.stringify(p));
    else console.log(name,...p.dips,p.mean,p.at254,p.rangeDown,p.rangeAcross,p.rangeInside);
  }
}
module.exports={sample,picture};
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1;});
