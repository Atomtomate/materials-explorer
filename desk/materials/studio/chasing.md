# The night garden

Watch the space between the tail of the moth and the leaf underneath. In a straight view their tips almost meet. Look obliquely and the tail crosses the leaf. The two pieces catch the window at different angles, and the wing can cast a shadow across the stem. That small patch of open air does much of the work.

## Four objects, four decisions

* [Lucien Gaillard’s Moth pendant, about 1900, The Met](https://www.metmuseum.org/art/collection/search/491266) combines carved horn and citrines with gold and champlevé enamel. The cabinet takes the idea of mixing finishes on one small insect. Red cabochons mark the thorax and both eyespots, a cool central band breaks up each brass wing and tiny cream beads soften its leading edge.
* [Edgar Bense’s Dragonfly brooch for Boucheron, about 1890, The Met](https://www.metmuseum.org/art/collection/search/770198) uses translucent enamel between open wires. Our cabinet sits against dark leather with little light from behind. Each wing has a bronze backing, enamel with a reflective coat and a separate network of raised veins. The change in hue across a fold comes from a view-dependent shader. The enamel is opaque.
* [René Lalique’s Dragonfly corsage ornament, about 1897–98, Calouste Gulbenkian Museum](https://gulbenkian.pt/museu/en/works/dragonfly-corsage-ornament/) has articulated wings and a segmented body set with cabochons. In this fixed casting, the leading pair of wings lift towards the viewer while the long tails sweep back. Each segment of the abdomen has a separate rounded cap.
* [The French mounts of a potpourri bowl, 1745–49, The Met](https://www.metmuseum.org/art/collection/search/205425) turn acanthus leaves into handles and feet. The cabinet takes a similar structural approach to ornament. Four slotted screws hold two scrolling rails against each leather field. The leaves wind round the rails and the stalks meet beneath the moth. The two eight-point stars echo the dial.

All profiles and curves in [chasing.py](chasing.py) were drawn for this cabinet. The museum links document the comparisons. The local artwork contains no images from these collections.

## What changed in the trials

In the first pass, the gold wires held up at small scale but the dark enamel merged into the ground. The star almost disappeared between the rails. The next pass gave the star an enamel seat and slender ridges along its folded points. Lifting the wing settings exposed their rims, which had sunk into a curved surface. In an oblique test, a stem showed through the gap under one wing. A bronze joint now secures the two ends.

The final pass divides the wings into cool celadon and peacock blue. Each colour occupies several cells. At a mount width of 100 pixels, individual beads and the small cuts along the leading spar lose definition, but the pale edge, the fan of blue and the three red stones remain distinct. Preserve these large shapes when reducing the artwork. Use the small detail to reward a closer look.

The stamped comparison uses the same meshes. Calling `chasing.flatten()` after `chasing.build(m)` presses both mounts down to 1.5 units of relief. The front outline and the lamp stay fixed. The red stones become almost uniform and the leaf tips lose their shadows. Watch the upper wing pass from a broad gold band to a polished edge in the raised view. The wear shader samples position in three dimensions, so compressing the ornament also moves some of the flecks.

## How to reuse it

Each wing is a fan of curved panels. A cubic curve gives the outer contour of each bay. The surface swells between radial ribs, so even a broad light breaks into highlights. A second function follows the same coordinates to place veins, transverse wires, chasing and beads. Changing a scallop moves the attached metalwork with it.

For a leaf, sweep a hollowed, ridged cross-section along a cubic stalk. Rotate the section over its length and taper both ends. Let the serrations advance towards the tip at the outer edges. This makes the leaf curl under itself. A fine gold wire along the midrib gives the window one more edge to catch.

Each mount spans about 246 × 376 cabinet units and rises 43.76 units above the leather. Blender instances the same 166,348 quads twice. The material shader samples the world position so the wear differs on each side. The [studio](index.html) displays the rendered result without loading those meshes.

To check the joins in the Blender Python environment, run the following from the studio directory.

```python
import bpy, chasing
mount = chasing.Garden()
mount.insect()
mount.garden()
print(mount.check_contacts())
```

This checks intersecting triangle surfaces in three dimensions. In the tested build, all 720 patches belonged to one connected component. It catches a bead suspended above the wing even when a frontal image looks correct. The surfaces overlap at joins. Fabrication would require a separate solid model, with thickness, tolerances and attachment hardware specified.
