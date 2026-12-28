'use strict';
// node scenes/tide_gate/air/reach/shore.cjs CACHE/shore [--variant=E] [--save]
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const sharp=require('node:module').createRequire(require.resolve('../../../../composer/package.json'))('sharp');
const m=require('./meter.cjs');
const digest=f=>createHash('sha256').update(fs.readFileSync(f)).digest('hex');
const read=f=>JSON.parse(fs.readFileSync(f,'utf8'));
const local=f=>path.join(__dirname,f);
const mean=a=>a.reduce((s,n)=>s+n,0)/a.length;
const sd=a=>Math.sqrt(mean(a.map(v=>(v-mean(a))**2)));
const median=a=>{const x=a.slice().sort((i,j)=>i-j);return .5*(x[(x.length-1)>>1]+x[x.length>>1]);};
const round=(_,v)=>typeof v==='number'?+v.toPrecision(8):v;
const rect=[1260,396,1512,594];

function section(f,open) {
  const values=[];
  for(let x=1440;x<1504;x+=4){
    const stack=[];
    for(let y=416;y<488;y+=4){
      const box=[x,y,x+4,y+4];
      const delta=m.at(f,box).blocks-m.at(open,box).blocks;
      stack.push(delta);
    }
    const positive=stack.map(t=>Math.max(0,t)),all=positive.reduce((a,b)=>a+b);
    const peak=Math.max(...positive),index=positive.indexOf(peak);
    const total=all||1;
    const centre=positive.reduce((s,a,i)=>s+a*(418+4*i),0)/total;
    const spread=Math.sqrt(positive.reduce((s,a,i)=>s+a*(418+4*i-centre)**2,0)/total);
    let l=index,r=index;
    while(l>0&&positive[l-1]>=peak*.5)l--;
    while(r<positive.length-1&&positive[r+1]>=peak*.5)r++;
    values.push({x:x+2,delta:stack,peak,peakY:418+4*index,centre,spread,
      width:peak>0?4*(1+r-l):0,positive:all,lower:positive.slice(14).reduce((a,b)=>a+b),
      upper:positive.slice(0,9).reduce((a,b)=>a+b)});
  }
  const avg=name=>mean(values.map(e=>e[name]));
  const half=values.map(e=>e.width);
  return {box:[1440,416,1504,488],cell:4,values,peak:avg('peak'),area:avg('positive')/18,
          lower:avg('lower')/avg('positive'),upper:avg('upper')/avg('positive'),
          centre:avg('centre'),sd:avg('spread'),widthMedian:median(half),
          widthSD:sd(half),widthRange:[Math.min(...half),Math.max(...half)]};
}

function compare(f,g,box){
  const [l,t,r,b]=box;
  assert(l>=Math.max(f.left,g.left)&&t>=Math.max(f.top,g.top));
  assert(r<=Math.min(f.left+f.w,g.left+g.w)&&b<=Math.min(f.top+f.h,g.top+g.h));
  const diff=[];
  for(let y=t;y<b;y++)for(let x=l;x<r;x++)
    diff.push(f.signal[(y-f.top)*f.w+x-f.left]-g.signal[(y-g.top)*g.w+x-g.left]);
  return {n:diff.length,box,signed:mean(diff),absolute:mean(diff.map(Math.abs)),
          medianAbsolute:median(diff.map(Math.abs))};
}

