'use strict';
const assert = require('node:assert/strict');

// An exported study travels without the rest of the application. Keep its
// own controls, but replace cross-page navigation with a local way home.
module.exports = function standalone(html, renderHeader) {
  const styles = /<link rel="stylesheet" href="[^"]*\/navigation\.css">\s*/;
  const scripts = /<script defer src="[^"]*\/(?:navigation|workspace)\.js"><\/script>\s*/g;
  const context = /<header id="mx-context"[^>]*>([\s\S]*?)<\/header>/;
  assert(styles.test(html) && html.match(scripts)?.length === 2 && context.test(html),
    'Expected the Materials Explorer navigation and page controls');
  return html.replace(styles, '').replace(scripts, '').replace(context, (_, controls) => {
    const local = controls.replace(/<a data-mx-link="[^"]+"[^>]*>[\s\S]*?<\/a>/g, '').trim();
    return renderHeader(local);
  });
};
