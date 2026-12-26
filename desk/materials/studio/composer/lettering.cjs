// Paths from the same local variable font used by the browser. Text never
// becomes markup, including when a system typeface is needed for other scripts.
'use strict';
const sharp=require('sharp');
const fontkit=require('fontkit');
const path=require('node:path');
const {source,digest}=require('./store.cjs');

const file='../../../assets/fonts/eb-garamond-latin-wght-normal.woff2';
const font=fontkit.openSync(path.resolve(__dirname,'..',file));
const signature=digest([source(file),source('composer/lettering.cjs'),source('composer/pnpm-lock.yaml')]);
const styles={
  'plaque.label':{type:font.getVariation({wght:650}),spacing:.065},
  'dial.label':{type:font.getVariation({wght:550}),spacing:-.018}
};
function draw(entry,width,height){
  const {key,x,y,text,size,color}=entry, {type,spacing}=styles[key];
  const px=size*width;
  const {glyphs,positions}=type.layout(text);
  if(glyphs.some(g=>!g.id))return null;
  let pen=0;
  const paths=glyphs.map((glyph,i)=>{
    const g=positions[i];
    const d=glyph.path.toSVG(),left=pen+g.xOffset;
    pen+=g.xAdvance+spacing*type.unitsPerEm;
    return d?'<path transform="translate('+left+' '+g.yOffset+')" d="'+d+'"/>':'';
  }).join('');
  if(!paths||pen<=0)return '';
  const sy=px/type.unitsPerEm,sx=Math.min(sy,entry.width*width/pen);
  const left=x*width-pen*sx/2,baseline=y*height+(type.ascent+type.descent)*sy/2;
  const layer=(paint,offset,opacity)=>'<g fill="'+paint+'" opacity="'+opacity+'" transform="translate('+
    left+' '+(baseline+offset*px)+') scale('+sx+' '+(-sy)+')">'+paths+'</g>';
  return (key==='dial.label'?layer('#020d13',.045,.90):
    layer('#ffeeb2',.032,.53)+layer('#000000',-.025,.33))+layer(color,0,1);
}

const escape=s=>s.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&apos;'}[c]));
async function fallback(entry,width,height){
  const {x,y,text,size,color}=entry;
  const glyphs=await sharp({text:{
    text:'<span foreground="'+color+'">'+escape(text)+'</span>',
    font:'Georgia '+(entry.key==='plaque.label'?'Bold ':'')+Math.round(size*width*3),
    dpi:72,rgba:true
  }}).png().toBuffer({resolveWithObject:true});
  const w=Math.max(1,Math.round(Math.min(glyphs.info.width/3,entry.width*width)));
  const {data:input,info}=await sharp(glyphs.data).resize({width:w}).png().toBuffer({resolveWithObject:true});
  return {input,left:Math.round(x*width-info.width/2),top:Math.round(y*height-info.height/2)};
}
async function letter(data,labels,{width,height}){
  let shapes='';
  const layers=[];
  for(const entry of labels){
    if(!entry.text.trim())continue;
    const paths=draw(entry,width,height);
    if(paths===null)layers.push(await fallback(entry,width,height));
    else shapes+=paths;
  }
  if(shapes)layers.push({input:Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="'+
    width+'" height="'+height+'">'+shapes+'</svg>')});
  if(!layers.length)return data;
  return sharp(data).composite(layers).webp({lossless:true,effort:4}).toBuffer();
}
module.exports={letter,signature};
