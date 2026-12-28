// Browser-only status and setup shared by the homepage and both editors.
(()=>{
  'use strict';
  const local=location.protocol==='http:'&&['127.0.0.1','localhost'].includes(location.hostname);
  const base=new URL('../../../../',document.currentScript.src);
  const home=document.getElementById('renderer');
  let state={stage:local?'check':'offline'},timer,busy=false,dialog,link;
  const pending=()=>['install','remove','check'].includes(state.stage);
  const size=n=>Math.ceil(n/1048576).toLocaleString()+' MB';
  function label(){
    if(state.stage==='error')return 'Check renderer';
    if(pending())return state.detail||'Checking renderer…';
    return state.ready?'Local renderer ready':state.managed?'Enable local rendering':'Offline previews';
  }
  function update(next){
    const wasReady=!!state.ready;
    state=next;
    if(home){
      home.querySelector('button').textContent=label();
      home.querySelector('small').textContent=pending()?state.progress?state.progress+'%':'Please wait…':
        state.ready?'Ready to render custom views on this computer.':
        state.managed?(state.offline?'Included installer · ':'One-time download · ')+size(state.bytes)+' · '+size(state.required)+' free space needed':
        'Explore and save designs. Open the app to render new views.';
    }
    const connection=document.getElementById('connection');
    if(connection)connection.textContent=label();
    if(dialog?.open)paint();
    if(wasReady!==!!state.ready)window.dispatchEvent(new Event('rendererchange'));
    clearTimeout(timer);
    if(local)timer=setTimeout(()=>request(),pending()?800:20000);
  }
  async function request(action){
    if(!local)return;
    if(busy){if(action)setTimeout(()=>request(action),120);return}
    busy=true;
    try{
      const response=await fetch('/api/studio/'+(action?'renderer':'health'),{
        ...(action?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action})}:{}),
        signal:AbortSignal.timeout(6000),cache:'no-store',redirect:'error'
      });
      const data=await response.json();
      const next=action?data:data.renderer;
      if(!response.ok||!next?.stage)throw Error();
      update(next);
    }catch{update({stage:'error',detail:'Could not reach Materials Explorer. Reopen the app and try again.'})}
    finally{busy=false}
  }
  function paint(){
    const message=dialog.querySelector('p'),bar=dialog.querySelector('progress'),actions=dialog.querySelector('div');
    message.textContent=state.detail||(state.managed?state.offline?'Install the included renderer to make new images offline.':'Download the renderer once to make new images offline.':
      'Open the Materials Explorer app to render new views. You can keep editing and save a design file here.');
    dialog.querySelector('small').textContent=state.managed&&!pending()?
      size(state.bytes)+(state.offline?' archive · ':' download · ')+size(state.required)+' free space needed':'';
    bar.hidden=!pending();
    if(state.progress)bar.value=state.progress;else bar.removeAttribute('value');
    const key=[state.stage,state.installed,state.ready,state.managed].join('/');
    // Keep controls stable during local progress polls. Offline links depend on the design at each opening.
    if(local&&actions.dataset.mode===key)return;
    actions.dataset.mode=key;
    actions.replaceChildren();
    function button(text,action){
      const b=document.createElement('button');
      b.type='button';b.textContent=text;b.onclick=action;actions.append(b);
    }
    function anchor(text,url){
      const a=document.createElement('a');
      a.href=url;a.textContent=text;a.target='_blank';a.rel='noopener';actions.append(a);
    }
    if(state.stage==='install')button('Cancel setup',()=>request('cancel'));
    if(!pending()){
      if(state.managed){
        button(state.installed?'Repair renderer':state.stage==='error'?'Retry download':'Enable local rendering',()=>request('install'));
        if(state.installed)button('Remove renderer',()=>{
          if(confirm('Remove the downloaded renderer? Your designs and saved images will stay on this computer.'))request('remove');
        });
        if(home)button('Quit app',async()=>{
          if(!confirm('Quit Materials Explorer and stop any active renders? Save your designs first.'))return;
          const response=await fetch('/api/studio/quit',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'});
          if(response.ok){clearTimeout(timer);dialog.close();home.querySelector('small').textContent='The app has closed. Reopen it to continue.';home.querySelector('button').hidden=true}
        });
      }else{
        if(!local&&link){
          const target=new URL(link());
          message.textContent='Open Materials Explorer first. Continue only if the app’s address bar shows '+target.host+
            '. If the address differs, save this design as JSON and open the file in the app.';
          anchor('Continue with this design',target.href);
        }
        anchor('Setup guide',new URL('docs/getting-started.html',base));
      }
      if(local)button('Check again',()=>request('check'));
    }
    button('Close',()=>dialog.close());
  }
  function show(launchURL){
    link=launchURL;
    if(!dialog){
      dialog=document.createElement('dialog');
      dialog.id='renderer-setup';
      dialog.setAttribute('aria-labelledby','renderer-title');
      dialog.innerHTML='<h2 id="renderer-title">Local rendering</h2><p role="status"></p><progress max="100"></progress><small></small><div></div>';
      document.body.append(dialog);
    }
    paint();
    dialog.showModal();
    request();
  }
  window.Rendering={get ready(){return !!state.ready},show,label};
  home?.querySelector('button').addEventListener('click',()=>show());
  update(state);
  request();
  window.addEventListener('focus',()=>request());
})();
