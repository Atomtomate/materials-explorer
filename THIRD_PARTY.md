# Third-party materials and credits

The [GNU GPL version 3](LICENSE) covers the project code only. Project artwork and all third-party materials keep their existing terms. [Software sources and notices](docs/SOURCES.md) accompany the desktop packages.

## Fonts

The bundled fonts use the SIL Open Font License 1.1. Keep their copyright and licence notices with redistributed font files.

| Family | Credit | Files and notices |
|---|---|---|
| EB Garamond | The EB Garamond Project Authors, 2017 | [Fontsource record](assets/fonts/eb-garamond.source.txt) · [OFL](assets/fonts/eb-garamond.LICENSE.txt) |
| IBM Plex Sans | IBM Corp., 2017, reserved name Plex | [Fontsource record](assets/fonts/ibm-plex-sans.source.txt) · [OFL](assets/fonts/ibm-plex-sans.LICENSE.txt) |
| IBM Plex Mono | IBM Corp., 2017, reserved name Plex | [Fontsource record](assets/fonts/ibm-plex-mono.source.txt) · [OFL](assets/fonts/ibm-plex-mono.LICENSE.txt) |
| Cinzel | The Cinzel Project Authors, 2020 | [Font](assets/games/wow/fonts/Cinzel.ttf) · [OFL](assets/games/wow/fonts/OFL-Cinzel.txt) |

The mechanical gauge uses Cinzel lettering, including triangulated glyphs for WebGL. The older volume-dial build uses a locally installed Georgia font. Georgia is not distributed here.

