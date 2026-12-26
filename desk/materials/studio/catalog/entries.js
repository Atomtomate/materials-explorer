// Source registry for build.cjs. Stable IDs are also local URL fragments.
const items=[]
const library=maps=>Object.fromEntries(Object.entries(maps).map(([label,file])=>[label,'library/'+file]))
function recipe(id,title,kind,technique,scale,note,script,scene,inputs,position='centre'){
 const blue=kind==='Metal'?'metalness':kind==='Leather'?'gold leaf coverage':'coat weight'
 items.push({id,title,kind,technique,scale,note,source:'Nocturne studio',license:'Project recipe',url:'../'+script,scene,inputs,position,
 channels:'Read the packed PNG as linear data. Red gives height, green roughness and blue '+blue+'. The colour file is sRGB.',
 maps:library({'Base colour':id+'-color.webp','Packed response':id+'-channels.png'})})
}
items.push({id:'service',title:'Brass in use',kind:'Metal',technique:'Layered shader',scale:'738 × 177 units',source:'Nocturne studio',license:'Project recipe',url:'../alloy.py',scene:'touch',inputs:['worked','table'],position:'west',
 note:'Three rendered tests of the same handle. Start with fully metallic 70/30 brass. Vary roughness and use a separate dull material in recesses. The grip receives extra polish. The clean control changes brass and plaque only.',
 channels:'These are lit comparisons. For rendering, use the packed response from Handled brass. Red supplies relief, green controls roughness and lower blue values indicate deposits. The alloy starts at linear RGB (0.910, 0.778, 0.423).',
 maps:{'In use':'../plates/coupon-touch.webp',Clean:'../plates/coupon-bare.webp',Stored:'../plates/coupon-stored.webp'}})
