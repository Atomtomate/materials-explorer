'use strict';
// A reading list for the author. Never writes to a session or judges acceptance.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const root = path.dirname(__dirname);
const sessions = ['whole','air','sky','water','glass','signal','fluids','dust','benchmarks','indoor'];
const receipt = path.join(__dirname, 'reviewed.json');
const read = f => JSON.parse(fs.readFileSync(f, 'utf8'));
const digest = f => crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
const posix = p => p.split(path.sep).join('/');

// Verify archived prints against the owning study, including charts omitted
// from report.json. Host revisions are disclosed separately from broken prints.
function evidence(id,dir,row,plates) {
  const name = id==='dust' ? 'meter.json' : 'measurements.json';
  if (!row.files[name]) return {issues:row.status==='verified' ? ['Missing '+name] : []};
  const m=read(path.join(dir,name)), sources={}, prints={}, issues=[], hostChanges=[];
  function addInputs(inputs) {
    for(const [key,hash] of Object.entries(inputs||{})) {
      const file=/\.(?:py|cjs)$/.test(key) ? key : key+'.py';
      if (sources[file] && sources[file]!==hash) issues.push('Mixed sources '+file);
      sources[file]=hash;
    }
  }
  // Some follow-ups freeze a complete folder, including its JSON and reader.
  function addBundle(folder,hashes,target=sources) {
    for(const [rel,hash] of Object.entries(hashes||{})) {
      const file=path.posix.join(folder,rel);
      if (target[file] && target[file]!==hash) issues.push('Mixed archives '+file);
      target[file]=hash;
    }
  }
  function addPrints(items,key) {
    for(const [tag,value] of Object.entries(items)) {
      prints['plates/'+tag+'.webp']=key ? value[key] : value;
    }
  }
  if(id==='air') {
    addPrints(m,'plateHash');
    for(const r of Object.values(m)) addInputs(r.meta.source);
    for(const [manifest,variant] of [['reach/metrics.json'],['reach/trials/A/receipt.json','wind.py'],['reach/trials/C/receipt.json','wall.py']]){
      if(!row.files[manifest])continue;
      const folder=path.posix.dirname(manifest), book=read(path.join(dir,manifest));
      addBundle(folder,book.source);
      if(variant)addBundle(folder,{[variant]:book.variant});
      const location=variant ? folder : folder+'/plates';
      for(const [tag,f] of Object.entries(book.frames)){
        prints[location+'/'+tag+'.webp']=f.plateHash;
        if(f.rawHash)prints[location+'/raw/'+tag+'.webp']=f.rawHash;
      }
    }
    if(row.files['reach/angles/metrics.json']){
      const m=read(path.join(dir,'reach/angles/metrics.json'));
      addBundle('reach',{'broad.py':m.source,'angles.cjs':m.calculator,'angles/readings.js':m.index});
      for(const [name,f] of Object.entries(m.frames))prints['reach/angles/'+name+'.webp']=f.plateHash;
    }
    if(row.files['reach/transfer/metrics.json']){
      const transfer=read(path.join(dir,'reach/transfer/metrics.json'));
      addBundle('reach',transfer.inputs);
      for(const row of Object.values(transfer.pairs))for(const tag of ['D','F']){
        const f=row[tag];
        addBundle('reach',{[f.file]:f.hash},prints);
      }
    }
    if(row.files['reach/shore/sunbreak.json']){
      const sun=read(path.join(dir,'reach/shore/sunbreak.json'));
      for(const [name,hash] of Object.entries(sun.inputs))
        addBundle(['wall.py','wind.py','drift.py'].includes(name)?'.':'reach',{[name]:hash});
    }
    if(row.files['reach/shore/eyelet.json']){
      const cap=read(path.join(dir,'reach/shore/eyelet.json'));
      addBundle('reach',{...cap.inputs,'eyelet.cjs':cap.meter});
    }
    for(const label of ['E','F','G']){
      const folder='reach/shore/'+label, key=folder+'/metrics.json';
      if(!row.files[key])continue;
      const book=read(path.join(dir,key));
      addBundle(folder,{'drift.py':book.source,'audit.json':book.check});
      addBundle('reach',{'../wall.py':book.wall,'../wind.py':book.wind,'shore.py':book.script,'shore.cjs':book.meter});
      for(const panels of Object.values(book.sets)){
        for(const tag of ['open','D',label]){
          const f=panels[tag];
          addBundle(folder,{[f.file]:f.hash},prints);
        }
      }
    }
  } else if(id==='water') {
    addPrints(m.results,'webp');
    addInputs(m.sources);
    if (row.files['assembly/meter.json']) {
      const pairs=read(path.join(dir,'assembly/meter.json'));
      for(const [tag,item] of Object.entries(pairs)) {
        prints['assembly/'+tag+'.webp']=item.image;
        // The first nine pairs use the archived runner. Four are retained
        // solely to reproduce a coordinate assignment error documented by T3.
        addInputs({'legacy/assembly.py':item.runner,'module.py':item.water});
        if(item.variantSource) addInputs({'shoal.py':item.variantSource});
      }
    }
    if(row.files['assembly/aligned/meter.json']){
      const repaired=read(path.join(dir,'assembly/aligned/meter.json'));
      for(const tag of ['day-layout','day-both','shelf-both','dawn-both']){
        const item=repaired[tag];
        prints['assembly/aligned/'+tag+'.webp']=item.image;
        addInputs({'assembly.py':item.runner,'module.py':item.water,
                   'shoal.py':item.variantSource,'alignment.py':item.alignmentSource});
      }
    }
    if(row.files['assembly/aligned/turned.json']) {
      const turn=read(path.join(dir,'assembly/aligned/turned.json'));
      for(const tag of ['day','shelf','dawn']){
        const item=turn[tag];
        prints['assembly/aligned/'+tag+'-turned.webp']=item.image;
        addInputs({'turn_run.py':item.runner,'turned.py':item.variantSource,'alignment.py':item.alignmentSource});
      }
    }
    if(row.files['assembly/smalt/meter.json']){
      const smalt=read(path.join(dir,'assembly/smalt/meter.json'));
      for(const tag of ['day-turned','shelf-turned','day-smalt','shelf-smalt','repeat-stone','repeat-smalt']){
        const item=smalt[tag];
        if(tag.endsWith('-turned')){
          if(prints['assembly/aligned/'+tag+'.webp']!==item.image) issues.push('Unmatched control '+tag);
        } else {
          prints['assembly/smalt/'+tag+'.webp']=item.image;
          addInputs(item.code);
        }
      }
    }
    if(row.files['assembly/aligned/approach-meter.json']){
      const {held,moved}=read(path.join(dir,'assembly/aligned/approach-meter.json'));
      if(prints['assembly/smalt/day-smalt.webp']!==held.image) issues.push('Unmatched T3 indigo control');
      prints['assembly/aligned/day-approach.webp']=moved.image;
      addInputs(moved.source);
    }
    if(row.files['lee/evidence.json']){
      const lee=read(path.join(dir,'lee/evidence.json'));
      for(const [file,hash] of Object.entries(lee.local))
        addBundle('lee',{[file]:hash},/\.(webp|png)$/.test(file)?prints:sources);
    }
    if(row.files['lantern/evidence.json']){
      const lamp=read(path.join(dir,'lantern/evidence.json'));
      addBundle('lantern',lamp.inputs);
      addBundle('lantern',{'compare.html':lamp.viewer});
      addBundle('lantern',{...lamp.plates,...lamp.plots},prints);
    }
    if(row.files['shelter/evidence.json']){
      const shelter=read(path.join(dir,'shelter/evidence.json'));
      addBundle('shelter',shelter.tools);
      addBundle('shelter',shelter.images,prints);
    }
  } else if(id==='sky' || id==='signal') {
    Object.assign(prints,m.prints);
    addInputs(m.source);
    if(id==='sky' && row.files['followup/measurements.json']){
      const second=read(path.join(dir,'followup/measurements.json'));
      addBundle('followup',second.prints,prints);
      for(const [key,hash] of Object.entries(second.local))
        addBundle(['module.py','cumulus.py','spire.py','tight.py'].includes(key)?'.':'followup',{[key]:hash});
    }
    if(id==='signal') {
      addInputs(m.array.source);
      if(row.files['size/readings.json']){
        const study=read(path.join(dir,'size/readings.json'));
        addBundle('size',study.plates,prints);
        for(const [file,sheet] of Object.entries(study.sheets))prints[file]=sheet.sha256;
        if(row.files['size/manifest.json'])addBundle('size',read(path.join(dir,'size/manifest.json')));
        else issues.push('Missing size/manifest.json');
      }
      if(row.files['edge/readings.json']){
        const study=read(path.join(dir,'edge/readings.json'));
        addBundle('edge',study.plates,prints);
        if(row.files['edge/manifest.json'])addBundle('edge',read(path.join(dir,'edge/manifest.json')));
        else issues.push('Missing edge/manifest.json');
      }
      // Check the mounted crops separately from the free-standing jewel.
      if(row.files['globe/readings.json']){
        Object.assign(prints,read(path.join(dir,'globe/readings.json')).plates);
        const manifest='globe/manifest.json';
        if(row.files[manifest]){
          for(const [file,hash] of Object.entries(read(path.join(dir,manifest)))) {
            if(row.files['globe/'+file]!==hash) issues.push('Check fitted signal '+file);
          }
        } else issues.push('Missing '+manifest);
      }
    }
    if(m.context) {
      for(const [key,hash] of Object.entries(m.context.source)) {
        if(row.files[key]) addInputs({[key]:hash});
        else if(!fs.existsSync(path.join(root,key)) || digest(path.join(root,key))!==hash) hostChanges.push(key);
      }
    }
  } else if(id==='glass') {
    addPrints(m.webp);
    addInputs(m.source);
    if(row.files['review/receipts.json']){
      const book=read(path.join(dir,'review/receipts.json'));
      addInputs(book.source);addInputs(book.analysis);
      for(const {file,sha256} of Object.values(book.prints))prints['review/'+file]=sha256;
      const follow=read(path.join(dir,'review/report.json'));
      for(const {file} of follow.plates)if(!prints['review/'+file])issues.push('Missing matched T4 '+file);
    }
  } else if(id==='fluids' || id==='dust') {
    addPrints(m.frames,'plate');
    if(id==='fluids') {
      for(const r of Object.values(m.frames)) addInputs(r.source);
      if(row.files['host-measurements.json']){
        const installed=read(path.join(dir,'host-measurements.json'));
        addInputs(installed.source);
        for(const [tag,frame] of Object.entries(installed.frames))
          prints['plates/host/'+tag+'.webp']=frame.plate;
      }
      for(const ledger of ['depth-measurements.json','light-measurements.json']){
        if(row.files[ledger]){
          for(const [tag,frame] of Object.entries(read(path.join(dir,ledger)))){
            addInputs(frame.source);
            prints['plates/host/'+tag+'.webp']=frame.plate;
          }
        }
      }
    }
    else {
      addInputs({'module.py':m.module,'study.py':m.runner});
      if (row.files['details.json']) {
        const d=read(path.join(dir,'details.json'));
        prints['plates/detail.webp']=d.comparisonImage;
        prints['phone.png']=d.phoneImage;
        addInputs({'print_detail.py':d.script});
      }
      if(row.files['aperture.json']){
        const aperture=read(path.join(dir,'aperture.json'));
        addInputs({'fixed_aperture.py':aperture.script});
        if(row.files['fit_light.json']!==aperture.fitLight)issues.push('Mismatched T7 shut pair');
      }
      if(row.files['fit_open.json']) {
        const f=read(path.join(dir,'fit_open.json'));
        addInputs({'fit_compare.py':f.program,'sorted_lint.py':f.variant,'fit_meter.py':f.reader});
      }
      if(row.files['transition.json']) {
        const t=read(path.join(dir,'transition.json'));
        addInputs({'module.py':t.module,'study.py':t.study,...t.source});
      }
    }
  }
  for(const [key,hash] of Object.entries({...sources,...prints})) {
    const actual = key==='../../../concepts/transport/bench/run.py'
      ? digest(path.resolve(dir,key)) : row.files[key];
    if(!hash || actual!==hash) issues.push('Check archived digest '+key);
  }
  for(const p of plates) if(!prints[p.file]) issues.push('Unrecorded print '+p.file);
  return {issues,hostChanges,prints:Object.keys(prints).length,sources:Object.keys(sources).length};
}

