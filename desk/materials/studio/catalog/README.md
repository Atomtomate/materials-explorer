# Reusing the materials catalog

[Open the catalog](index.html) · [Studio](../index.html) · [Machine-readable manifest](manifest.json)

Start with [Brass in use](index.html#service), [Worn tabletop](index.html#table) and [Honey board](index.html#plain). Select a material, open either image to see its complete extent, and switch maps beneath the review. The right-hand image is a photograph or a photographed surface. The two sides can differ in physical scale, lighting and processing. The description identifies the feature being compared. A source may serve as a check on how much of its structure survived processing. That check does not constitute independent physical validation.

The review covers all 42 records and 92 files. Ten recipes include a shader study with three rendered views and nine pairs of texture maps. The 27 CC0 source records include both photographed objects and synthetic material examples. Five earlier project assets stay in the shared desk art folder. Keep the surrounding desk tree intact. Only the small inventory and thumbnails are needed for browsing. Full files load on selection.

## How to read the assessment

| Assessment | Meaning for reuse |
|---|---|
| Candidate | Worth testing in a desk panel. Inspect it again at the actual size and placement. |
| Trial | Keep the test and its limitations visible. A named visual or physical check remains open. |
| Detail only | Borrow the specific detail described in the review, such as a mask or a strip. |
| Reference | Use for visual judgment or sampling under its recorded terms. An illuminated photograph may contain strong shadows and reflections. |
| Rejected | Keep the failed test so the same mistake is easy to recognise. The judgment concerns this use on the cabinet. |

No verdict means that the owner has approved the finish. Source identity, licence, file integrity and visual judgment are separate checks. In particular, a CC0 dedication says nothing about whether an image was generated or whether a roughness map was measured.

## Taking a material into another scene

* **Wood.** Use a single continuous grain at the intended scale. Crop each map in the same coordinates and turn the grain along the stiles. The table comes from [Poly Haven](https://polyhaven.com/a/wood_table_worn). Its species is unspecified. Compare a proposed walnut against [actual black walnut](../realwalnut.md) and [Purdue’s five boards on page 4](https://extension.purdue.edu/extmedia/FNR/FNR-278-W.pdf#page=4). The [board study](../index.html#boards) follows the same strip from source through staining to the mounted drawer.
* **Brass.** Start from the [clean conductor calculation](../reflectance.md). The [shader recipe](index.html#service) reads the [handled brass response](index.html#worked). The surface pits originate in photographs. The coverage, height and roughness estimates are artistic choices. The room reflection belongs in the renderer. The clean, handled and stored tests use the same room. See the [independent research](../metal-reflections.md).
* **Leather.** Use the [broken gold mask](index.html#skin) selectively. The source hide carries strong highlights even before shading. Compare the hinge, tooling and open field with the [Met bindings](../other-checks.md).
* **Metal stock.** The [steel](index.html#steel-hub) can contribute a dark recess. The [oxide experiment](index.html#patina) repeats across the grip and was rejected. The [copper and gold photographs](../copper-gold.md) show how widely the spacing of actual surface damage varies.

The portable recipe pairs consist of an sRGB WebP and a matching **linear** PNG. In the PNG, red is relative height, green is roughness and blue is coat weight for wood, gold coverage for leather or metalness for the earlier metals. In the new layered brass shader, low blue values help locate deposits and the exposed conductor stays fully metallic. These are inputs to [the wood and leather shader](../cabinet.py) and [the metal shader](../alloy.py). The portable versions have a maximum width of 1,800 pixels. The renders use the original working files. The [three lit hardware images](index.html#service) are views of a shader and must never be treated as colour maps.

For raw sources, consult the individual map labels. The packed ORM file on the generated amber example uses occlusion, roughness and metalness. Normal GL is a tangent-space normal map. Reorient tangent normals if you turn or mirror a board. Some sources have only colour. Keep a note of anything inferred from that single image.

## Review and maintenance

1. Preserve the source and terms in [entries.js](entries.js). A new record needs a stable ID, provenance, creation method, scale, intended use and named channels. Include all ingredients and the build script for recipes. Unlicensed reference photographs can be linked separately.
2. In [reviews.js](reviews.js) choose a physical comparison and describe one visible success or failure. Inspect source and result at native size, on a representative object, and reduced to working size before promoting a recipe. Include a second camera or changed reflection before promoting a moving metal.
3. From the studio folder run `node catalog/build.cjs --index` to update thumbnails, the JSON manifest and the classic script used offline. Omitting `--index` regenerates the nine portable recipe pairs from the working files as well.
4. Run `node catalog/audit.cjs`. It checks the registry, map sizes, unique hashes, photo references, source paths and previously recorded checksums. The separate [reviewed file list](reviewed.json) stays unchanged during builds. Review each new or changed file before replacing its individual SHA-256 entry. A failed comparison marks a need for reinspection.
5. The offline Chrome checks in the studio scratch folder exercise all 42 records and both image columns. Change expected counts if adding records. Use the per-file SHA-256 under File checks to match an export to this pass.

[Poly Haven licence](https://polyhaven.com/license) · [ambientCG licence](https://docs.ambientcg.com/license/) · [Cleveland Open Access](https://www.clevelandart.org/open-access) · [Met Open Access](https://www.metmuseum.org/hubs/open-access) · [Earlier project assets](../../FINISHES.md)
