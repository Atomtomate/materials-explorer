'use strict';
{
  const $=id=>document.getElementById(id);
  const items=window.surroundings;
  const hints={
    dawn:'Compare the leather, book spines and cup rim.',
    night:'Check the sky behind the brass shade.',
    press:'Follow the small gear into the drive and the strip out of the rollers.'
  };
  function slide(value) {
    $('cut').value=value;
    $('picture').style.setProperty('--split',value+'%');
  }
  $('cut').oninput=e=>slide(e.target.value);
  $('left').onclick=()=>slide(100);
  $('right').onclick=()=>slide(0);
  const buttons=document.querySelectorAll('#views button');
  function choose(b) {
    const key=b.dataset.view,label=b.textContent;
    for(const other of buttons) other.setAttribute('aria-pressed',String(other===b));
    for(const [id,stage] of [['before','base'],['after','pass']]){
      const img=$(id);
      img.src='evidence/'+key+'-'+stage+'.webp';
      img.width=key==='press'?1296:1664;
      img.height=key==='press'?976:936;
      img.alt=label+' · '+id+' the surroundings pass';
    }
    $('open').href=$('after').src;
    $('hint').textContent=hints[key];
  }
  buttons.forEach(b=>b.onclick=()=>choose(b));
  choose(buttons[0]);
  for(const name of new Set(items.map(o=>o.group)))$('group').add(new Option(name,name));
  const n=fn=>items.filter(fn).length;
  $('summary').textContent=items.length+' entries · '+n(o=>o.status==='Reworked')+' reworked · '+
    n(o=>o.status==='Control')+' controls. '+n(o=>o.draft>o.before)+' detail ratings rose. '+
    n(o=>o.draft<o.target)+' entries remain below target.';
  function show() {
    const query=$('search').value.toLowerCase().trim(), group=$('group').value,status=$('status').value;
    const matches=items.filter(o=>(!group||group===o.group)&&
      (!status||status===o.status||status==='Below target'&&o.draft<o.target||status==='Higher detail'&&o.draft>o.before)&&
      [o.name,o.id,o.note,o.group].join(' ').toLowerCase().includes(query));
    $('count').textContent=matches.length+' / '+items.length;
    $('rows').replaceChildren();
    for(const o of matches){
      const tr=$('rows').insertRow(),lead=tr.insertCell(),link=document.createElement('a'),caption=document.createElement('small');
      link.textContent=o.name;
      link.href='../../inventory/index.html#item='+encodeURIComponent(o.id);
      caption.textContent=o.group;lead.append(link,caption);
      for(const [label,value] of [['Importance',o.importance],['Detail',o.before+' → '+o.draft],['Target',o.target],['Result',o.status],['Inspection note',o.note]]){
        const td=tr.insertCell();td.textContent=value;td.dataset.label=label;
        if(label==='Detail'&&o.draft>o.before)td.className='up';
        if(label==='Target'&&o.draft<o.target)td.className='short';
        if(label==='Inspection note'&&o.next){
          const next=document.createElement('small'); next.textContent=o.next;td.append(next);
        }
      }
    }
    if(!matches.length)$('rows').insertRow().insertCell().textContent='No matches. Try another group or search.';
  }
  for(const id of ['search','group','status'])$(id).oninput=show;
  show();
}