// Link today's published views to their original receipts. A new output size or
// sample count can use identical scene sources and still give a different image.
function published(review,records,files) {
  const inputs=Object.entries(review.source).sort(([a],[b])=>a<b?-1:a>b?1:0);
  const set=crypto.createHash('sha256').update(JSON.stringify(inputs)).digest('hex');
  const issues=[],frames=[];
  for(const mood of ['dawn','day','night']){
    const plate=review.plates[mood],meta=review.main[mood];
    if(!plate || !meta || !plate.source || files[plate.href]!==plate.sha256){
      issues.push('Check published '+mood+' image');
      continue;
    }
    const matches=records.filter(f=>f.mood===mood && f.sourcePNG===plate.source && f.sourceSet===set
      && f.samples===meta.samples && f.seed===meta.seed && f.azimuth===meta.natural.azimuth
      && f.size[0]===plate.width && f.size[1]===plate.height && String(f.size)===String(meta.size));
    if(matches.length!==1){
      issues.push('Review published '+mood+' in a desk receipt set');
      continue;
    }
    const f=matches[0];
    frames.push({mood,run:f.run,receipt:f.receipt,size:f.size,samples:f.samples,azimuth:f.azimuth});
  }
  return {frames,issues};
}

function inspect(id, n) {
  const intro = id === 'benchmarks';
  const indoor = id==='indoor';
  const dir = intro ? path.join(root,'../../concepts/transport') : indoor ? path.join(root,'../studies') : n ? path.join(root, id) : root;
  const report = path.join(dir,'report.json');
  const row = {session:'T'+n, id, status:n ? 'pending' : 'see coordinator ledger', files:{}};
  if (intro) Object.assign(row,{session:'Bench',status:'see transport evidence'});
  if (indoor) Object.assign(row,{session:'Room',status:'see object studies'});
  const selected=new Map();
  if (indoor) {
    for(const item of Object.values(read(path.join(__dirname,'room.json')))){
      for(const sample of [item.a,item.b])selected.set(sample.filename,sample.sha);
    }
    const {bead,cover}=read(path.join(__dirname,'indoor.json'));
    for(const sample of [...Object.values(bead),...Object.values(cover)])selected.set(sample.file,sample.hash);
  }
  const issues = [];
  if (!fs.existsSync(dir)) return {...row, issues:['Folder absent']};
  function scan(folder) {
    for (const e of fs.readdirSync(folder,{withFileTypes:true})) {
      const file = path.join(folder,e.name);
      const rel = posix(path.relative(dir,file));
      if (e.isDirectory()) {
        if (e.name.startsWith('.') || e.name === '__pycache__') continue;
        if (!n && folder === dir && [...sessions,'art','synthesis'].includes(e.name)) continue;
        scan(file);
      } else if (e.isFile() && /\.(?:json|csv|md|py|cjs|js|html|css|webp|svg|png)$/i.test(e.name)) {
        // In the related indoor tree track handoffs and supporting records,
        // plus the measured prints. Other object assets have separate owners.
        if(indoor&&!selected.has(rel)&&!rel.endsWith('.md')&&
           !/\/(?:ray-data|diagnostics|brass|limb|witness|measure)\.(?:js|cjs|py)$/.test(rel))continue;
        row.files[rel] = digest(file);
      }
    }
  }
  scan(dir);
  if(!n && row.files['review.js']){
    const records=fs.readdirSync(__dirname).filter(s=>/^desk-.*\.json$/.test(s))
      .flatMap(file=>read(path.join(__dirname,file)));
    const out=published(require('../review.js'),records,row.files);
    row.published=out.frames;
    issues.push(...out.issues);
  }
  if (intro) {
    if (!row.files['evidence.js'] || !row.files['guide.js']) issues.push('Missing bench record');
  } else if(indoor){
    for(const topic of ['atlas','reading_lamp','star_glass']){
      if(!row.files[topic+'/INVESTIGATION.md'])issues.push('Missing study '+topic);
    }
    for(const [rel,want] of selected)if(row.files[rel]!==want)issues.push('Check indoor print '+rel);
    row.archived=selected.size;
  } else if (fs.existsSync(report)) {
    const r = read(report);
    row.status = r.status;
    row.ready = r.ready;
    if (n && r.id !== id) issues.push('Unexpected id '+r.id);
    if (n) {
      for (const key of ['status','control','field','held','result','limits','next']) {
        if (!r[key]?.trim()) issues.push('Missing '+key);
      }
      if (!r.sources?.length || r.sources.some(s=>!s.title || !s.use || !s.url)) issues.push('Incomplete source');
      const plates = r.plates || [];
      row.plates = plates.length;
      if (plates.some(p=>!p.label?.trim()) || new Set(plates.map(p=>p.label)).size !== plates.length) issues.push('Check plate labels');
      if (new Set(plates.map(p=>p.file)).size < 2) issues.push('Fewer than two plates');
      for (const p of plates) if (!row.files[p.file]) issues.push('Missing '+p.file);
      if (!row.files['module.py']) issues.push('Missing module');
      const check=evidence(id,dir,row,plates);
      if (check.prints) row.archived=check.prints;
      if (check.sources) row.inputs=check.sources;
      if (check.hostChanges?.length) row.hostChanges=check.hostChanges;
      issues.push(...check.issues);
    }
  } else if (n) issues.push('No report');
  if (issues.length) row.issues = issues;
  return row;
}