async function audit(folder,variant,save){
  const wind=digest(local('../wind.py')),wall=digest(local('../wall.py'));
  const check=read(path.join(folder,variant,'audit.json')),source=check.inputs['drift.py'];
  assert.equal(check.inputs['wind.py'],wind);
  assert.equal(check.inputs['wall.py'],wall);
  assert.equal(check.inputs['check_drift.py'],digest(local('check_drift.py')));
  assert.equal(source,digest(path.join(folder,variant,'drift.py')));
  const measured=fs.readdirSync(path.join(folder,variant))
    .filter(n=>/^day-wind-bank-off-\d+-24\.json$/.test(n)).map(n=>Number(n.split('-')[4])).sort();
  assert(measured.length);
  const out=local('shore/'+variant);
  if(save)fs.mkdirSync(out,{recursive:true});
  const ledger={variant,source,wind,wall,check:digest(path.join(folder,variant,'audit.json')),
                seeds:measured,script:digest(local('shore.py')),meter:digest(__filename),sets:{}};
  for(const seed of measured) {
    const set=ledger.sets[seed]={};
    const captures={};
    for(const label of ['open','D',variant]){
      const raw=['day',label==='open'?'open':'wind','bank','off',seed,24].join('-');
      const root=path.join(folder,label);
      const rec=read(path.join(root,raw+'.json'));
      assert.deepEqual(rec.shore,{name:label,script:ledger.script,wall,wind});
      const f=captures[label]=m.load(root,raw);
      assert.equal(f.meta.variant,label==='open'?null:label==='D'?wall:source);
      assert.deepEqual(f.meta.rect,rect);
      assert.deepEqual(f.meta.gate,[1536,864]);
      assert(!Object.values(f.meta.lights).some(Boolean));
      for(const k of ['mood','seed','samples','rect','ev','volumeBounces','lights',
                      'neighbours','device','version','gate','indirectClamp'])
        assert.deepEqual(f.meta[k],captures.open.meta[k],k);
      const a=set[label]={meta:f.meta,stripes:m.stripes(f),display:await m.display(f,f.png)};
      if(label!=='open')a.outer=section(f,captures.open);
      if(save){
        const name=label+'-'+seed+'.webp',file=path.join(out,name);
        await sharp(f.png).webp({lossless:true,effort:4}).toFile(file);
        assert.deepEqual(await m.display(f,file),a.display);
        Object.assign(a,{file:name,hash:digest(file)});
      }
      console.log(seed,label,a.outer?JSON.stringify({...a.outer,values:undefined},round):'No marine layer');
    }
    const d=captures.D,v=captures[variant];
    assert.equal(d.meta.airObjects,v.meta.airObjects);
    set.comparison={outer:compare(v,d,[1440,416,1504,488]),
                    pier:compare(v,d,[1332,416,1368,488]),
                    cap:compare(v,d,[1400,432,1413,448]),
                    water:compare(v,d,[1346,492,1365,495])};
    const full=path.resolve(folder,'../final'),tag='day-wind-inlet-off-'+seed+'-24';
    if(fs.existsSync(path.join(full,tag+'.json'))){
      const wide=m.load(full,tag);
      assert.equal(wide.meta.variant,wall);
      assert.equal(wide.meta.neighbours,d.meta.neighbours);
      set.context={receipt:wide.meta.receipt,whole:compare(d,wide,rect),
                   outer:compare(d,wide,[1440,416,1504,488])};
    }
    console.log('Change',seed,JSON.stringify(set.comparison,round));
  }
  if(save){
    for(const name of ['audit.json','drift.py'])
      fs.copyFileSync(path.join(folder,variant,name),path.join(out,name));
    fs.writeFileSync(path.join(out,'metrics.json'),JSON.stringify(ledger,round,2)+'\n');
    const index={};
    for(const [seed,set] of Object.entries(ledger.sets))for(const label of ['D',variant,'open']){
      const {file,outer,meta}=set[label];
      index['shore-'+label+'-'+seed]={rect:meta.rect,file:'shore/'+variant+'/'+file,
        lower:outer?.lower,peak:outer?.peak,spread:outer?.sd};
    }
    const deck={variant,seeds:measured,index};
    fs.writeFileSync(local('shore/readings.js'),'const shoreline = '+JSON.stringify(deck,round)+';\n');
  }
  return ledger;
}

if(require.main===module){
  const args=process.argv.slice(2);
  const variant=args.find(s=>s.startsWith('--variant='))?.split('=')[1]||'E';
  assert(/^[E-G]$/.test(variant));
  audit(args[0],variant,args.includes('--save')).catch(e=>{console.error(e);process.exitCode=1;});
}
module.exports={audit,compare,section};
