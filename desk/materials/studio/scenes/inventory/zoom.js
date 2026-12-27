(() => {
  'use strict';
  // The study has its own fixed lighting pair. It never writes the Mood model.
  window.StarGlassZoom = (data, studies, current, remember) => {
    if (!data?.views) return;
    const dialog = document.querySelector('#zoom');
    const get = selector => dialog.querySelector(selector);
    const trigger = document.querySelector('#inspect-detail');
    const subject = get('#zoom-subject'), frame = get('#zoom-frame'), picture = get('#zoom-image');
    const guide = get('#zoom-guide'), toggle = get('#zoom-toggle'), full = get('#zoom-full');
    const version = get('#zoom-version'), comparison = get('#zoom-comparison');
    const earlierButton = get('[data-version=earlier]'), revisedButton = get('[data-version=revised]');
    const ruler = get('#zoom-scale'), bar = get('#zoom-bar');
    const progress = get('#zoom-progress'), url = get('#zoom-url'), copied = get('#zoom-copy span');
    const levels = [...dialog.querySelectorAll('[data-factor]')];
    const lights = [...dialog.querySelectorAll('[data-light]')];
    const views = new Map(), pairs = new Map();
    const context = {
      'star-glass': 'Find the two stars above the cobalt press. Follow the rings down to their support.',
      'reading-lamp': 'Find the lamp beside the atlas. Follow the arm from its foot to the shade over the pages.',
      atlas: 'Find the atlas between the instrument and lamp. Look at how both covers meet the desk.'
    };
    for (const study of studies) {
      const crops = data.views[study.id];
      if (!Array.isArray(crops) || crops.length !== levels.length - 1 ||
          crops.some((v,i) => v.factor !== Number(levels[i+1].dataset.factor))) continue;
      views.set(study.id, [{factor:1, rect:[0,0,data.width,data.height], name:'The observatory',
        check:context[study.id]}, ...crops]);
      const pair = study.comparisons?.find(c => c.id === 'macro');
      if (pair?.left?.src && pair.left.label) pairs.set(study.id,pair);
      subject.add(new Option(study.name,study.id));
    }
    if (!views.size) return;
    let step = 0, light, showGuide = true, earlier = false, copyTimer;
    const pressed = (button,on) => button.setAttribute('aria-pressed',String(on));

    function closestLight() {
      const [h,m] = current().time.split(':').map(Number);
      const distance = t => Math.min(Math.abs(t),1440 - Math.abs(t));
      const time = h*60 + m;
      return distance(time - 375) <= distance(time) ? '0615-off' : '0000-on';
    }
    function save(hash) {
      if (!dialog.open) return;
      hash.set('zoom',levels[step].dataset.factor);
      hash.set('light',light);
      if (earlier) hash.set('earlier','1');
      if (subject.value !== current().study) hash.set('subject',subject.value);
    }
    function selection() {
      trigger.hidden = !views.has(current().study);
    }
    function resetCopy() {
      clearTimeout(copyTimer);
      copied.textContent = 'Copy link';
      url.hidden = true;
    }
    function locate() {
      const list = views.get(subject.value), next = list[step+1];
      pressed(toggle,showGuide && !!next);
      toggle.disabled = !next;
      toggle.title = !next ? 'Finest view' : (showGuide ? 'Hide' : 'Show') + ' the next area';
      guide.hidden = !showGuide || !next;
      if (!next) return;
      // Both rectangles are expressed in whole-room coordinates. Position the
      // guide inside the fitted image, excluding any space around the image.
      const [x,y,w,h] = list[step].rect, [left,top,width,height] = next.rect;
      Object.assign(guide.style, {
        left:(left-x)*100/w+'%', top:(top-y)*100/h+'%',
        width:width*100/w+'%', height:height*100/h+'%'
      });
      guide.firstElementChild.textContent = '+ ' + next.factor + '×';
      guide.title = 'Inspect ' + next.name + ' at ' + next.factor + '×';
      guide.setAttribute('aria-label',guide.title);
    }
    // The width of a gate is expressed in 1× room pixels, irrespective of how
    // many samples the native render adds. Only the fitted image sets CSS scale.
    function scaleReference() {
      const ref = data.scale?.[subject.value];
      if (!step || !Number.isFinite(ref?.mmPerPixel) || ref.mmPerPixel <= 0 ||
          !Array.isArray(ref.point) || ref.point.length !== 2 || !ref.point.every(Number.isFinite) ||
          typeof ref.label !== 'string' || !ref.label.trim()) return;
      const [x,y,w,h] = views.get(subject.value)[step].rect, [u,v] = ref.point;
      if (u<x || v<y || u>=x+w || v>=y+h) return;
      return {span:w*ref.mmPerPixel,label:ref.label};
    }
    function fitScale() {
      if (!dialog.open || ruler.hidden) return;
      const {span,label} = scaleReference();
      const width = picture.getBoundingClientRect().width;
      if (!width) return;
      const target = Math.min(96,width*.36,dialog.clientWidth*.15) * span/width;
      const unit = 10 ** Math.floor(Math.log10(target));
      const size = [1,2,5,10].reduce((a,b) =>
        Math.abs(target-b*unit) < Math.abs(target-a*unit) ? b : a) * unit;
      const mm = n => n.toLocaleString('en-US',{maximumSignificantDigits:3})+' mm';
      bar.style.width = width*size/span+'px';
      get('#zoom-unit').textContent = mm(size);
      get('#zoom-extent').textContent = '≈ '+mm(span)+' across at '+label;
      ruler.title = 'Local estimate on a plane parallel to the camera at '+label+'. Scale changes with depth.';
      ruler.setAttribute('aria-label','Scale bar, '+mm(size)+'. View width about '+mm(span)+'. '+ruler.title);
    }
    if (data.scale) {
      const resize = new ResizeObserver(fitScale);
      resize.observe(picture);
      resize.observe(dialog);
    }
    // Both historical and matched first-light pairs can be published. Keep
    // the controls tied to this subject's labels, without loading either file.
    function setSamples(button, side) {
      const count = side?.label?.match(/\b\d+ samples?\b/i)?.[0] || '';
      button.querySelector('small').textContent = count;
      return count;
    }
    function display(requestEarlier = false) {
      const id = subject.value;
      const {factor,name,check,rect} = views.get(id)[step];
      // Only the archived first-light close-up uses the identical 18× gate.
      // Its source stays out of the DOM until the requested version is earlier.
      const pair = factor === 18 && light === '0615-off' && pairs.get(id);
      earlier = !!pair && requestEarlier;
      version.hidden = comparison.hidden = !pair;
      toggle.hidden = !!pair;
      if (pair) {
        const left = setSamples(earlierButton,pair.left), right = setSamples(revisedButton,pair.right);
        pressed(earlierButton,earlier);
        pressed(revisedButton,!earlier);
        get('#zoom-visible').textContent = earlier ? 'Showing Earlier.' : 'Showing Revised.';
        get('#zoom-conditions').textContent = !left || !right ? '' : left === right
          ? 'Same light, camera and sample count.' : 'The model and sample count both changed.';
      }
      const path = earlier ? pair.left.src : factor === 1 ? '../edition/frames/'+light+'.webp'
        : '../edition/inspection/frames/'+id+'/'+light+'-'+factor+'.webp';
      const fixed = lights.find(b => b.dataset.light === light);
      const target = new URL(path,document.baseURI).href;
      const refocus = document.activeElement === guide;
      levels.forEach((b,i) => pressed(b,i===step));
      lights.forEach(b => pressed(b,b===fixed));
      get('#zoom-name').textContent = name;
      get('#zoom-check').textContent = check;
      picture.alt = subject.selectedOptions[0].textContent + ' · ' + name + ' · ' +
        factor + '× · ' + fixed.textContent + ' · ' + fixed.title;
      if (pair) picture.alt += ' · ' + (earlier ? pair.left.label : pair.right?.label || 'Revised');
      full.setAttribute('aria-label','Open full size image in a new tab, '+picture.alt);
      locate();
      if (refocus && guide.hidden) levels[step].focus({preventScroll:true});
      resetCopy();
      remember();
      // Reusing the overview when changing studies keeps the frame in place.
      if (picture.src === target && picture.naturalWidth && !frame.hidden) return;
      if (refocus) levels[step].focus({preventScroll:true});
      ruler.hidden = full.hidden = frame.hidden = true;
      progress.hidden = false;
      progress.textContent = 'Loading study…';
      picture.onload = () => {
        if (earlier && (picture.naturalWidth !== rect[2]*factor || picture.naturalHeight !== rect[3]*factor)) {
          progress.textContent = 'The earlier image does not match this view. Choose Revised to continue.';
          return;
        }
        frame.style.setProperty('--native',picture.naturalWidth+'px');
        frame.style.setProperty('--ratio',picture.naturalWidth/picture.naturalHeight);
        full.href = path;
        progress.hidden = true;
        full.hidden = frame.hidden = false;
        ruler.hidden = !scaleReference();
        fitScale();
      };
      picture.onerror = () => {
        progress.textContent = 'This image is unavailable. Try another magnification or study light.';
      };
      picture.src = path;
    }
    function open(id, index, fixed, requestEarlier = false) {
      subject.value = id;
      step = index;
      light = lights.some(b => b.dataset.light === fixed) ? fixed : closestLight();
      showGuide = true;
      if (!dialog.open) dialog.showModal();
      display(requestEarlier);
      levels[step].focus({preventScroll:true});
    }
    function restore(args) {
      const id = args.get('subject') || current().study;
      const index = levels.findIndex(b => b.dataset.factor === args.get('zoom'));
      if (views.has(id) && index >= 0) open(id,index,args.get('light'),args.get('earlier') === '1');
      else if (dialog.open) dialog.close();
    }
    function go(index) {
      if (index >= 0 && index < levels.length && index !== step) {
        step = index;
        display();
      }
    }
    trigger.onclick = () => open(current().study,0);
    subject.onchange = () => display();
    earlierButton.onclick = () => display(true);
    revisedButton.onclick = () => display();
    levels.forEach((button,i) => { button.onclick = () => go(i); });
    lights.forEach(button => { button.onclick = () => {
      if (light === button.dataset.light) return;
      light = button.dataset.light;
      display();
    }; });
    toggle.onclick = () => { showGuide = !showGuide; locate(); };
    guide.onclick = () => go(step+1);
    get('#zoom-close').onclick = () => dialog.close();
    dialog.onclose = () => {
      if (dialog.open) return;
      resetCopy();
      remember();
    };
    dialog.onkeydown = event => {
      if (event.altKey || event.ctrlKey || event.metaKey || event.target.matches('select,input')) return;
      const keys = {ArrowLeft:step-1, ArrowRight:step+1, '-':step-1, '+':step+1,
        '=':step+1, Home:0, End:levels.length-1};
      if (!Object.hasOwn(keys,event.key)) return;
      event.preventDefault();
      go(keys[event.key]);
      levels[step].focus({preventScroll:true});
    };
    get('#zoom-copy').onclick = async () => {
      const link = location.href;
      try {
        await navigator.clipboard.writeText(link);
        if (!dialog.open || link!==location.href) return;
        copied.textContent = 'Copied';
        clearTimeout(copyTimer);
        copyTimer = setTimeout(resetCopy,2500);
      } catch {
        if (!dialog.open || link!==location.href) return;
        url.value = link;
        url.hidden = false;
        url.select();
      }
    };
    return {selection,save,restore};
  };
})();