recipe('worked','Handled brass','Metal','Photographic details','790 × 296 units','The wine cup supplies fine spotting, the door plate and container supply polish marks. A trace of colour from the jug enters deep pits. Height, roughness and metalness are estimates. The shader adds edge wear and contact polish.','handled.cjs','rub',['door','vessel','wine','jug'])
recipe('table','Worn tabletop','Wood','Photograph + wear','1,200 × 720 units','One piece of photographed wood preserves the long grain. A second surface adds fine scuffs. Turn the grain along the stiles. The original wood species is unspecified.','blend.cjs','rub',['wood_table_worn','fine_grained_wood','walnut-hub','oak-hub'],'south')
recipe('patina','Salt brass','Metal','Blended metal','1,280 × 768 units','The test uses rough gold for pits, copper for oxide and procedural brass for brush marks. Retained to show why the 75% blend failed on the fittings.','blend.cjs','blend',['Metal048C','Metal058B','cast'])
recipe('book','Bookmatched maple','Wood','Museum photograph + pores','1,200 × 720 units','Four mirrored leaves sit at the bottom of this layout map. The original photograph is small, so reserve it for a drawer. The surrounding veneer uses the amber study.','inlay.cjs','maple',['maple-source','amber','Wood066','Wood092'],'south')
recipe('plain','Honey board','Wood','Photogrammetry + pores','1,200 × 720 units','Straight grain with a few hairline splits. Turn the source a quarter turn, darken it and let the short pores catch the light.','inlay.cjs','joiner',['Wood092','Wood066'])
recipe('burl','Tobacco burl','Wood','Generated figure + pores','1,200 × 720 units','Dense swirls behind the grip. The source figure is synthetic. Pore-scale detail comes from an independent material.','inlay.cjs','burl',['amber','Wood066','Wood092'])
recipe('cast','Spotted brass','Metal','Procedural','1,280 × 768 units','Original test at 3,200 × 1,920. Abrasion travels in short arcs with darker older cuts. The wear pattern is synthetic.','brass.cjs','grown',[])
recipe('cut','Branch-cut walnut','Wood','Procedural','1,200 × 720 units','A comparison for studying knots and fibres. Larger swirls can look repetitive. Prefer the photographed tabletop for broad areas.','veneer.cjs','grown',[])
recipe('skin','Gilt goatskin','Leather','Generated stock + tooling','1,080 × 458 units','The gold mask follows a pressed border. Put the insert on the whole panel once. Its edges are deliberately different.','stock.cjs','day',['hide-hub'])
function ph(id,title,source,scale,note,maps,technique='Veneer reference'){
 items.push({id,title,kind:'Wood',technique,source,scale,note,license:'CC0',licenseURL:'https://polyhaven.com/license',url:'https://polyhaven.com/a/'+id,maps:library(maps)})
}
const jen='Jenelle van Heerden · Poly Haven'
ph('wood_table_worn','Worn wood table','Dimitrios Savva & Rico Cilliers · Poly Haven','About 60 cm tall','Photographed wear, real changes of direction and scattered pores. The lower part of the studio panel uses the knot around source pixel 1800, 1700.',{'Base colour':'wood_table_worn_Diffuse_4k.jpg',Height:'wood_table_worn_Displacement_4k.jpg',Roughness:'wood_table_worn_Rough_4k.jpg','Normal GL':'wood_table_worn_nor_gl_4k.jpg'},'Photograph')
ph('fine_grained_wood','Fine-grained wood','Rob Tuytel · Poly Haven','60 cm wide','Vertical fibres and fine scratches. Rotate along the rail. The worn tabletop recipe borrows only small variations.',{'Base colour':'fine_grained_wood_Diffuse_4k.jpg',Roughness:'fine_grained_wood_Rough_4k.jpg','Normal GL':'fine_grained_wood_nor_gl_4k.jpg'},'Surface reference')
ph('smoked_walnut_veneer','Smoked walnut',jen,'100 cm wide','Rejected for this drawer. The enlarged streaks in our first mix looked muddy. Keep the undistorted source as a reference.',{'Base colour':'smoked_walnut_veneer_diff_4k.jpg',Height:'smoked_walnut_veneer_disp_4k.jpg',Roughness:'smoked_walnut_veneer_rough_4k.jpg'})
ph('walnut_veneer','Walnut veneer',jen,'180 cm wide','The upright fibre makes a useful reference for the narrow posts. Keep the flanking boards separate.',{'Base colour':'walnut_veneer_diff_2k.jpg',Height:'walnut_veneer_disp_2k.jpg',Roughness:'walnut_veneer_rough_2k.jpg'})
ph('black_walnut_veneer_01','Black walnut',jen,'100 cm wide','Fine, regular grain. This archive holds the colour sample only.',{'Base colour':'black_walnut_veneer_01_diff_2k.jpg'})
ph('american_walnut_veneer','American walnut',jen,'100 cm wide','A quiet grey-brown sample with low contrast. Colour only.',{'Base colour':'american_walnut_veneer_diff_2k.jpg'})
ph('rosewood_veneer1','Rosewood',jen,'240 cm wide','Pronounced repeats become obvious across a wide panel. Choose a single leaf for inlay. Colour only.',{'Base colour':'rosewood_veneer1_Diffuse_2k.jpg'})
ph('dark_wood','Dark wood','Dimitrios Savva, Dario Barresi & Rico Cilliers · Poly Haven','200 cm wide','A photographed sample with long dark streaks. Colour only.',{'Base colour':'dark_wood_Diffuse_2k.jpg'},'Photograph')
function ac(id,title,technique,scale,note){
 const metal=id.startsWith('Metal'),ext=metal?'png':'jpg',prefix=id+(metal?'_1K-PNG_':'_2K-JPG_')
 const labels={'Base colour':'Color',Height:'Displacement',Roughness:'Roughness','Normal GL':'NormalGL'}
 if(metal)labels.Metalness='Metalness'
 const maps=Object.fromEntries(Object.entries(labels).map(([label,suffix])=>[label,prefix+suffix+'.'+ext]))
 items.push({id,title,kind:metal?'Metal':'Wood',technique,scale,note,source:'ambientCG',license:'CC0',licenseURL:'https://docs.ambientcg.com/license/',url:'https://ambientcg.com/view?id='+id,maps:library(maps)})
}
ac('Metal048C','Rough gold','Procedural','1K square tile','Small pits and an uneven satin reflection. Recolour the undamaged alloy before using it as brass.')
ac('Metal058B','Oxidised copper','Procedural','1K square tile','Isolate deposits using green minus red and local metalness. The original displacement is much shallower than the gold.')
ac('Wood066','Open pores','Inferred maps','About 40 cm square','Take only the high-frequency residual from this wood to add pores without importing a second growth pattern.')
ac('Wood092','Scratched board','Photogrammetry','About 80 cm square','Turn through 90° for a long drawer. Check that the marks run in the correct direction.')
ac('Wood098','Knotted board','Inferred maps','2K square tile','A distinct knot near 24% across and 39% down the tile. Use the same coordinates for every channel.')
items.push({id:'maple-source',title:'Highboy, 1700–1720',kind:'Wood',technique:'Museum photograph',scale:'Four original crops',source:'Cleveland Museum of Art · 1986.207',url:'https://www.clevelandart.org/art/1986.207',license:'CC0',licenseURL:'https://openaccess-api.clevelandart.org/api/artworks/1986.207',note:'Four hardware-free details of the burled maple veneer. These are small colour references with some of the original light. Gift of Gordon D. Meals and Jean F. Meals in memory of Moselle T. Meals.',maps:library({'Leaf A':'mapleA.png','Leaf B':'mapleB.png','Leaf C':'mapleC.png','Leaf D':'mapleD.png'})})
items.push({id:'amber',title:'Amber burl',kind:'Wood',technique:'AI-generated',scale:'2K square tile',source:'Yu-Rin-Chi Game Studio',url:'https://3d.freegameui.net/en/materials/wood-burl-figured-swirl-grain-polished-amber',license:'CC0',licenseURL:'https://3d.freegameui.net/en/license',note:'A synthetic comparison. The packed channels are occlusion, roughness and metalness. The original has little variation in gloss.',maps:library({'Base colour':'T_wood-burl-figured-swirl-grain-polished-amber_BaseColor.png',ORM:'T_wood-burl-figured-swirl-grain-polished-amber_ORM.png'})})
for(const [id,title,kind,note] of [['walnut','Desk walnut','Wood','Earlier desk stock. Only the damage mask informs the mixed wood finish.'],['oak','Three drawer fronts','Wood','Early example with fixed pulls and shadows. Crop well clear of them for material work.'],['grip','Three brass plates','Metal','Useful for studying contact marks. The lighting in this stock is fixed.'],['hide','Distressed leather','Leather','The central field supplies the dye and grain beneath the new tooling.'],['steel','Blue steel','Metal','Use where a dark contrast is needed behind a brass fitting.']])items.push({id:id+'-hub',title,kind,technique:'AI-generated',scale:'Desk stock',note,source:'Constellate desk',url:'../../FINISHES.md',license:'Project asset',maps:{Stock:'../../../art/'+id+'.webp'}})
items.find(r=>r.id==='maple-source').maps.Drawers='library/highboy.png'
function museum(id,title,kind,collection,number,note,maps){
 const met=collection==='Met'
 items.push({id,title,kind,technique:'Museum photograph',scale:'Original pixels',source:(met?'The Metropolitan Museum of Art':'Cleveland Museum of Art')+' · '+number,license:'CC0',
 url:(met?'https://www.metmuseum.org/art/collection/search/':'https://www.clevelandart.org/art/')+number,
 licenseURL:met?'https://www.metmuseum.org/hubs/open-access':'https://openaccess-api.clevelandart.org/api/artworks/'+number,note,maps:library(maps)})
}
museum('door','Knocker plate','Metal','CMA','1964.33','Gillet House door knocker, c. 1840. Brass. Gift of Philip A. Child.',{Plate:'knocker.png',Fitting:'fitting.png'})
museum('vessel','Satin brass','Metal','CMA','1939.425','Japanese container, early 1900s. Brass. Gift of Laurence H. Norton, Robert C. Norton, and Miriam Norton White in memory of Mr. and Mrs. D. Z. Norton.',{Wall:'satin.png',Lid:'lid.png'})
museum('wine','Spotted cup','Metal','CMA','2000.1001.1','Brass wine cup from Yochon, Korea, 1900s. Gift of Henry B. Andrews.',{Wall:'cup.png'})
museum('jug','Cast brass jug','Metal','CMA','1985.22','Nishapur, Iran, 1100s. Cast brass. Leonard C. Hanna Jr. Fund.',{Body:'body.png',Band:'patina.png'})
museum('chair','Black walnut chair','Wood','Met','9602','Pennsylvania, 1690–1720. Black walnut. Rogers Fund, 1948, 48.61.',{Back:'back.png',Rail:'front.png'})
museum('morocco','Simier binding','Leather','Met','681546','Green leather with gilt tooling. Gift of Jayne Wrightsman, 2008, PN6231.P6 B63 1669.',{Hinge:'hinge.png',Stain:'morocco.png'})
museum('loops','Gilt corner','Leather','Met','681149','Green binding on a 1785 edition. Gift of Jayne Wrightsman, 2008, BS75 1785b Q.',{Corner:'loops.png',Field:'fine.png'})
museum('tooling','Gilded binding','Leather','Met','452730','Attributed to Turkey, 16th–17th century. Anonymous Gift, 1975, 1975.42.',{Gilding:'gilding.png'})
museum('helm','Blued steel','Metal','Met','26429','Italian closed burgonet, c. 1600–1620. Steel, leather and gold. Gift of William H. Riggs, 1913, 14.25.516.',{Flange:'flange.png',Collar:'bluing.png',Gold:'damascene.png'})
museum('steel-edge','Steel rim','Metal','Met','26522','Dutch closed burgonet, c. 1620–30. Gift of William H. Riggs, 1913, 14.25.513.',{Side:'steel-edge.png'})
museum('basin','Copper basin','Metal','Met','543923','Egyptian basin, c. 2323–2150 BCE. Copper. Rogers Fund, 1926, 26.2.12.',{Rim:'copper.png'})
museum('disk','Hammered gold','Metal','Met','310236','Pectoral disk, 11th–16th century. Hammered gold. Gift of Nathan Cummings, 1976, 1976.350.1.',{Face:'gold.png'})
module.exports=items
