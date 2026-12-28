// Local preview and QA in a temporary, offline browser context.
const {existsSync} = require('node:fs');
const {join,resolve} = require('node:path');
const {pathToFileURL} = require('node:url');
const dependency = require('node:module').createRequire(
  join(__dirname, '../desk/materials/studio/composer/package.json')
);
async function launch(){
  const {chromium}=dependency('playwright');
  const executablePath=[process.env.CHROME_PATH, process.env.CHROME, 'C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find(p=>p&&existsSync(p));
  const b=await chromium.launch({executablePath,headless:true,downloadsPath:resolve('.qa','downloads'), args:['--disable-background-networking','--disable-component-update','--disable-sync','--no-default-browser-check']});
  return b;
}
const file = p=>pathToFileURL(resolve(p)).href;
async function settle(page){
  await page.evaluate(async()=>{await document.fonts.ready; await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));});
  await page.waitForTimeout(100);
}
// Follow the same disclosures as a visitor. Never force a click on hidden
// links, especially in the phone layout or from a sticky toolbar.
async function navigationLink(page,selector){
  const link=page.locator(selector).first();
  await link.waitFor({state:'attached'});
  if(!await link.isVisible()){
    const menu=await link.evaluate(el=>{
      const choices=el.closest('.mx-choices');
      return choices?'#mx-primary button[aria-controls="'+choices.id+'"]':'#mx-toggle';
    });
    await page.click(menu);
  }
  await link.waitFor({state:'visible'});
  return link;
}
module.exports={launch,file,dependency,settle,navigationLink};
