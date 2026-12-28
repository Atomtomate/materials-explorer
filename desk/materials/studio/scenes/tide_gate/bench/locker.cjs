'use strict';
// Integrated counterpart to dust/measure.py. Record the signed on-minus-off
// flux at projected positions before picking the most instructive detail.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {digest,planes}=require('./layers.cjs');
const json=file=>JSON.parse(fs.readFileSync(file,'utf8'));
const round=value=>+value.toPrecision(6);
const pairs=['field','closed','air','closed-air','control','closed-clear','repeat','repeat-air'];

function quantile(values,q) {
  assert(values.length);
  const a=values.slice().sort((x,y)=>x-y);
  const i=(a.length-1)*q;
  return a[Math.floor(i)]+(a[Math.ceil(i)]-a[Math.floor(i)])*(i-Math.floor(i));
}

function measure(ys,{width:w,height:h,strip:[[x0,y0],[x1,y1]],clumps}) {
  const scale=w/720, strips={};
  for(const [name,shift] of [['shaft',0],['above',-116]]){
    const row=Object.fromEntries(pairs.map(k=>[k,0]));
    let count=0;
    for(let i=0;i<w;i++){
      const x=i+.5;
      if(x<=x0||x>=x1) continue;
      const centre=y0+(x-x0)*(y1-y0)/(x1-x0)+shift*scale;
      for(let j=0;j<h;j++) if(Math.abs(j+.5-centre)<=9*scale) {
        for(const k of pairs) row[k]+=ys[k][w*j+i];
        count++;
      }
    }
    assert(count>0);
    for(const k of pairs) row[k]=round(row[k]/count);
    const open=round(row.air-row.control),shut=round(row['closed-air']-row['closed-clear']);
    strips[name]={...row,pixels:count,open,shut,interaction:round(open-shut),loss:round(1-row.closed/row.field)};
  }
  const flux=(x,y)=>{
    const total=[0,0,0];
    const l=Math.floor(x)-3,t=Math.floor(y)-3;
    for(let j=t;j<t+7;j++)for(let i=l;i<l+7;i++) {
      if((j+.5-y)**2+(i+.5-x)**2>2.25**2) continue;
      const p=w*j+i;
      total[0]+=ys.field[p]-ys.air[p];
      total[1]+=ys.closed[p]-ys['closed-air'][p];
      total[2]+=ys.repeat[p]-ys['repeat-air'][p];
    }
    return total;
  };
  const away=(x,y)=>clumps.every(c=>(x-c.xy[0])**2+(y-c.xy[1])**2>36);
  const inside=(x,y)=>4<x&&x<w-4&&4<y&&y<h-4;
  const blanks=[],records=[];
  for(const p of clumps){
    const [x,y]=p.xy;
    if(!p.visible||!inside(x,y)) continue;
    if(p.sun) for(const [u,v] of [[x-9,y],[x,y+9],[x+9,y],[x,y-9]]){
      if(inside(u,v)&&away(u,v)) blanks.push(...flux(u,v).map(Math.abs));
    }
    const [open,closed,repeat]=flux(x,y).map(round);
    records.push({id:p.id,x:round(x),y:round(y),area:round(p.areaPx),sun:p.sun,samples:p.rim,open,closed,repeat});
  }
  const blankP99=quantile(blanks,.99);
  const floor=Math.max(.025,blankP99),direct=records.filter(r=>r.sun);
  const count=(rows,fn)=>rows.filter(fn).length;
  function stats(list){
    if(!list.length) return {n:0};
    const med=key=>round(quantile(list.map(p=>p[key]),.5));
    const d=list.map(p=>p.open-p.closed);
    return {n:list.length,medianDecrease:round(quantile(d,.5)),brighterOpen:count(list,p=>p.open>p.closed),
      brighterOnRepeat:count(list,p=>Math.min(p.open,p.repeat)>p.closed),
      netAboveFloor:count(list,p=>Math.min(p.open,p.repeat)-p.closed>floor),
      medianOpen:med('open'),medianShut:med('closed'),medianRepeat:med('repeat'),
      both:count(list,p=>Math.min(p.open,p.repeat)>floor),
      split:count(list,p=>(p.open>floor)!==(p.repeat>floor)),
      shut:count(list,p=>p.closed>floor)};
  }
  const ranked=direct.slice().sort((p,q)=>Math.min(q.open,q.repeat)-Math.min(p.open,p.repeat));
  return {strips,disks:{threshold:round(floor),blankTests:blanks.length,blankP99:round(blankP99),
    blankMax:round(Math.max(...blanks)),blankAbove:count(blanks,q=>q>floor),
    visible:records.length,direct:stats(direct),large:stats(direct.filter(p=>p.area>=.5)),
    small:stats(direct.filter(p=>p.area<.5)),partial:stats(records.filter(p=>!p.sun&&p.samples)),
    shadow:stats(records.filter(p=>!p.samples&&!p.sun)),strongest:ranked[0]},records};
}

function meter(dir){
  const survey=json(path.join(dir,'survey.json'));
  const {width:w,height:h,source,device,camera}=survey;
  const frames={},ys={};
  let meta;
  for(const name of pairs) {
    const tag='dawn-'+name;
    const r=json(path.join(dir,tag+'.json'));
    if(!meta) meta=r;
    assert.deepEqual(r.source,source);
    assert.deepEqual(r.device,device);
    assert.deepEqual(r.size,[w,h]);
    assert.deepEqual(r.camera,camera);
    for(const key of ['mood','version','natural','lights','samples','exposure','volumeBounces','clampIndirect']){
      assert.deepEqual(r[key],meta[key],key);
    }
    assert.equal(r.seed,name.startsWith('repeat')?948:1827);
    const s=r.parts.dust;
    assert.equal(s.shutter,name.startsWith('closed')?'closed':'open');
    assert.equal(s.motes,['field','closed','repeat'].includes(name)?survey.clumps.length:0);
    assert.equal(!!s.scatterPerMetre,!['control','closed-clear'].includes(name));
    assert.equal(s.layoutSeed,meta.parts.dust.layoutSeed);
    const [red,green,blue]=planes(dir,tag,r);
    const y=new Float32Array(w*h);
    for(let k=0;k<y.length;k++){
      y[k]=.2126*red[k]+.7152*green[k]+.0722*blue[k];
      assert(Number.isFinite(y[k]));
    }
    ys[name]=y;
    assert.equal(digest(fs.readFileSync(path.join(dir,tag+'.png'))),r.files[tag+'.png']);
    frames[name]={seed:r.seed,dust:s,files:r.files};
  }
  const {strips,disks,records}=measure(ys,survey);
  const {dawn,shut,priorAngle,strip}=survey;
  const summarize=({byFleck,...rest})=>rest;
  const result={size:[w,h],meterSHA256:digest(fs.readFileSync(__filename)),samples:meta.samples,source,version:meta.version,device,camera,
    sun:meta.natural,geometry:{dawn:summarize(dawn),shut:summarize(shut),prior:summarize(priorAngle)},
    ev:meta.exposure,strip,strips,disks,frames};
  fs.writeFileSync(path.join(dir,'measure.json'),JSON.stringify(result,null,2)+'\n');
  fs.writeFileSync(path.join(dir,'fibres.csv'),[Object.keys(records[0]).join(','),
    ...records.map(r=>Object.values(r).join(','))].join('\n')+'\n');
  console.log('Hatch',strips,disks);
  return result;
}
if(require.main===module) meter(process.argv[2]);
module.exports={measure,meter};