The bundled `Cinzel.ttf` matches the [Google Fonts variable font](https://github.com/google/fonts/tree/main/ofl/cinzel) byte for byte (Git blob `d218a0b9c8879fd5a708872cc0ef357e507b35ca`). Its legacy directory name is retained for compatibility with saved render fingerprints. The 14 distinct WOFF2 files and their notices match the Fontsource 6.0.0 packages identified above. Each source record includes the package URL and SHA-512 integrity value.

Keep the [OFL notices](https://openfontlicense.org/open-font-license-official-text/) with the fonts in a new distribution. Before modifying a font, including subsetting it, check the [reserved name and webfont rules](https://openfontlicense.org/ofl-faq/).

The optional [Station 3A archive](desk/materials/studio/library/trial/README.md#generate-editable-scenes-and-archives) carries its own notices. If you share a packed Blender scene on its own, include [Cinzel’s notice](assets/games/wow/fonts/OFL-Cinzel.txt) alongside it.

## Material and lighting sources

The [catalog manifest](desk/materials/studio/catalog/manifest.json) records the source pages, credits, inputs and file hashes. It identifies **27 source records** as [CC0](https://creativecommons.org/publicdomain/zero/1.0/). The [reviewed file list](desk/materials/studio/catalog/reviewed.json) covers the maps and comparison images. Catalog thumbnails are local crops and resizes.

| Source | Records and credits |
|---|---|
| [Poly Haven](https://polyhaven.com/license) | 8 wood surfaces. Dimitrios Savva and Rico Cilliers made Worn Wood Table, Rob Tuytel made Fine-grained Wood, Jenelle van Heerden made five veneer studies, and Dimitrios Savva, Dario Barresi and Rico Cilliers made Dark Wood. |
| [ambientCG](https://docs.ambientcg.com/license/) | 5 materials. Metal048C, Metal058B, Wood066, Wood092 and Wood098. |
| [Cleveland Museum of Art](https://www.clevelandart.org/open-access) | 5 photographic sources. Accession numbers 1986.207, 1964.33, 1939.425, 2000.1001.1 and 1985.22. |
| [The Metropolitan Museum of Art, New York](https://www.metmuseum.org/hubs/open-access) | 8 photographic sources. Collection IDs 9602, 681546, 681149, 452730, 26429, 26522, 543923 and 310236. |
| [Yu-Rin-Chi Game Studio](https://3d.freegameui.net/en/license) | 1 AI-generated [polished amber burl wood](https://3d.freegameui.net/en/materials/wood-burl-figured-swirl-grain-polished-amber) material. |

Two additional Poly Haven CC0 panoramas light the [reflection studies](desk/materials/studio/reflections/README.md#sources). Sergej Majboroda photographed [Empty Workshop](https://polyhaven.com/a/empty_workshop) and Greg Zaal photographed [Pump House](https://polyhaven.com/a/pump_house). The [brass calculation](desk/materials/studio/reflectance.md) credits M. R. Querry’s optical constants and CIE illuminant and observer data.

The other catalog entries are ten project recipes and five AI-generated Constellate desk stocks (walnut, oak, grip, hide and steel). The workshop also uses generated joinery and salt studies. The [Station 3A comparison](output/nocturne/scene-trial/README.md) distinguishes AI edits from native renders. The seven private reference pictures are excluded.

### The Star Glass

The [painting gallery](desk/materials/studio/scenes/paintings/index.json) contains three Constellate concept illustrations made with OpenAI ImageGen. The first light and midnight illustrations inspired the observatory. The afterglow illustration extends that pair. The browser uses WebP copies for visual comparison. Each illustration has its own source and file hashes.

The 3D room and lighting studies use Blender Cycles. The expressive version adds brushwork guided by surface normals and depth, with the project’s material maps and an engraved atlas that uses [Cinzel](assets/games/wow/fonts/OFL-Cinzel.txt). The comparison paintings are separate from the renderer. When moving the packed scenes, keep the accompanying notices with them.

### People and animals

The [figure study](desk/materials/studio/concepts/figures/README.md) contains pictures only. Its models are downloaded on request and are not distributed here. [The source record](desk/materials/studio/concepts/figures/bench/sources.json) pins each file.

| Source | Used for | Terms |
|---|---|---|
| [MPFB 2](https://github.com/makehumancommunity/mpfb2) | Building and dressing people | Code under GPL 3, bundled assets under CC0 |
| [MakeHuman asset packs](https://github.com/Makehuman-2/MH2_Asset_Repository_CCO) | Skins, hair, clothes, shoes and poses | CC0 |
| [MPFB asset packs](https://static.makehumancommunity.org/assets/assetpacks.html) | Suits by Margaret Toigo and strand hair by Tomáš Klecer | CC0 |
| [MPFB hats and boots](https://static.makehumancommunity.org/assets/assetpacks.html) | The two travellers | Top hat by Elvaerwyn and bowler hat by culturalibre under CC BY, version not stated. Riding boots by punkduck under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). |
| [Einar](https://studio.blender.org/characters/einar/v1/) | Portrait and platform plates. Credit: Einar Rig (CC-BY) Blender Foundation, studio.blender.org | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Skin colour and pose changed. |
| [GNM Head 4.0](https://huggingface.co/google/gnm-v4) by Google | Learned head shapes and the network that draws new ones. Downloaded on request. `bench/heads.npz` is our own map from the MakeHuman head to this mesh | [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0) |
| [Human base meshes](https://download.blender.org/demo/asset-bundles/human-base-meshes/) by Blender Studio | The fine lip and eyelid layer in `bench/heads.npz`: one mirrored, filtered average for women and one for men | CC0 |
| ["Dress of a poor woman - Victorian era"](https://sketchfab.com/3d-models/1f10c47b2a1c47f5bbf75f5016ca4b68) by tijerin_art | The keeper’s and the traveller’s dress, refitted and in one case dyed | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| ["1830s Frock Coat (Unbuttoned)"](https://sketchfab.com/3d-models/bb2d52721c394447904afa41f70ca56c) by digitaldressmaker | The gentleman’s coat, refitted | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| [Skin stamps](https://studio.blender.org/training/realistic-human-research/reprojection-sculpt-layers/) by Blender Studio | Pores and fine wrinkles | CC0 |
| [Street Rat](https://polyhaven.com/a/street_rat) by Sean Buckley, Poly Haven | Rat plate | CC0 |
| [Barramundi](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/BarramundiFish) by Microsoft | Fish plates | CC0 |
| [Fox](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/Fox) | Fur plates | Model by PixelMannen under CC0. Rig and animation by tomkranis, glTF conversion by @AsoboStudio and @scurest, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). |

### The Tide Gate and Light in matter

The [harbour](desk/materials/studio/scenes/tide_gate/README.md) includes five Constellate concept illustrations made with OpenAI ImageGen and separate Blender scene studies. The [optical studies](desk/materials/studio/concepts/transport/README.md) use project images. The research links in the guides point to external publications. Artwork and third-party material retain their original terms. Each standalone HTML viewer includes the typeface and code notices.

## Software

The [package manifest](desk/materials/studio/composer/package.json) and [lockfile](desk/materials/studio/composer/pnpm-lock.yaml) identify the Node dependencies. Direct packages include Sharp, the Model Context Protocol client and server, and Playwright (Apache-2.0), fontkit and Zod (MIT), and JSZip (MIT or GPL-3.0-or-later). The [renderer](desk/materials/studio/composer/RENDERER.md) uses Python, Blender’s Python module and NumPy. Desktop builds download a private copy on request. Each dependency retains its own licence and notices.
