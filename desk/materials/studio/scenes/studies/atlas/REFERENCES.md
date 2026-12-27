# Atlas · Comparing the open binding

**Start with real examples.** I inspected the West Dean restoration photograph and diagrams and Hannah Brown’s covering sequence directly in the browser, then checked [version J](joint-before.webp) and the [rebuilt hinge](hinge.webp) at the same native camera. The two other sources were available as extracted text and figure descriptions. None of their images are copied into this study.

## Establish the construction

- [Royal Society of Medicine, exhibition booklet, PDF pp. 14–15](https://www.rsm.ac.uk/media/1829/restoration-for-research-2-exhibition-booklet.pdf#page=14). Find the red hollow-back volume, Penelope Hunting’s 2002 history. The opening depends on two hinges. Compare the next photograph of Manfredi’s 1474 volume, where the covering leather adheres directly to the text block. These bindings flex differently.
- [West Dean, figures 4, 6 and 20](https://www.westdean.ac.uk/blog/balancing-the-book-conservation-decisions-for-a-17th-century-binding-1). Figure 20 shows close brown leaf edges turning into the shoulder of a partly opened book. A sliver of leather under the opening continues into the right board. The underside is almost black, with reflected light on one wall. The photograph shows a different opening angle, so I used the lower diagram in figure 4 for the flat silhouette. Figure 6 explains why a lining and the covering can follow separate curves.
- [Caring for Cultural Material, Books, pp. 56–57](https://ems.dimu.org/file/022yiVGXGzcm?dimension=original&filename=Caring_for_cultural_material_1_Paper.pdf&mediaType=application%2Fpdf#page=60). Compare the French joint and hollow-back photographs. The lined spine of the text block can rise towards the gutter while the outer spine retains its curve.

- [Hannah Brown, covering and doublures](https://www.hannahbrownbookbinding.com/the-songs-and-sonnets-of-william-shakespeare-part-two-covering-doublures-and-the-box/). Inspect the group showing the binder forming the cap and the following image of the opened board. The leather turns around the edge. The facing paper conceals much of the return in the finished book. This is a new binding, so it informed the path of the skin.
- [Studio’s museum comparisons](../../../other-checks.md) distinguish the hinge and the open field on Simier’s binding. Localised paler fibres and the transverse wrinkles belong in the bend. The dark dye and shape of the grain vary independently elsewhere.

## Compare the profiles

1. Open a source photograph beside each render. Record its figure, viewing end, support and opening angle. Choose a view looking along the spine from the tail. Align the board plane and scale both views to the same distance between shoulders. Keep the aspect ratios intact.
2. Trace the board edges, joints, outer spine, hollow, endband and folds of the gatherings. Compare the centre height of the opening relative to the shoulder span. Record obscured landmarks as unknown.
3. In J, the striped endband and leather both dip towards a central post. The two stacks meet along a vertical seam. In the rebuild look for folds distributed along a raised arch, the tailband following that arch, and a visible hollow narrowing into each joint.

## Reusable checklist for native Cycles proofs

- [ ] From Studio, repeat the [render procedure](README.md) with `--desk --view hinge --width 960 --samples 14`. Keep the 78 mm field width, seed 23, lighting, exposure and display transform fixed.
- [ ] Check the wider [binding view](sewn.webp) for two seated boards and continuous leather returns.
- [ ] Follow the cobalt marker from the [head of this volume](head.webp) and its [attachment at the head](https://www.gutenberg.org/cache/epub/39318/pg39318-images.html#Page_84), between the leaves and out at the tail. Verify clearance separately in [fit.py](fit.py).
- [ ] Recheck the room at first light and the higher spread under the lamp. Record remaining differences before approval.
