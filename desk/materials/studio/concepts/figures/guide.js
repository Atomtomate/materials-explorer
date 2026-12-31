/* One record for the page, the concepts library and the agent catalogue. */
(() => {
  'use strict';
  const notes = {people:'PEOPLE.md', animals:'ANIMALS.md', finish:'FINISH.md'};
  // Steps an agent can follow from the brief to the report.
  const recipe = 'AGENT-GUIDE.md';

  const studies = {
    base: {
      title:'Choose the base by its worst close view', note:'people', kind:'Same light, another base', beside:true,
      change:'The model. These are two different men in different clothes.', held:'Camera, lens, light, seed, samples and renderer.',
      result:'The man on the left has every finishing step in this bench: pores, wet eyes, grown hair and his own face. His skin is still even and his jacket smooth. Einar’s furrows, eye bags, blotched skin and scuffed leather were in the file from the start.',
      limit:'Einar is one old man, so he fits few roles. A lined face also hides more than a young one would. The project owner has not judged this pair.',
      next:'Put the bare face of a MetaHuman in the same light and camera.',
      how:['Render the bare model close up, beside the best reference you have.', 'Look for folds, uneven colour and worn cloth. Finishing cannot add them.', 'If they are missing, change the model. Only then work on hair, eyes and light.'],
      also:{plate:'einar-platform', alt:'An old bearded man in a knitted cap, worn leather jacket and mechanical arm, standing on a station platform at dusk.',
        caption:'Einar at full figure, with the weight on one leg. Einar Rig (CC-BY) Blender Foundation | studio.blender.org. Skin colour and pose changed.'},
      refs:['einar','metahuman','mpfb']
    },
    figure: {
      title:'Pick the body by distance', note:'people', kind:'Same figure, two framings', beside:true,
      change:'Camera distance and lens.', held:'Body, clothes, hair, pose and light.',
      result:'The MPFB figure is not realistic at either size. With the head at about 9% of the picture height, the pose and clothes look computer made. At 43%, the smooth skin and even face do too. Use it as a stand-in.',
      limit:'One adult figure in one light, and nothing between those two sizes. Nobody was asked which pictures look real, and there is no MetaHuman beside it.',
      next:'Build one MetaHuman, import it into Blender 5.2 and render it in this same light.',
      how:['Decide how tall the head will be in the final image.', 'Render the bare base at that size beside a good reference. If it has no skin folds or worn cloth, change the base before finishing it.', 'Use MPFB for stand-ins and small background figures only.'],
      also:{plate:'passengers', alt:'A woman in a pinstripe skirt suit, riding boots and top hat beside a bearded man in a dark suit and bowler hat, on a station platform at dusk.',
        caption:'The same method with older formal dress from MPFB’s own packs. His beard and short hair come from its hair pack. Top hat by Elvaerwyn, bowler by culturalibre and boots by punkduck, all CC BY.'},
      refs:['mpfb','metahuman','rocketbox','clothes']
    },
    garment: {
      title:'Check clothes in the final pose', note:'people', kind:'One change',
      change:'Skin surrounded by cloth is hidden, and so is a shoe top under a trouser leg. Skin just under a hem is drawn in by 9 mm.', held:'Body, clothes, pose, camera, light and seed.',
      result:'Skin tore through this skirt in two places, at 64 of 6,770 test rays. On a second figure it was 9 of 6,496. Both fall to 0.',
      limit:'All eight figures from the first round end at 0. Three of the eight newer recipes keep 1 to 3 rays. The count covers the main garment only and leaves out collars, hems and most sleeves, so look at those.',
      next:'Extend the count to sleeves, collars and layered clothes.',
      how:['Set the garment’s viewport smoothing to its render level before checking.', 'Find covered skin in the rest pose, then apply the pose.', 'Look from the final camera. The count only covers the main garment.'],
      refs:['mpfb']
    },
    hair: {
      title:'Turn a hair mesh into strands', note:'finish', kind:'One change',
      change:'The pack’s textured hair mesh becomes the guide for real strands, coloured by pigment and tucked under the hat.', held:'Hairstyle, body, clothes, camera, light and seed.',
      result:'Strands let the low sun through at the edges and separate near the face. The mesh keeps one hard outline and cuts through the hat. The colour changes too, because strands use pigment instead of the painted brown.',
      limit:'A few strands still come through the crown of this hat. The method works on hair meshes whose strips run from root to tip: long01, bob01 and bob02, and mostly short03 and ponytail01. Keep the mesh for afro01, braid01, short01 and short04. The style short02 was not judged.',
      next:'Style the parts in MPFB’s hair pack. It supplied the beard and short hair of the man in the first study. Its shoulder-length style looked thinner than this one in a trial.',
      how:['Follow each strip from root to tip.', 'Move every root onto the scalp and blend the first third of the strand.', 'Add Blender’s own clump, curl and frizz nodes, then set the radius in metres.'],
      refs:['hairnodes','hairbsdf','hairpack']
    },
    gaze: {
      title:'Give the eye a wet surface', note:'finish', kind:'One change',
      change:'The invisible outer shell gets a clear reflecting film.', held:'Iris, skin, hair, camera, light and seed.',
      result:'The lamp and sky now show as small highlights on the eye. Without them the gaze looks flat.',
      limit:'The film does not bend light, so the iris has no real depth in a macro shot.',
      next:'Compare a refracting cornea for a frame that contains only the eye.',
      how:['Find the faces whose texture is fully transparent.', 'Give them a clear film with an index of 1.376.', 'Do not use shadow caustics on a life-size eye in a scene measured in metres. The iris turned black in a test.'],
      refs:['eyeindex','caustics']
    },
    fur: {
      title:'Comb a coat away from the nose', note:'animals', kind:'One change',
      change:'Two layers of strands coloured by the model’s own texture.', held:'Body, pose, camera, light and seed.',
      result:'The coat gives a soft lit edge and hides the plastic look. It cannot hide the simple head, ears and legs of a 290-point model.',
      limit:'The fox is a test body, not a realistic animal. Lengths were set by eye and no fur measurement was used.',
      next:'Put the coat on a detailed animal that has none, such as a scan with smooth fur.',
      how:['Merge the imported points first. A glTF file can store every triangle separately.', 'Measure the walking distance from the nose. Fur lies along it.', 'Keep strands short on the face and feet, longer on the neck and tail.'],
      refs:['fox','hairnodes','hairbsdf']
    },
    animal: {
      title:'Start from a finished animal', note:'animals', kind:'One change',
      change:'A thin film of water over the skin.', held:'Model, texture, position, camera, light and seed.',
      result:'The imported model already looks convincing at this distance. The film adds sharper highlights along the head and back. Poly Haven’s rat, shown below, needed no finishing at all and holds up closer.',
      limit:'Both models are stiff and have no skeleton. One fin of the fish had to sink slightly into the stone.',
      next:'Try the original ffish.asia files. A reduced copy of the sea bream showed black specks up close.',
      how:['Choose a scan or a finished model with its own licence page.', 'Set its real length in metres before judging the material.', 'Record the address, licence, date and file hash.'],
      also:{plate:'rat', alt:'A brown rat on a stone platform in low sun, close enough to see single hairs, whiskers and claws.',
        caption:'Street Rat by Sean Buckley, from Poly Haven, as downloaded. Its fur and whiskers are part of the file. CC0.'},
      refs:['fish','polyhaven','ffish']
    }
  };

  // Status says what this project has seen for itself.
  const status = {
    rendered:'Rendered here', tried:'Rendered once as a trial', listed:'Not tested here'
  };
  const sources = [
    {kind:'people', distance:'close', name:'Einar', status:'rendered', ship:'Pictures, with credit',
      use:'One old man, made for film by Blender Studio. Real skin folds, knitted wool and worn leather are in the file, and he can be posed.',
      care:'He fills one role only. His skin turns too red in Cycles, and the bench corrects that. Credit Blender Foundation under CC BY 4.0.', refs:['einar']},
    {kind:'people', distance:'close', name:'MetaHuman', status:'listed', ship:'Pictures only',
      use:'The usual choice for a face that fills the frame. You design the person in Unreal 5.6 or newer, export it, and bring it into Blender with a free add-on.',
      care:'The export leaves out hair and clothes. Epic’s own texts disagree about use outside Unreal, so read the licence note first. Never commit the files.', refs:['metahuman','epicterms','mhblender','dna']},
    {kind:'people', distance:'middle', name:'MPFB 2 with CC0 packs', status:'rendered', ship:'Pictures and files',
      use:'For stand-ins and small background figures. Not realistic at any size. Free, runs without a window in Blender 5.2, and builds a dressed, posed adult in about 3 seconds.',
      care:'Finish the hair, eyes and clothes with this bench. The packs have formal suits, boots and hats, but no corset or flying goggles.', refs:['mpfb','packs','clothes','hairpack']},
    {kind:'people', distance:'crowd', name:'Microsoft Rocketbox', status:'tried', ship:'Files, with its notice',
      use:'115 ready-dressed people under the MIT licence. One was imported and rendered in Blender 5.2.',
      care:'Modern clothes and low-detail hair. Materials have to be rebuilt by script. The project was archived in October 2026, so keep a copy.', refs:['rocketbox']},
    {kind:'animals', distance:'close', name:'A bought, groomed model', status:'listed', ship:'Pictures only',
      use:'For a dog or a gull, VFX Grace is the strongest candidate found, judging only by its shop pages. Its retriever starts at $349 and lists Blender 5.2. For a rat, use the free one in the next column.',
      care:'Its licence has a clause against AI use. Ask the seller whether an AI-assisted scene is allowed before paying.', refs:['vfxgrace']},
    {kind:'animals', distance:'middle', name:'An open scan or model', status:'rendered', ship:'Check each file',
      use:'A CC0 rat with its own fur and a CC0 fish both looked convincing as downloaded, the rat even close up. Fur can be added to other models with Blender’s own nodes.',
      care:'Most scans are stiff and have no skeleton. A rigged CC0 horse with hair is listed on BlendSwap but has not been opened.', refs:['polyhaven','fish','ffish','badger','horse']},
    {kind:'animals', distance:'crowd', name:'One light model, repeated', status:'listed', ship:'Check each file',
      use:'Place copies of one simple mesh with Blender’s instancing. At this size the outline and the movement matter most.',
      care:'The gull that was found is CC BY, but its maker has tagged it against AI use.', refs:['gull']}
  ];
  const distances = {close:'Fills the frame', middle:'Part of the scene', crowd:'Small or in a group'};

  const rejected = [
    ['SMPL, SMPL-X, SMAL, VAREN, BITE and similar body models', 'Non-commercial terms. They also give a bare shape, not a finished figure.'],
    ['Infinigen creatures', 'The licence is fine. One fish, bird and big cat made here looked like toys.'],
    ['Mixamo, Rokoko and paid characters as project files', 'Fine for pictures under their own terms. The raw files cannot be passed on.'],
    ['Digital Life 3D animals', 'Most are non-commercial. Two turtle models are listed as CC BY and need a question to the project.'],
    ['Image-to-3D tools', 'No good animal result was found, and rights in the output are unclear for several of them.']
  ];

  const references = {
    mpfb:{title:'MPFB 2, the MakeHuman add-on for Blender', url:'https://github.com/makehumancommunity/mpfb2', note:'GPL code with CC0 assets. Pinned by commit in this bench.'},
    einar:{title:'Einar, Blender Studio', url:'https://studio.blender.org/characters/einar/', note:'CC BY 4.0. Credit: Einar Rig (CC-BY) Blender Foundation | studio.blender.org. Made for Blender 3.5, opened here in 5.2.6.'},
    packs:{title:'MakeHuman CC0 asset packs', url:'https://github.com/Makehuman-2/MH2_Asset_Repository_CCO', note:'Skins, hair, clothes, shoes and poses.'},
    clothes:{title:'MPFB asset packs', url:'https://static.makehumancommunity.org/assets/assetpacks.html', note:'About 40 more packs, CC0 or CC BY. Read the licence line in each item, because some differ from the page.'},
    hairpack:{title:'MPFB hair editor pack', url:'https://static.makehumancommunity.org/assets/assetpacks/haireditor.html', note:'Strand hair, beards, brows and body fur by Tomáš Klecer. CC0.'},
    metahuman:{title:'MetaHuman licence', url:'https://www.metahuman.com/license', note:'Says any engine or creative software. Seen only as a search extract.'},
    epicterms:{title:'Epic content licence', url:'https://www.unrealengine.com/eula/content', note:'Limits some content to use with Unreal. It conflicts with the page above for items you acquire.'},
    mhblender:{title:'MetaHuman for Blender', url:'https://github.com/Mesh-Wrights/MetaHumanForBlender', note:'Free GPL importer with a Cycles look.'},
    dna:{title:'Character DNA add-on', url:'https://github.com/poly-hammer/character-dna-addon', note:'GPL importer for exact face rigs. Needs an account and supplier files.'},
    rocketbox:{title:'Microsoft Rocketbox', url:'https://github.com/microsoft/Microsoft-Rocketbox', note:'115 rigged people under the MIT licence. Archived on 2 October 2026.'},
    hairnodes:{title:'Blender’s hair node assets', url:'https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/hair/index.html', note:'Installed with Blender 5.2 and released as CC0.'},
    hairbsdf:{title:'Principled Hair shader', url:'https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/hair_principled.html', note:'Pigment-based hair colour in Cycles.'},
    eyeindex:{title:'The refractive index of the human cornea, a review', url:'https://doi.org/10.1016/j.clae.2019.04.018', note:'Patel and Tutchenko, 2019. The usual figure is 1.376. Recent measurements with the tear film run from 1.423 to 1.436.'},
    caustics:{title:'Cycles shadow caustics report', url:'https://projects.blender.org/blender/blender/issues/96991', note:'Explains why a failed solution can leave the iris dark.'},
    fish:{title:'Barramundi, Khronos sample assets', url:'https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/BarramundiFish', note:'CC0, by Microsoft.'},
    fox:{title:'Fox, Khronos sample assets', url:'https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/Fox', note:'CC0 model by PixelMannen. CC BY rig and animation by tomkranis, conversion by @AsoboStudio and @scurest.'},
    ffish:{title:'ffish.asia and floraZia scans', url:'https://sketchfab.com/ffishAsia-and-floraZia/collections/cc0-public-domain-68d21405825940b79ec393fe4e07f7bc', note:'About 3,000 scanned specimens. Read the licence field on each page. Needs a Sketchfab account.'},
    polyhaven:{title:'Street Rat, Poly Haven', url:'https://polyhaven.com/a/street_rat', note:'CC0, by Sean Buckley. Detailed maps, strand fur and whiskers. No skeleton.'},
    badger:{title:'Badger taxidermy scan', url:'https://sketchfab.com/3d-models/badger-taxidermy-dbd716aed8e24091a32c171fd7a17cf7', note:'CC BY, by axonite. Fur is part of the surface, not strands. Needs a Sketchfab account.'},
    vfxgrace:{title:'VFX Grace animals', url:'https://superhivemarket.com/products/photorealistic-golden-retriever', note:'Paid. Quality judged from the seller’s pages only.'},
    gull:{title:'Dayvable’s seagull', url:'https://sketchfab.com/3d-models/seagull-dc42ffc81c86480e9e7f7752fa134174', note:'CC BY. A light model for medium and long shots, tagged against AI use.'},
    horse:{title:'Horse Rigged All Gaits, BlendSwap', url:'https://blendswap.com/blend/28627', note:'Listed as CC0, with a skeleton, four gaits and particle hair. Made for Blender 2.9. Not opened here.'}
  };

  const guide = {notes, recipe, studies, sources, status, distances, rejected, references};
  if (typeof module === 'object' && module.exports) module.exports = guide;
  else globalThis.FigureGuide = guide;
})();
