'use strict';
// These two published comparisons live beside private study tools. Keep their
// desktop and HTTP exceptions identical, using project-relative POSIX paths.
const viewer='desk/materials/studio/scenes/studies/star_glass/examples/vitreous/qa/';
const pages=new Set([
  'index.html','bench.css','bench.js','README.md','evidence.json','midnight/evidence.json',
  'joint/index.html','joint/joint.css','joint/joint.js','joint/joint-data.js','joint/joint-rays.js',
  'joint/README.md','joint/evidence.json'
]);
function isStudyViewer(file){
  if(!file.startsWith(viewer))return false;
  const asset=file.slice(viewer.length);
  return pages.has(asset)||/^(?:plates|midnight|joint\/plates)\/[a-z0-9][a-z0-9-]*\.webp$/.test(asset);
}
module.exports={isStudyViewer};
