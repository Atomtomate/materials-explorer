# Metal samples for Nocturne

The two starting materials come from ambientCG, the texture library run by [Lennart Demes](https://docs.ambientcg.com/legal/). The individual records credit ambientCG and list no separate artist. Both are procedural materials released on 10 August 2024. The [ambientCG licence](https://docs.ambientcg.com/license/) covers the maps and their preview renders under [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). The cabinet geometry, lights and surface placement are original to this study.

| Sample | Download used | What to look for |
| --- | --- | --- |
| [Metal 048 C · rough gold](https://ambientcg.com/view?id=Metal048C) | [Metal048C_1K-PNG.zip](https://ambientcg.com/get?file=Metal048C_1K-PNG.zip) | Tiny pits interrupt the highlight. Small roughness changes preserve a broad metal reflection between them. |
| [Metal 058 B · oxidised copper](https://ambientcg.com/view?id=Metal058B) | [Metal058B_1K-PNG.zip](https://ambientcg.com/get?file=Metal058B_1K-PNG.zip) | Islands of green patina interrupt the reddish ground. Their outlines carry through into height and roughness. |

## Rebuilding the samples

The source archives and maps stay in the local build folder `.work/mets/`. Each archive contains six 1024 × 1024 PNG maps. The filename pattern is `Metal048C_1K-PNG_Color.png` or `Metal058B_1K-PNG_Color.png`, with the suffix selected below. The bare ID PNG is the supplier’s lit sphere preview. It is unsuitable for shading.

| Suffix | Stored format | Suggested interpretation |
| --- | --- | --- |
| Color | 8-bit RGB | sRGB base colour. Convert to linear light before blending. |
| Metalness, Roughness | 8-bit greyscale | Non-colour data. Keep corresponding details aligned. |
| Displacement | 16-bit greyscale | Non-colour height. Adjust the depth for each sample independently. |
| NormalGL, NormalDX | 16-bit RGB | Alternative tangent normal conventions. Use the GL variant for a Blender tangent normal input. |

## Where to blend

On the copper tile, 30.5% of pixels have a higher green than red value. Their average roughness is 95/255, compared with 83/255 elsewhere. Their average metalness falls to 228/255 from 255/255. The change in hue can therefore locate a weathered patch and the matching scalar maps can define how it catches light. A soft transition over green minus red values from −4 to +9 in the original 8-bit colour channels is a useful starting mask. Weight it towards the sheltered collar and reduce it at hand-polished edges.

Measured over the central 98% of values, the gold height spans 24,280–35,038 and the copper spans 32,194–36,545 on a 16-bit scale. Equal displacement strengths produce visibly different relief. These numbers describe the downloaded files. They are not measurements of a historical instrument.
