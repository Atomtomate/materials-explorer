# The hanging grip

Look through the hole on either side of the enamel star. The grain of the drawer runs behind both curls. Lift the bail and the shadow from the barrel travels across that grain while the shadow beneath the star stays close to the wood.

## What survives at drawer size

In the first casting, narrow reeds made a long bright reflection across each shoulder. At a distance the grip looked like a bent rod. The second version turns outwards into two deep flared collars. Each collar gives the lamp a bright outer lip, a dark return and one copper band. A smaller reverse curl opens a hole in the lower silhouette, just beyond each collar.

I checked the resting grip and a 42° lift in offline Chrome. At about 300 CSS pixels across a single pull, the individual leaves and screw slots still read. At 150 px the tiny beads merge, but the paired scrolls, blue centre and clear opening above the grip carry the design. At 74 px the opening nearly disappears in the raised view. On a small drawer I would use the hanging pose with live text beside it. Reserve the higher lift for an enlarged detail.

## From hardware to a cabinet

* The [Hammacher, Schlemmer & Co. catalogue, no. 192](https://upload.wikimedia.org/wikipedia/commons/9/9f/Fancy_cabinet_trimmings%2C_drawer_pulls%2C_escutcheons%2C_knobs%2C_hat_pins%2C_ornaments%2C_etc.%2C_etc_%28IA_fancycabinettrim00hamm%29.pdf) gives two useful comparisons. On printed pages 37–38, nos. 5334 and 946 use a central ornament and open scrolls to bridge the posts. On p. 63, nos. 554 and 555 give the hand a ribbed surface. I used the open space to frame a miniature of the instrument above the drawer, then gave the grip twelve flutes.
* [Colonial Williamsburg’s report on Wetherburn’s Tavern](https://research.colonialwilliamsburg.org/DigitalLibrary/view/index.cfm?doc=ResearchReports%5CRR1182.xml&highlight=) records individual handles, a post and nut, a pierced backplate and a bevelled escutcheon in figure 6. The pieces suggest where to separate the parts. The slot on the screw in figure 7 suggested another small recess for the lamp to pick out.

The patterns, profiles and proportions in [hardware.py](hardware.py) are original to this cabinet. The red stone, paired stars and folded leaves echo the other instruments. The nameplate leaves a satin field roughly 218 × 56 scene units centred on (600, 103), measured from the lower left. Keep the text live.

## Reuse and checks

`hardware.build(m, angle=0)` returns five Blender objects. Each bail, including its pins, rotates around a horizontal axis through the two bearings. The screw heads consist of two domed halves rising above a darker slot floor. Every curled leaf has a hollowed cross-section and a narrow, raised midrib. Shared brass shaders on the moving handles sample the surface in its resting coordinates. This keeps pits and scratches attached as the handle turns. The green deposit fades towards the hand-polished centre.

In the studio’s Blender Python environment, run the following check independently of the renderer.

```python
import hardware
print(hardware.check_joints())
```

In the tested build, triangle contact joined all 180 pieces of the left mount into one group, all 55 pieces of its grip into another and all 31 pieces of the plate into a third. The right mount uses the same construction, with different screw angles. The pin and journal surfaces cleared each other at every 10° step from 0° through 80°, and also at 63°. This is a sampled check for visible clashes. Intersecting cast details, unthreaded fixings and simplified bearings make it a rendering model only.
