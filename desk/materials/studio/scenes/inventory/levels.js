// Both scene inventories compare construction on a five-level scale.
// Visual reviews and approval status are separate from these measurements.
(() => {
  'use strict';
  const missing=n=>n==null||n==='';
  const score=n=>missing(n)?'—':n+'/5';
  function detailGap(row){
    const level=row.verified??row.detail;
    return missing(level)||missing(row.target)?null:row.target-level;
  }
  function element(tag,cls,text){
    const el=document.createElement(tag);
    if(cls)el.className=cls;
    if(text!=null)el.textContent=text;
    return el;
  }
  function metric(label,n,colour){
    const row=element('div','metric');
    const bars=element('span',colour?'level '+colour:'level');
    bars.setAttribute('aria-hidden','true');
    for(let i=1;i<=5;i++)bars.append(element('i',i<=n?'on':''));
    row.append(element('span','',label),bars,element('b','',missing(n)?'—':n+' / 5'));
    return row;
  }
  function render(container,row,staged=false){
    if(staged){
      // These editions have a single assessment, with no draft or approvals.
      container.replaceChildren(metric('Importance',row.importance),metric('Detail',row.detail,'detail'),
        metric('Target detail',row.target,'target'));
      return;
    }
    const heading=element('div','metric-head');
    const importance=element('span','','Importance ');
    importance.append(element('b','',score(row.importance)));
    heading.append(element('strong','','Construction detail'),importance);
    const lines=[heading];
    if(row.verified!==row.detail)lines.push(metric('Original',row.detail,'original'));
    lines.push(metric('Verified',row.verified,'detail'));
    const draft=!missing(row.draftDetail);
    if(draft)lines.push(metric('Draft',row.draftDetail,'draft'));
    lines.push(metric('Target',row.target,'target'));
    const gap=detailGap(row);
    const progress=gap==null?'No detail comparison available.':gap>0?
      'Verified detail is '+gap+(gap===1?' level':' levels')+' below target.':'Verified detail meets the target.';
    lines.push(element('p','detail-gap',progress+(draft?' The draft is unverified.':'')));
    container.replaceChildren(...lines);
  }
  window.SceneLevels={detailGap,score,render};
})();
