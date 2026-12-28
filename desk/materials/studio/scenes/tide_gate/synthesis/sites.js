'use strict';
// Reference regions in the original plates, upper-left origin. These are guides
// to the sampled locations. The meters in the study folders define membership.
const sites={
  air:{size:[1152,378],d:'M500 250h42v8h-42z M330 250h24v8h-24z M689 250h24v8h-24z M807 184h60v24h-60z',
    caption:'The three lower boxes sample the hull and its flanks. The upper one samples the ribbon.'},
  sky:{size:[768,216],d:'M694 110h16v11h-16z',other:[384,96,'M198 70h8v8h-8z'],
    caption:'The upper views mark the opening. The lower strips mark the white receiver at the predicted glint site.'},
  water:{size:[480,180],d:'M286 135.4L326 131.3 366 127.2 M286 119.9L326 116.1 366 112.3 M286 71.5L326 68.1 366 64.7 M286 63.2L326 60.0 366 56.9',
    caption:'The lower pair of lines follows the first stone and tile. The upper pair follows the fourth. These are flat-water projections.'},
  glass:{size:[544,544],d:'M339.5 314.7L342.2 309.1 344.6 303.2 346.5 297.1 348 290.9 349.2 284.6 349.8 278.3 350.1 271.9 349.9 265.5 349.2 259.2 348.1 253 346.6 247 344.7 241.1 342.4 235.4 339.7 230',
    caption:'The arc connects the centres of the 15 right-hand marks predicted through smooth glass. Compare with the marks on the left.'},
  signal:{size:[576,576],circles:[[214.14,293.42,8.64],[176.94,292.18,8.64],[463.97,292.26,8.64],[407.46,260.07,8.64]],
    caption:'Two circles on the ivory sit to the left of the blue tip. The nearer one sits at the inner edge. The two circles on the right sample sky.'},
  fluids:{size:[480,608],d:'M213.51 358.75h26.64v6.62h-26.64z',
    circles:[[285.12,359.79,4],[285.14,329.88,4],[285.15,314.91,4],[285.19,269.95,4],[285.22,239.93,4],[285.23,224.91,4]],
    caption:'The box samples liquid below the aqua meniscus. Circles locate the six graduations tested against their neighbours.'},
  dust:{size:[1440,810],d:'M550.97 595.59L1042.59 407.59v36L550.97 631.59z M550.97 363.59L1042.59 175.59v36L550.97 399.59z',
    caption:'The lower strip follows the shaft. Its control is 232 pixels above, with the same area and slope.'}
};
if(typeof module!=='undefined') module.exports=sites;