function changes(row, prior) {
  if (!prior) return ['new session'];
  const names = new Set([...Object.keys(prior.files), ...Object.keys(row.files)]);
  return [...names].filter(key=>row.files[key] !== prior.files[key]);
}

function hostChanges(dir) {
  const inputs = read(path.join(root,'signal/globe/lock.json'));
  const missing=[], changed=[];
  for(const [key,hash] of Object.entries(inputs)) {
    const file=path.join(dir,key);
    if(!fs.existsSync(file)) missing.push(key);
    else if(digest(file)!==hash) changed.push(key);
  }
  return {count:Object.keys(inputs).length,missing,changed};
}

function main(flags) {
  if(flags.includes('--host')) {
    if(flags.length!==2 || flags[0]!=='--host') throw Error('Usage: --host STUDIO_ROOT');
    const {count,missing,changed}=hostChanges(flags[1]);
    console.log('Frozen harbour · '+(count-missing.length-changed.length)+' of '+count+' inputs agree');
    if(missing.length) console.log('Missing '+missing.join(', '));
    if(changed.length) console.log('Changed '+changed.join(', '));
    if(missing.length || changed.length) process.exitCode=1;
    return;
  }
  if(flags.length>1 || (flags.length && !['--record','--check'].includes(flags[0]))) {
    throw Error('Choose --check, --record, --host STUDIO_ROOT or no arguments');
  }
  const rows = sessions.map(inspect);
  const old = fs.existsSync(receipt) ? read(receipt).sessions : [];
  let changed = false;
  for (const row of rows) {
    const diff = changes(row,old.find(x=>x.id===row.id));
    const status = row.status + (row.plates == null ? '' : ', '+row.plates+' listed plates');
    const label=row.session==='Bench' ? 'Bench · transport' : row.id==='indoor' ? 'Room · object studies' : row.session+' '+row.id;
    const archived = row.archived ? ' ('+row.archived+' archived)' : '';
    console.log(label, '·', status+archived, '·', diff.length ? 'review '+diff.join(', ') : 'unchanged');
    if(row.published?.length===3){
      const f=row.published;
      console.log('  Published · '+[...new Set(f.map(s=>s.run))].join(', ')+' · '+
        [...new Set(f.map(s=>s.size.join('×')+' at '+s.samples+' samples'))].join(', ')+
        ' · dawn '+f[0].azimuth+'°');
    }
    if (row.id==='water' && row.files['REGISTRATION.md'])
      console.log('  Four historical T3 prints superseded · use water/assembly/aligned · see water/REGISTRATION.md');
    if (row.hostChanges) console.log('  Historical context used a different '+row.hostChanges.join(', '));
    if (row.issues) console.log('  '+row.issues.join(', '));
    if (diff.length || row.issues) changed = true;
  }
  if (flags.includes('--record')) {
    if (rows.some(x=>x.issues)) throw Error('Review incomplete reports before recording');
    fs.writeFileSync(receipt, JSON.stringify({reviewedUTC:new Date().toISOString(),sessions:rows},null,2)+'\n');
  } else if (flags.includes('--check') && changed) process.exitCode = 1;
}
if (require.main === module) main(process.argv.slice(2));
module.exports = {changes,inspect,hostChanges,published};
