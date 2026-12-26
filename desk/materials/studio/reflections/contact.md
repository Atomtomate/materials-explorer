# Fitting hardware to a surface

[Try the pull](contact.html) · [See the mounting details](contact.html#mounts) · [Check the photographs](contact.html#reference) · [Read the reference study](joints.md)

The problem was visible separation. In the first studio the high window aimed the grip’s shadow below the drawer. In the [alcove](index.html#alcove/handle), the grip concealed much of what the two fill lights projected. At the same time the three fixed feet of each pull simply entered an uncut plane of walnut. A darker outline would have remained attached to the handle wherever it moved.

The [museum highboy](https://www.clevelandart.org/art/1986.207) gives two different cues. Follow the close edge around a rosette and the broader, displaced shadow of the hanging drop. On the [Gillet door knocker](https://www.clevelandart.org/art/1964.33), light near the bright edge of the arm gives way to deep shadow on the backplate. These are checks on appearance. The proposed fixing arrangement is a design for Nocturne, independent of the historical objects’ internal construction.

## A joint belongs to an assembly

Store a joint with its two parts. Brass on wood can mean a pivot, a surface-mounted plaque or a flush inlay. Each requires different geometry. The [recipe](junctions.json) records the board, the hardware groups, section coordinates, offsets, fixing positions, finish wear and test lights. One unit is 1/1200 of the case width. The face is XY, z = 0. Z increases towards the viewer.

| Relationship | Geometry | Surface response | Test |
|---|---|---|---|
| Loaded foot | Recover the underside contour and offset it to cut a matching socket. Fit a brass shoulder and a post. | The wood owns compression, lifted shellac and dirt at the edge. | Take off the metal. The recess should follow the foot, including its scallops. |
| Raised casting | Stand the open scrolls off the surface on those feet. | Keep clean wood in the open spaces. Light reaches the wood through the pierced casting. | Change light direction. The projected edge moves while the recess stays put. |
| Moving pin and grip | Use a separate transform at the journal. Keep the pin and bore radii distinct. | Grip wear follows the handle. Add an impact mark only where the swept shape can actually hit the board. | Compare the same two exposed wood patches in both poses. Check for collisions throughout travel. |
| Bezel on padded hide, proposed | Recess and compress the leather under the lip, with a short recovery outside. | Flatten grain under pressure and keep creases beyond it. | Inspect the seam at a grazing angle and under opposite lights. |
| Flush stringing, proposed | Route a slot, fit the strip level with the face. | A short seam and different roughness can show the edge. | A long raised shadow would indicate a proud strip. |

Only the first three relationships are implemented in this experiment. [contact.py](contact.py) reuses the studio models. It reads the seven bottom loops on the fixed pieces before posing the assembly. It expects planar, downward-facing polygon caps on the original castings. A different receiver needs its own local frame and contact contours. For a triangulated mesh, provide a boundary loop or merge the planar triangles first. The object indices refer to the order returned by [the hardware builder](../hardware.py).

### Building the seats

1. Build matched contours from the same underside. The four pivot feet have fourteen lobes each. The two central bosses have twelve each. The plaque uses a single continuous stepped boundary. Apply the cuts to the front alone. Rays check the floor at all seven pockets and the depth of all eight holes.
2. The pocket floor sits 1.65 units below the face. Leave 0.30 side clearance at the bottom and flare the mouth to a 1.65 offset. A bronze shoulder starts at the floor, rounds into a brass lip and returns beneath the casting. Four posts run through the board, two locating pins sit behind the stars and two pilots sit below the plaque screws. These are simplified shafts without threads or rear nuts.
3. Move the supported casting and hinge out 2.35 units together. The plaque moves out 2.10. The raised ornament now has space for light below its edges. A 4.9-radius axle settles 0.434 in a 5.35-radius journal. The 48-sided bore limits the usable offset. A geometry check sampled motion through 80° at 5° intervals plus 34°, 52° and 63°. This is a static clearance check.
4. Calculate distance from the actual contour segments in board coordinates. A deterministic three-channel map covers residue, exposed fibres and compression. Dirt changes both colour and roughness. Compression and broken finish reduce the clear coat. The mask is restricted to the receiver. Set the receiver wear value to zero to keep the solid joint and omit this treatment. The castings retain the separate [handled brass finish](../catalog/index.html#service).
5. Render each pose with all the objects present in the same scene. There is no screen-space drop shadow. Full, camera-hidden and removed views all use Cycles. The camera-hidden view preserves reflections, bounced light and blocked light. It is a useful diagnostic, not a pure direct-shadow pass. The removed view keeps the cut and finish.

### Lighting tests

The [six-room experiment](README.md) supplies the original control. For this test use the [matched levels](contact-readings.json) and the same orthographic front view. Both new lighting setups reuse the Pump House interior and the alcove fill. The high side window retains a walnut reflector. The low lamp needs a clear path past that board, so it leaves the reflector out. The same key lights the whole cabinet. The light modifiers do not follow the grip.

| Test | Result |
|---|---|
| Original soft fill on the flat board | A weak shadow at the lower trim, much of it hidden from the front. |
| Side window, fitted hardware | A clear side shadow from the arm. The line under the grip still competes with the lower moulding. |
| Low reading lamp, fitted hardware | The shadow falls into the open space above the hanging grip. On lifting, it travels onto the upper trim. The direction also changes the glass highlight and the balance of the two moths. |

The full views compare complete alternatives. Use [the mounting detail pair](contact.html#mounts) for the controlled earlier-fit versus recessed comparison under a single lamp. Both the light size and its angle matter. [PBRT, figure 12.15](https://pbr-book.org/4ed/Light_Sources/Area_Lights) illustrates the loss of definition with larger emitters.

## Evidence at the same pixels

Select **Track the shadow**. Switch between **Fitted** and **Shadows**, then lift the grip. **Wood only** removes the fittings and gives the 100% reference. The marks are anchored to the board. The camera looks straight at x = 52–412, y = −7–209. The wood above the hanging barrel remains visible below the raised one.

| Reading lamp, full assembly | Hanging | Lifted 52° | Change |
|---|---:|---:|---:|
| Above grip, x 240–264, y 72–75 | 0.005609 | 0.032069 | 5.72× brighter |
| Upper moulding, x 288–312, y 178–181 | 0.035031 | 0.005731 | 83.6% darker |
| Control strip, x 72–96, y 72–75 | 0.019444 | 0.019566 | 0.6% brighter |

The [sampling script](test-shadow.cjs) reads the 1350 × 810 PNGs before WebP encoding. It decodes sRGB and averages relative display luminance over the pixel centres in each patch. The first two patches contain 1,080 and 990 pixels. These local readings include tone mapping, reflections, indirect light and denoising. They measure visible change. The camera-hidden run gives nearly the same changes at these points. [All readings and coordinates](shadow.json) include the additional rigs.

The same lower strip becomes 16.5% darker with the earlier alcove and 77.2% darker with the side window when the handle is raised. Both lights send the cast shadow in a different direction from the lamp. The comparison illustrates why the choice of light depends on where a cabinet allows room for a moving shadow.

At 240 px cabinet width the lip of the seat is a fraction of a pixel. Judge the space inside the pull and its separation from the drawer. At larger sizes inspect the seat and holes. The underlying walnut map has limited fine detail in the extreme close-ups. The browser switches between rendered poses. It does not simulate a continuously swinging handle.

### Rebuild

From the studio directory prepare the [lighting study](README.md) and its grey-card readings first. The wrapper uses the studio Blender Python environment with Pillow and NumPy. Enable CUDA if available. The final script produces the local web assets, the per-view hashes and the measurement files.

~~~powershell
$env:CABINET_CUDA=1
& .\reflections\rebuild-contacts.ps1
node reflections/test-shadow.cjs
~~~

For one isolated preview use the following command. The prefix keeps the render separate from the full-size measurement inputs.

~~~powershell
& .\run.ps1 reflections\contact.py lamp 'pull-set,pull-set-up,pull-set-open,pull-set-bare' 900 8 preview-
~~~

For a live application, cache complete drawer states by joint profile, receiver finish, pose, camera and lighting. Reuse the seat and finish for every pose. Invalidate the affected receiver lighting, including adjacent trim, whenever the grip or source moves. Keep the lettering live. The editor and production desk are unchanged by this experiment.
