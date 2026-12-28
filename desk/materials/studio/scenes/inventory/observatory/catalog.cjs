'use strict';
// Names are local to the capture group. A blank name uses a tagged study part
// or a shared surface below. All ratings here are provisional for this room,
// in the order importance, present detail, target. IDs follow the same role
// across rooms even when the maker, the assembly or the collection changed.
const groups=[
  ['Cobalt press','trial/instrument.py#casing','Base',[
    ['Fired enamel','cobalt-press','Cobalt recording press',[5,4,4],'Anchors the star glass on the left of the desk.'],
    ['Spun foot','press-foot','Spun brass foot',[4,4,4],'Seats the recorder on the walnut.'],
    ['Trim','press-trim','Gilt case bands',[3,3,4],'Separate the foot, shoulder and collar.'],
    ['Flakes in the glaze','press-glaze','Gold flecks in the glaze',[2,3,3],'Break up the blue field under grazing light.'],
    ['Stars in gold leaf','press-stars','Eight-point gold stars',[3,3,4],'Repeat the celestial motif on the housing.'],
    ['Foot pin','press-foot-pins','Foot pins',[2,3,3],'Mark the seam above the foot.'],
    ['Seat peg','press-seat-pegs','Drum seat pegs',[2,3,3],'Join the drum visually to the shoulder.'],
    ['Collector','press-collector','Collector drum',[3,3,4],'Steps the housing down to the spindle.'],
    ['Throat · Vitreous cobalt','press-throat','Enamel throat',[3,3,4],'Links the brass drum to the spindle.'],
    ['Seal','press-seals','Spindle seals',[2,3,3],'Define the changes in the spindle collar diameter.'],
    ['Spindle','press-spindle','Mounting spindle',[3,3,4],'Supports the glass above the neck.'],
    ['Steam line','steam-lines','Copper steam lines',[3,3,4],'Connect the base to the tall valve assembly.'],
    ['Sleeve','steam-sleeves','Steam line couplings',[2,3,3],'Mark where the pipes meet fittings.'],
    ['Cap nut|Valve bridge','valve-bridge','Valve bridge and nuts',[3,3,4],'Links the two steam lines.'],
    ['Feed','valve-feed','Feed pipe',[2,3,3],'Runs from the valve toward the escapement.'],
    ['Needle|Setting pin','setting-needle','Setting needle and pin',[2,3,3],'Gives the valve a small projecting control.']
  ]],
  ['Cobalt press','chamber/works.py#index','Restaged',[
    ['Escapement housing','press-drive','Escapement and drive wheel',[4,4,4],'Suggests how the recorder advances the strip.'],
    ['Bushing','drive-bushings','Drive bushings',[3,3,4],'Frame the wheel and centre shaft.'],
    ['Tooth','drive-teeth','Wheel teeth',[3,3,4],'Give the drive wheel its radial rhythm.'],
    ['Spoke','drive-spokes','Wheel spokes',[3,3,3],'Connect the hub to the toothed rim.'],
    ['Drive screw','drive-screw','Central drive screw',[2,3,3],'Catches a pinpoint highlight on the axle.']
  ]],
  ['Cobalt press','trial/almanac.py#tape','Base',[
    ['Printing head','printing-head','Printing head',[4,3,4],'Places the strip outlet on the front face.'],
    ['Bezel','print-bezel','Printer bezel',[3,3,3],'Frames the dark slit against the enamel.'],
    ['Throat · Hardened iron','print-slot','Paper throat',[3,3,3],'Forms the dark recess behind the strip.'],
    ['Die|Ink','print-die','Die and ink pad',[3,3,4],'Define the point where star marks emerge.'],
    ['Clamp|Die lock|Locking bolt','print-fasteners','Die locks, bolts and clamps',[2,3,3],'Show how the head is fastened.'],
    ['Curved guide|Guide','atelier-paper-guides','Paper guides and rollers',[2,3,3],'Guide the strip past the press die.']
  ]],
  ['Cobalt press','chamber/desk.py#writing_angle','Restaged',[
    ['Indigo almanac','almanac-strip','Indigo chart strip',[4,4,4],'Leads the eye from the machine over the desk edge.'],
    ['Tape edge','strip-borders','Chart strip borders',[2,3,3],'Trace both edges around the bends.'],
    ['Guiding print','strip-glyphs','Printed star glyphs',[3,3,3],'Mark the main observations along the paths.'],
    ['Fine gold dust','strip-speckles','Fine star print',[2,3,3],'Fill the spaces between the chart lines.'],
    ['Suns','atelier-printed-rays','Printed star rays',[2,3,3],'Mark the brighter observations on the strip.']
  ]],
  ['Cobalt press','trial/almanac.py#vapour','Base',[
    ['Boiler draught','atelier-boiler-jet','Boiler steam',[3,3,4],'Show the exhaust leaving the press beside the die.']
  ]],
  ['Cobalt press','trial/almanac.py#tape','Shared',[
    ['','strip-charts','Dotted star paths',[3,3,4],'Connect the main observations in three courses along the tape.']
  ]],
  ['Winding and print works','chamber/works.py#screw','Added',[
    ['Punched seat','press-washers','Recessed screw seats',[2,3,3],'Bed the heads of the fasteners against the casing, die and hood.'],
    ['Slotted screw|Driver slot','press-screws','Slotted case screws',[3,3,4],'Secure the turned case and printing works with a separate cut across each head.']
  ]],
  ['Winding and print works','chamber/works.py#collets','Added',[
    ['Turned edge','press-turning','Turned shoulder edges',[3,3,4],'Trace the steps between the foot, shoulder and spindle.'],
    ['Dog seat|Rivet head','press-dogs','Riveted hold-downs',[2,3,3],'Clamp the lower shoulder clear of the pipe and outlet openings.'],
    ['Flaked gilt edges','press-gilt-flakes','Gilt edge flecks',[3,3,4],'Follow the curvature of the spun case with tapered flecks of gold.']
  ]],
  ['Winding and print works','chamber/works.py#worn_enamel','Added',[
    ['Gilt under the cobalt','press-enamel-loss','Exposed ground under the enamel',[3,4,4],'Show irregular patches of metal where the hand rubs the blue case.'],
    ['Craquelure','press-crazing','Hairline glaze cracks',[3,3,4],'Break the enamel between the mouldings with tapering cracks.']
  ]],
  ['Winding and print works','chamber/works.py#pumps','Added',[
    ['Pipe seat|Gland thread|Compression ring','pump-seats','Pipe glands and rings',[3,3,4],'Seat the two pump lines at four levels, with a seal on either side of each fitting.'],
    ['Piston rod|Piston seat|Bind','pump-pistons','Twin plungers and collars',[3,3,4],'Carry the paired rods up through the collars on the pressure lines.'],
    ['Pressure union','pump-union','Pressure union',[2,3,3],'Step down the connection above the piston rods.'],
    ['Reservoir line|Valve fork|Valve pin','pump-loop','Reservoir return and clevis',[3,3,4],'Bend the return behind the plungers and pin the fork across it.']
  ]],
  ['Winding and print works','chamber/works.py#index','Added',[
    ['Winding spindle','winding-spindle','Winding spindle',[3,3,4],'Bring the drive axle out to the offset pinion.'],
    ['Pinion bed|Foot of the bracket|Gusset fillet','pinion-bracket','Pinion bed and bracket',[3,3,4],'Brace the wheel on two short posts with fillets at their feet.'],
    ['Dark pinion plate|Beaded gear edge','pinion-plate','Blackened backplate and beads',[3,3,4],'Set the bright wheel teeth against a dark plate edged with raised rings.'],
    ['Pitch markings','pinion-scale','Pitch scale',[3,3,4],'Mark 96 intervals on the pinion face with longer strokes every fourth division.'],
    ['Lock nut|Axle button|Garnet','pinion-retainer','Jewelled axle retainer',[3,3,4],'Finish the hexagonal nut with a button and a dark red stone.'],
    ['Spring keeper','pinion-spring','Spring keeper',[2,3,3],'Follow the outside of the wheel with a bent brass guard.'],
    ['Winding index','pinion-pointer','Winding pointer',[3,3,4],'Place a tapered pointer across the ring of pitch marks.']
  ]],
  ['Winding and print works','chamber/works.py#spout','Added',[
    ['Guide shoe|Return lip','outlet-guides','Guide shoes and curved returns',[2,3,3],'Guide the chart around the two inside corners of the outlet.'],
    ['Drive plate|Drive plate lip','rewind-plates','Rewind end plates',[3,3,4],'Close both ends of the winding drum with raised brass rims.'],
    ['Rewind axle|Recessed crank','rewind-crank','Rewind axles and cranks',[2,3,3],'Project a recessed turning socket from each drive plate.'],
    ['Press rail','outlet-rails','Chart feed rails',[3,3,4],'Span the outlet at the upper and lower edges of the feed.'],
    ['Steam vent','outlet-vents','Steam vents',[2,3,3],'Form a bank of nine vents alongside the printed strip.']
  ]],
  ['Winding and print works','chamber/works.py#hood','Added',[
    ['Enamel return|Face of the arch','hood-lining','Enamel hood and brass facing',[3,3,4],'Bridge the rollers with a lined arch and a narrow front face.'],
    ['Steam hood|Lower lip','hood-rim','Rolled hood edges',[3,3,4],'Pick out the arch and the bowed lip below the chart.'],
    ['Hood shoe','hood-brackets','Hood shoes',[2,3,3],'Brace the feet of the steam hood against the press.'],
    ['Outer skirt|Turned shoe','press-skirt','Stepped outer skirt',[3,3,4],'Wrap the press foot with a stepped brass flange and six turned beads.']
  ]],
  ['Star glass','chamber/optic.py#jewel','Rebuilt',[
    ['','star-glass','Table-cut star glass and seat',[5,4,5],'Hold the binary behind a flat viewing face and a ring of individually coloured facets.'],
    ['Lapping edge','atelier-lapping','Facet polishing marks',[2,3,4],'Catch short glints on selected edges around the crown.']
  ]],
  ['Star glass','chamber/optic.py#glass','Rebuilt',[
    ['','binary-stars','Binary stars and sights',[4,4,5],'Set two luminous centres against the dark backing inside the flint.'],
    ['Silver diffraction','star-rays','Diffraction crosses',[3,3,4],'Extend the two bright points along narrow horizontal and vertical rays.'],
    ['','transit-path','Transit filament',[3,4,4],'Trace the crossing with a fine metallic curve behind the sights.'],
    ['','minute-marks','Transit markers',[3,3,4],'Space thirteen luminous points along the path with dark intervals between them.'],
    ['Flint specks','glass-inclusions','Flint inclusions',[3,3,4],'Distribute tiny flecks around the two principal stars without obscuring their centres.']
  ]],
  ['Star glass','studies/star_glass/study.py#_assemble','Study',[
    ['','graduated-armilla','Equatorial scale ring',[4,4,5],'Carry the brass scale and its clamp around the cut crystal.'],
    ['','crossing-armilla','Wide crossing ring',[4,4,4],'Carry the paired rails, bridge and small fasteners across the equator.'],
    ['','inner-armilla','Inner armillary rings',[3,4,4],'Set three finer hoops at different angles to the viewing face.'],
    ['','armilla-divisions','Equatorial graduations',[4,4,5],'Place engraved numbers, ticks, diamonds and register lines on the moving ring.'],
    ['','armilla-lips','Rolled scale edges',[3,3,4],'Outline both edges of the scale with thin wires.'],
    ['','meridian','Enamel meridian and fork',[4,4,5],'Support the graduated assembly between the curved yoke and its fork.'],
    ['','meridian-rails','Meridian rails and reveals',[3,4,4],'Separate the blue infill from the bright outer edges of the yoke.'],
    ['','meridian-pins','Yoke rivets and seat bolts',[3,3,4],'Secure the raised edges and clamp the fork to the seat.'],
    ['','transit-axis','Transit stay',[3,3,4],'Brace the counterpoise against the instrument axis.'],
    ['','bearing-axles','Arbors and bushes',[3,3,4],'Carry the spindle through its pair of bearing sleeves.'],
    ['','bearing-buttons','Jewelled bearing and jaws',[4,4,4],'Hold the stone between three shaped jaws inside a fluted bearing.'],
    ['','vernier','Sliding vernier',[4,4,5],'Read a fraction of a division against the index on the movable carriage.'],
    ['','knurled-nuts','Crown, spindle and collars',[3,4,4],'Carry the adjusting drum and jewel above the vernier.'],
    ['','knurl-ridges','Crown grip ridges',[3,3,4],'Give the turning drum a textured grip.'],
    ['','pole-cap','Polar cap and finial',[3,3,4],'Close the yoke at its pole with a ring and stone.'],
    ['','counterpoise-arm','Counterpoise shaft',[3,3,4],'Carry the balancing weight beyond the pivot.'],
    ['','counterpoise-lock','Counterpoise pivot',[3,4,4],'Retain the pivot stone in a three-screw enamel setting.'],
    ['','counterweight','Tracking counterweight',[3,4,4],'Balance the carriage with a turned weight and locking collet.']
  ]],
  ['Star glass','chamber/optic.py#register','Rebuilt',[
    ['Long graduation','atelier-dial-cuts','Dark degree scale',[3,4,4],'Place 360 dark strokes beside the brass scale with longer marks every five and ten degrees.']
  ]],
  ['Star glass','studies/star_glass/trunnion.py#_balance','Shared',[
    ['','atelier-weight-trim','Counterweight trim',[2,3,3],'Edge the blue grip with four gold mouldings and a pair of bronze rules.'],
    ['','atelier-weight-stem','Weight stem and collars',[2,3,3],'Lock the weight to the shaft with two knurled collets.']
  ]],
  ['Star glass','studies/star_glass/trunnion.py#_cover','Shared',[
    ['','atelier-bearing-cuts','Bearing flutes and rule',[2,3,4],'Break up the smooth bearing cap with a ring and 36 fine tool marks.']
  ]],
  ['Writing table','studies/reading_lamp/study.py#build','Study',[
    ['','reading-lamp','Articulated reading lamp',[5,4,5],'Aim a chased brass bell at the open atlas from a weighted pedestal.'],
    ['','lamp-foot','Weighted lamp foot',[3,4,4],'Seat the lamp on its turned base with recessed fasteners and star ornament.'],
    ['','lamp-upright','Cranked stem and grip',[3,3,4],'Raise the pivot above the foot and provide a handhold.'],
    ['','lamp-ferrules','Stem ferrules and gland',[3,3,4],'Close the joints where the stem enters its collars.'],
    ['','lamp-hinge','Indexed pivot and rocker',[4,4,5],'Set the arm angle against a rule, wheel and fixed index between the cheeks.'],
    ['','lamp-counterbalance','Counterarm and sliding weight',[3,4,4],'Balance the shade with a lockable weight on the opposite end of the rod.'],
    ['','lamp-neck','Bent neck and union',[4,3,4],'Carry the fitting over the illuminated page.'],
    ['','lamp-socket','Turned socket and gland',[3,3,4],'Join the shade to the neck above the bulb.'],
    ['','lamp-bulb','Frosted bulb and neck',[3,3,4],'Spread the switched reading light across the atlas.']
  ]],
  ['Writing table','studies/reading_lamp/study.py#build','Shared',[
    ['','lamp-lining','Ivory shade lining',[3,3,4],'Return warm light from the inner face of the bell.'],
    ['','lamp-beads','Rolled lamp beads',[2,3,3],'Break the rim and socket into narrow bands of reflected light.']
  ]],
  ['Atlas','studies/atlas/study.py#build','Study',[
    ['','atlas','Open celestial atlas',[5,4,5],'Present two curved printed sheets and a tipped guard across the central fold.'],
    ['','atlas-boards','Leather boards and pastedowns',[3,4,4],'Support each half of the book on a covered board with turned-in edges.'],
    ['','atlas-fillet','Gilt rolls and crests',[3,3,4],'Frame the cover with pressed gold lines and corner ornament.'],
    ['','atlas-spine','Hollow back and joints',[3,4,4],'Bridge the two boards and let the gatherings rise at the fold.'],
    ['','atlas-headband','Headcaps and sewn endbands',[3,4,4],'Bind the ends of the folded sections with contrasting thread.'],
    ['','atlas-cords','Endband cores',[2,3,3],'Support the wrapped thread at head and tail.'],
    ['','atlas-edges','Cut edges and fibres',[3,4,4],'Show the exposed thickness of the stacks and the torn fibres of the top sheets.'],
    ['','atlas-gatherings','Gatherings and loose leaves',[4,4,4],'Raise separate loose leaves over each lower page block.'],
    ['','atlas-bookmark','Ribbon and bound edges',[3,3,4],'Keep the place with a corded ribbon tucked between leaves.']
  ]],
  ['Atlas','studies/atlas/study.py#build','Shared',[
    ['','atlas-rules','Page borders',[3,3,3],'Frame the two printed fields on the open spread.'],
    ['','atlas-grid','Sidereal chart grid',[3,3,4],'Locate the left-page stars against the finer engraved grid.'],
    ['','atlas-stars','Chart stars',[4,3,4],'Mark the bright observations and smaller stars within the left diagram.'],
    ['','atlas-stipple','Printed background stars',[3,3,4],'Fill the two fields with fine points around the larger symbols.'],
    ['','atlas-plate','Spiral plate boundary',[2,3,3],'Contain the spiral within the border of the right-hand plate.'],
    ['','atlas-notes','Observation notes',[4,3,4],'Place the smaller notation around the right-hand figure.']
  ]],
  ['Field notes','chamber/atlas.py#chart','Added',[
    ['The linked stars','atlas-triangulation','Constellation linework',[4,4,4],'Join thirteen principal sights with dark strokes that follow the bent left sheet.'],
    ['Copperplate spiral','atlas-galaxy','Spiral galaxy plate',[4,4,4],'Wind broken ink strokes and small stars around the tilted spiral on the right sheet.']
  ]],
  ['Writing table','chamber/desk.py#board','Restaged',[
    ['Walnut writing surface','writing-table','Walnut writing desk',[4,4,4],'Seats the recorder, atlas, lamp, tea and magnifier in a common plane.'],
    ['Bolection','desk-moulding','Raised edge moulding',[3,3,3],'Gives the desktop a second edge beneath the lip.'],
    ['Gold fillet','desk-fillet','Gold edge fillet',[2,3,3],'Catches a thin line of reflected light below the moulding.'],
    ['Frieze','desk-frieze','Indigo frieze',[2,2,3],'Fills the underside behind the drawer fronts.']
  ]],
  ['Writing table','chamber/desk.py#writing_angle','Restaged',[
    ['Inlay','desk-inlay','Parallel brass inlays',[3,3,3],'Trace the front of the desk beneath the book and tape.'],
    ['Drawer','desk-drawers','Drawer fronts',[2,2,3],'Subdivide the lower desk face beneath the frame.'],
    ['Pull|Rose','desk-pulls','Drawer rosettes and pulls',[2,3,3],'Give each drawer a point to grasp.']
  ]],
  ['Writing table','trial/lens.py#optics','Restaged',[
    ['Magnifying glass','magnifier','Hand magnifier',[4,3,4],'Bridges the visual gap between the recorder and the atlas.'],
    ['Retainer','magnifier-retainer','Retaining rings',[2,3,3],'Seats the lens visually inside the magnifier.'],
    ['Biconvex','magnifier-lens','Biconvex lens',[3,3,4],'Picks up reflected light near the centre of the desk.'],
    ['Collar|Handle button|Loupe handle','magnifier-handle','Loupe handle, collars and button',[3,3,3],'Grounds the magnifier in the hand-tool scale.'],
    ['Turned cuts','atelier-loupe-marks','Loupe rim tool marks',[2,3,3],'Break up the polished rim of the magnifier.']
  ]],
  ['Writing table','trial/reading.py#cup','Base',[
    ['Saucer foot','saucer-stand','Brass saucer stand',[3,3,3],'Raises the tea service off the walnut.'],
    ['Coaster|Gilded saucer','saucer','Gilt porcelain saucer',[3,3,3],'Catches a light rim under the teacup.'],
    ['Porcelain','teacup','Porcelain teacup',[4,3,4],'Gives the observatory a human scale beside the lamp.'],
    ['Gilded lip','cup-lip','Gilt cup rim',[2,3,3],'Trace the cup opening above the two blue bands.'],
    ['Loop','cup-handle','Gold loop handle',[2,3,3],'Completes the silhouette on the right of the cup.'],
    ['Tea','tea','Tea surface',[3,3,4],'Reflects light within the rim.']
  ]],
  ['Writing table','trial/reading.py#vapor','Base',[
    ['Steam','tea-steam','Steam above the cup',[3,3,4],'Signals a recently occupied desk.']
  ]],
  ['Traces of use','trial/nook.py#porcelain','Base',[
    ['Delphinium transfer','cup-transfer','Blue delphinium transfer',[3,3,3],'Wrap three sprigs of flowers around the porcelain bowl.'],
    ['Cobalt band','atelier-cup-bands','Cobalt bands',[2,3,3],'Frame the painted sprigs near the lip and foot of the cup.']
  ]],
  ['Traces of use','trial/pigment.py#lamplight','Base',[
    ['Lamplight in the air','atelier-lit-dust','Dust in the lamp beam',[3,3,4],'Catch the reading light in a scattering volume above the pages.']
  ]],
  ['Traces of use','trial/atelier.py#staging','Base',[
    ['Tea tray rail|Tea tray rim','atelier-tea-rails','Travelling china guard',[3,3,4],'Surround the saucer with a protective rail.'],
    ['Bracket|Porcelain stop|Porcelain stop finial','atelier-tea-stops','China stops and brackets',[2,3,4],'Support the guard and restrain the china.'],
    ['Glaze losses','atelier-scratches','Press shoulder scratches',[3,3,4],'Show where handling has worn the lacquer.'],
    ['Collar rivet','atelier-collar-rivets','Press collar rivets',[2,3,3],'Fasten the raised collar around the press.']
  ]],
  ['Traveller’s trunk','trial/nook.py#trunk','Base',[
    ['Travel trunk','atelier-trunk','Oak travelling trunk',[2,3,3],'Place a case below the desk between the foreground and the shelves.'],
    ['Trunk lid|Trunk lip','atelier-trunk-lid','Leather lid and lip',[2,2,3],'Show where the case opens.'],
    ['Brass end cap','atelier-trunk-corners','Brass corner caps',[1,2,3],'Protect the four corners of the lid.'],
    ['Trunk strap','atelier-trunk-straps','Securing straps',[2,2,3],'Carry the dark leather bands over the lid and down the front.'],
    ['Catch|Hasp','atelier-trunk-fasteners','Hasps and catches',[1,3,3],'Close the straps at the front of the case.'],
    ['Handle pin|Trunk handle','atelier-trunk-handle','Carrying handle and pins',[1,3,3],'Fasten the grip to the lid.']
  ]],
  ['Writing surface','chamber/desk.py#board','Rebuilt',[
    ['Wear along the grain','desk-wear','Worn lacquer and edge scratches',[3,4,4],'Follow the grain across the flat boards and around the chamfer where arms rest.']
  ]],
  ['Writing surface','chamber/desk.py#board','Added',[
    ['Board joint|Joint shine','board-joints','Plank joints',[3,3,4],'Separate the walnut boards with paired dark seams and bright edges.'],
    ['Fine brass stringing','desk-stringing','Brass stringing',[2,3,3],'Run paired narrow lines across the front and back of the top.'],
    ['Table edge','desk-bead','Front edge beads',[2,3,3],'Step the writing edge down in three thin bands.'],
    ['Wave inlay','desk-wave','Scalloped inlay',[2,3,3],'Repeat a shallow brass wave inside the front stringing.']
  ]],
  ['Writing surface','chamber/desk.py#tea','Added',[
    ['Tea gilt edge','tea-fillet','Tea service fillets',[2,3,3],'Trace the profiles of the saucer, foot and cup with seven contrasting rings.'],
    ['Gimbal rail cuff|Cup keeper','tea-keepers','Cup rail cuffs and keepers',[2,3,3],'Fit cuffs and top rings to the four posts of the china guard.'],
    ['Enamel grip|Grip wire','tea-grip','Enamel handle grip',[3,3,4],'Wrap the white handhold with two pairs of gold wires.'],
    ['Reflected rim in the tea','tea-reflection','Inner tea reflection',[2,3,3],'Place a fine elliptical reflection inside the full cup.'],
    ['Small bluebells','tea-bluebells','Bluebell border',[2,3,3],'Repeat paired blue brush marks above the foot of the cup.']
  ]],
  ['Writing surface','chamber/desk.py#luggage','Added',[
    ['Travelling case','map-case','Upright map case',[3,3,3],'Place a second, narrow case in front of the reading chair.'],
    ['Cover|Case edging|Brass corner','map-lid','Map case cover',[2,3,3],'Protect the corners of the flat cover and edge it with brass.'],
    ['Case handle strap|Case front strap','map-straps','Map case straps',[2,3,3],'Continue two straps from the handle side down the front.'],
    ['Buckle|Clasp','map-clasps','Map case buckles',[2,3,3],'Hold the two front straps at the lid joint.'],
    ['Handle stitch|Trunk piping','map-stitches','Map case seams',[1,3,3],'Edge the handles with stitches and run four piped seams across the front.']
  ]],
  ['Observatory','trial/room.py#window','Base',[
    ['Vault rib','vault-ribs','East window ribs',[4,3,4],'Divide the planet view and cast directional shadows across the room.'],
    ['Astragal|Inner bead','rib-beads','Astragals and inner beads',[3,3,3],'Pick out the lit edges of the vault.'],
    ['Half wall','window-wall','Window half wall',[2,2,2],'Closes the room below the sill.'],
    ['Sill','window-sill','Oak sill',[3,3,3],'Anchors the near window edge against the sky.'],
    ['Light catcher','sill-catcher','Brass sill lip',[2,3,3],'Catches light at the inner edge of the sill.'],
    ['Skirting|Skirting panel','skirting','Lower skirting and panel dividers',[2,3,3],'Divide the wall below the window.'],
    ['Metal lining','vault-spandrel','Window spandrel',[2,2,2],'Closes the joint between window and rear wall.']
  ]],
  ['Observatory','trial/nook.py#alcove','Base',[
    ['Floor','floor','Observatory floor',[2,2,2],'Supports the seating group and receives light beneath the frame.'],
    ['Spine','back-wall','Main rear wall',[3,2,3],'Forms the blue field behind the bookcase.'],
    ['Night wall','port-wall','Night wall',[2,2,2],'Bounds the far left of the sleeping nook.'],
    ['Port return','port-corner','Port return',[1,2,2],'Encloses the room on the left.'],
    ['Incised line|Pilaster','wall-pilasters','Pilasters and incised lines',[3,3,3],'Give the wall behind the glass a vertical rhythm.'],
    ['Fillet|West moulding','roof-arches','West mouldings and fillets',[3,3,3],'Carry the room silhouette up and over the instrument.'],
    ['Gable','alcove','Rear gable',[1,2,2],'Stops the view through the west arch.'],
    ['West floor','atelier-west-floor','Raised floor',[2,2,2],'Lift the bunk above the main room.'],
    ['Gable panels','atelier-gable-panels','Vertical gable panels',[2,2,3],'Divide the wall behind the bed.'],
    ['Celestial vault','atelier-celestial-vault','Gilded barrel rib',[3,3,3],'Frame the glass against the gallery above the shelves.'],
    ['Peg in the barrel','atelier-vault-pegs','Barrel rib pegs',[2,2,3],'Pin the gilded edge to the arch.']
  ]],
  ['Pinned window','chamber/bay.py#mount','Rebuilt',[
    ['Transom','transoms','Splayed east transoms',[4,3,4],'Carry two diagonal rails across the sky at different slopes.'],
    ['Lower sash','lower-sashes','Lower sash bars',[3,3,4],'Divide the panes below the low rail with six uprights.'],
    ['Glazing fillet','glazing-beads','Glazing fillets',[2,3,3],'Lay two fine brass strips against each lower sash.'],
    ['Washer|Vault stud|Bolt crown','window-rivets','Vault studs and washers',[3,3,4],'Fasten the arched ribs with three-part stud assemblies.']
  ]],
  ['Pinned window','chamber/bay.py#mount','Added',[
    ['Sash socket|Sash ferrule','sash-seats','Sash sockets and ferrules',[2,3,3],'Seat the bars against the sill and lower transom.'],
    ['Rib return|Rolled arch web','rib-web','Rolled rib and return',[3,3,4],'Give the widest rib depth along both the side and front faces.'],
    ['Rib bead|Valley gilding','rib-gilding','Gilded rib channels',[2,3,3],'Follow the changing profile of the broad rib with narrow bright lines.'],
    ['Side bolt|Head of bolt','rib-bolts','Side bolts',[2,3,3],'Pin the lateral return with paired rows of domed bolts.'],
    ['Splice plate','rib-plates','Splice plates',[3,3,4],'Wrap the ribs with bands at the joints between sections.'],
    ['Sill moulding','sill-profile','Sill mouldings',[2,3,3],'Build out the sill with five stepped bands.'],
    ['Apron panel|Sill runner','sill-apron','Panelled apron',[2,3,3],'Repeat a brass-edged panel beneath the sill.']
  ]],
  ['Pinned window','chamber/bay.py#shutters','Rebuilt',[
    ['East shutter|Louvre split|East cross stay','east-screen','Eastern louvres and stays',[4,4,4],'Break the light into uneven bands through the side opening beyond the desk.']
  ]],
  ['Pinned window','chamber/bay.py#shutters','Added',[
    ['Library light|Fine transom','clerestory','Library roof shutters',[4,3,4],'Cut the light above the library into broad strips and slender subdivisions.'],
    ['Roof brace|Top rail','clerestory-frame','Roof braces and top rail',[2,3,3],'Support the shutter bank above the camera view.'],
    ['Solar shutter|Divider','solar-shutters','Solar fan shutters',[4,3,4],'Cast narrow bands across the desk through forty high vanes and ten dividers.'],
    ['West vault return','vault-return','West vault return',[2,2,3],'Close the high wall behind the west passage.']
  ]],
  ['Sleeping berth','chamber/alcove.py#build','Rebuilt',[
    ['Over the door','door-head','Arched door head',[2,3,3],'Close the wall above the outer arch all the way to its curved soffit.'],
    ['Worn brass nosing','atelier-nosing','Brass step nosings',[2,3,3],'Outline the three worn edges leading up to the berth.']
  ]],
  ['Sleeping berth','chamber/alcove.py#build','Shared',[
    ['','atelier-fan-vault','West vault infill',[2,3,3],'Fill the curved space over the entrance to the sleeping berth.']
  ]],
  ['Sleeping berth','chamber/alcove.py#build','Added',[
    ['West undercut|Cut reveal','berth-reveal','Cut doorway reveal',[2,2,3],'Finish the side of the opening with a recessed timber and dark lines.'],
    ['West floorboard','berth-boards','Raised floorboards',[2,3,3],'Lay twelve boards along the sleeping platform.'],
    ['Shallow step','berth-steps','Shallow steps',[2,3,3],'Connect the lower floor to the raised bunk passage.'],
    ['Floorboard','passage-boards','Passage floorboards',[2,2,3],'Run the lower floor from the desk side towards the berth.']
  ]],
  ['Sleeping berth','chamber/alcove.py#vault','Rebuilt',[
    ['West archivolt','west-arch','Nested west arches',[4,4,4],'Frame the sleeping berth through two receding sets of curved mouldings.'],
    ['West jamb','arch-columns','West arch jambs',[3,3,4],'Carry both vaults down to the floor on paired timber posts.'],
    ['Impost block','arch-bands','Impost and base blocks',[2,3,3],'Mark the spring and foot of each jamb with stepped blocks.']
  ]],
  ['Sleeping berth','chamber/alcove.py#vault','Added',[
    ['West soffit','arch-lining','Vault soffits',[3,3,4],'Show the depth between the near and far mouldings of each arch.'],
    ['Arch fastener','arch-fasteners','Archivolt studs',[2,3,3],'Fasten each arched facing at nineteen points.']
  ]],
  ['Sleeping berth','chamber/alcove.py#curtain','Rebuilt',[
    ['Gathered curtains','curtains','Gathered berth curtains',[3,4,4],'Open the cloth around the lantern and bed with full-width folds.'],
    ['Knotted tie|Loop of cord|Silk tassel','atelier-ties','Knotted curtain ties',[2,3,3],'Gather each side with three cord loops and a hanging tassel.'],
    ['Woven selvage','atelier-silk','Woven curtain borders',[2,3,3],'Trace the edges and inner stripes along each fold of the hanging panels.']
  ]],
  ['Sleeping berth','chamber/alcove.py#curtain','Added',[
    ['Festoon|Valance fringe','berth-valance','Fringed valance',[3,3,4],'Drape a folded swag with three cords above the curtain opening.']
  ]],
  ['Sleeping berth','chamber/alcove.py#berth','Rebuilt',[
    ['Berth|Bed rail','bunk','Sleeping berth and rails',[3,3,4],'Support the bedding on a timber frame with raised front rails.'],
    ['Bed post|Bed knop','atelier-bunk-legs','Turned bedposts',[2,3,3],'Lift the berth on four turned corner posts with rounded finials.'],
    ['Mattress','atelier-mattress','Mattress',[2,3,3],'Seat the linen above the timber frame.'],
    ['Linen pillows','pillow','Stacked linen pillows',[2,3,3],'Set two pillows at different angles against the back of the berth.'],
    ['Bed quilt','duvet','Linen quilt',[3,3,4],'Fold the cover down over the open end of the bed.'],
    ['Blanket ticking','atelier-blanket-seams','Quilt ticking',[2,3,3],'Carry three lines around the creases in the hanging quilt.']
  ]],
  ['Sleeping berth','chamber/alcove.py#berth','Added',[
    ['Bunk runner|Bed runner stitch','berth-runner','Stitched bed runner',[2,3,3],'Lay a narrow band across the quilt and follow its folds with two seams.']
  ]],
  ['Sleeping berth','chamber/alcove.py#lantern','Rebuilt',[
    ['Oil reservoir|Lantern wick|Lantern canopy','bedside-lantern','Suspended oil lantern',[3,3,4],'Light the bedside books from a wick between a turned oil bowl and hood.'],
    ['Bedside stile|Bedside shelves|Bedside edging','bedside-table','Bedside bookcase',[3,3,4],'Keep reading within reach on five shelves behind the hanging lantern.']
  ]],
  ['Sleeping berth','chamber/alcove.py#lantern','Added',[
    ['Lantern brass|Lantern mullion','lantern-cage','Lantern cage',[2,3,3],'Shield the wick with six brass uprights between rolled rims.'],
    ['Lantern chain|Lantern crook','lantern-hook','Lantern chain and hook',[2,3,3],'Hang the oil light from the crook on thirteen interlocking links.'],
    ['Bedside volumes|Book band','berth-books','Bedside books',[2,3,3],'Fill five short shelves with seven bound books each.'],
    ['West portrait|Miniature surround|Bedside star','berth-portraits','Framed star miniatures',[2,3,3],'Hang two gilt star pictures above the pillows.']
  ]],
  ['Library','chamber/library.py#cupboard','Rebuilt',[
    ['Carcase','lower-cabinet','Lower cabinet',[3,3,4],'Carry the bookcase and its projecting shelf on a deep plinth.'],
    ['Cupboard door|Door field|Panel bead','cabinet-panels','Fielded cupboard doors',[3,3,4],'Set three bevelled fields inside nested beaded frames.'],
    ['Bail pin|Bail pull|Bail rosette','cabinet-knobs','Brass bail pulls',[2,3,3],'Hang a ring from a rosette and pin on each door.']
  ]],
  ['Library','chamber/library.py#cupboard','Added',[
    ['Lower stile|Lower fluting|Base cap','lower-stiles','Fluted lower stiles',[2,3,3],'Frame the three cupboard bays with four capped uprights.'],
    ['Hinge|Hinge pin','cupboard-hinges','Cabinet hinges',[2,3,3],'Fit two strapped hinges and paired pins to each door.'],
    ['Kick panel|Kick moulding','kick-panels','Lower kick panels',[2,3,3],'Protect the base with moulded panels beneath the doors.'],
    ['Cabinet rail','cabinet-rails','Cabinet rails and ledge',[2,3,3],'Project a stepped writing ledge above a pair of lower rails.']
  ]],
  ['Library','chamber/library.py#structure','Rebuilt',[
    ['Library back','bookcase','Fitted walnut library',[4,4,4],'Close the back of the tall shelves and display recess.'],
    ['Pier|Reed|Gold reveal','shelf-stiles','Library piers and reeds',[3,3,4],'Divide the tall shelves from the shorter shelves below the globe.'],
    ['Quarter flute|Capital','shelf-flutes','Flutes and capitals',[2,3,3],'Give each pier three vertical flutes and stepped caps.'],
    ['Book shelf|Ogee|Gold line','shelves','Shelves and ogee edges',[3,3,4],'Support the bindings on shelves edged with a bright line.']
  ]],
  ['Library','chamber/library.py#structure','Added',[
    ['Dentil cornice|Dentil','library-cornice','Dentil cornice',[3,3,4],'Crown the library with six projecting mouldings and a row of 39 teeth.']
  ]],
  ['Library','chamber/library.py#volumes','Rebuilt',[
    ['Boards|Spine','upright-books','Upright bindings',[4,4,4],'Face the shelves with 54 individually sized books and convex spines.'],
    ['Raised cord','spine-bands','Raised spine cords',[3,3,4],'Wrap two raised cords around each curved spine.'],
    ['Morocco label','spine-labels','Morocco spine labels',[3,3,4],'Set contrasting leather labels on the wider volumes.'],
    ['Cover board|Page edges|Flat spine','stacked-folios','Flat shelf books',[3,3,4],'Stack two closed books beside the pull-out light.']
  ]],
  ['Library','chamber/library.py#volumes','Added',[
    ['Foil stamping','spine-stamping','Gilt spine stamping',[3,3,4],'Trace gilded bands, lettering strokes and star stamps over the bindings.'],
    ['Cross band|Bookplate|Gathered leaves','folio-tooling','Shelf book tooling and folds',[2,3,3],'Pick out the two horizontal bindings with spine bands, labels and exposed folds.']
  ]],
  ['Library','chamber/library.py#tellurium','Rebuilt',[
    ['Niche soffit|Back of the niche|Spandrel','display-niche','Barrel-topped display niche',[3,3,4],'Set a deep curved recess into the short side of the bookcase.'],
    ['Specimen ledge|Specimen ledge bead','niche-shelf','Specimen shelf',[2,3,3],'Carry the miniature globe and mineral cluster on a brass-edged ledge.'],
    ['Amber tellurium','tellurium','Amber globe',[3,4,4],'Repeat the shape of the large star glass in warm mottled amber.'],
    ['Meridian|Tellurium horizon|Tellurium equator','globe-frame','Globe circles',[3,3,4],'Show the tilt through the meridian, horizon and equatorial bands.'],
    ['Ebonised spindle|Turned fillet','globe-base','Ebonised globe stand',[2,3,3],'Raise the globe above a black spindle with four turned fillets.'],
    ['Cluster','crystals','Quartz cluster',[3,3,4],'Catch the niche light on six faceted specimens of varying height.']
  ]],
  ['Library','chamber/library.py#tellurium','Added',[
    ['Niche reed|Arched heading','niche-moulding','Niche reeds and heading',[2,3,3],'Echo the curve of the niche in its backing and three arched mouldings.'],
    ['Globe axle|Axle knob','globe-axis','Globe axle',[2,3,3],'Carry the small globe between two terminal knobs on an inclined shaft.'],
    ['Graticule','globe-grid','Globe graticule',[2,3,3],'Lay fine great circles around the amber sphere.']
  ]],
  ['Library','chamber/library.py#reading_light','Rebuilt',[
    ['Reservoir|Amber wick|Cowl','shelf-lantern','Shielded shelf light',[3,3,4],'Place a hooded amber light beside the flat books.']
  ]],
  ['Library','chamber/library.py#reading_light','Added',[
    ['Pull-out tray|Bracket|Desk light rim','shelf-tray','Pull-out reading shelf',[2,3,3],'Project the lamp beyond the bindings on a bracketed tray.'],
    ['Safety cage|Deck light bead|Lamp handle','shelf-cage','Shelf light cage and handle',[2,3,3],'Guard the wick with four posts and fit a ring handle above the cowl.'],
    ['Reflector','shelf-reflector','Shelf light reflector',[2,3,3],'Turn nine bright ribs around the back of the wick.']
  ]],
  ['Library','chamber/leaves.py#cachepot','Rebuilt',[
    ['Jardinière|Tray','planter','Cobalt planters and trays',[3,3,4],'Seat the ivy and sorrel in separate stepped pots on the library cornice.']
  ]],
  ['Library','chamber/leaves.py#cachepot','Added',[
    ['Cachepot gilding','planter-rings','Planter gilding',[2,3,3],'Trace four raised gold rings around each pot.'],
    ['Moss','planter-moss','Planter moss',[2,2,3],'Cover the base of each plant below the pot rim.']
  ]],
  ['Library','chamber/leaves.py#ivy','Rebuilt',[
    ['Climbing stems','ivy-vines','Trailing ivy stems',[3,3,4],'Spread 24 stems over and beyond the front of the cornice.'],
    ['Heartleaf','ivy-leaves','Heart-shaped ivy leaves',[4,4,4],'Turn individually folded leaves towards the window along the trailing stems.'],
    ['Midribs','atelier-ivy-ribs','Ivy midribs',[3,3,4],'Join each leaf to its node with a tapered central vein.'],
    ['Lemon edge','atelier-ivy-edges','Ivy margins',[2,3,3],'Pick out selected leaf edges with a pale stripe.']
  ]],
  ['Library','chamber/leaves.py#ivy','Added',[
    ['Branches from vein','ivy-veinlets','Branching leaf veins',[2,3,4],'Spread eight secondary veins from the rib of each leaf.']
  ]],
  ['Library','chamber/leaves.py#clover','Added',[
    ['Sorrel stalk','sorrel-stems','Sorrel stems',[2,3,3],'Spread nineteen stems from the smaller pot in an open fan.'],
    ['Sorrel','sorrel-leaves','Sorrel leaves',[3,3,4],'Set a cluster of three heart-shaped leaflets at each stem tip.']
  ]],
  ['Reader’s chair','chamber/reader.py#upholstery','Rebuilt',[
    ['Cushioned back|Back roll','armchair','Leather reading chair',[4,4,4],'Support a padded, gently leaning back above the seat.'],
    ['Turned foot|Gilt ferrule','chair-legs','Turned chair legs',[3,3,4],'Raise the apron on four turned legs with three gilt ferrules each.'],
    ['Seat rail|Carved apron|Skirt cord','seat-rail','Seat rail and apron',[3,3,4],'Layer a corded leather rail over the carved skirt.'],
    ['Seat cushion|Box cushion piping','seat-cushion','Piped seat cushion',[3,3,4],'Define the boxed edge of the seat with two lines of piping.'],
    ['Diamond tuck','chair-quilt','Diamond quilting',[4,4,4],'Pull the leather into a diamond pattern between the buttons.'],
    ['Button welt|Covered tack','chair-buttons','Upholstery buttons',[3,3,4],'Pin each hollow in the back with a covered tack and welt.'],
    ['Nailhead','back-tacks','Wing nailheads',[2,3,3],'Follow each curved wing with fourteen small brass heads.'],
    ['Armrest|Arm roll|Arm welting|Scroll','chair-arms','Rolled chair arms',[3,4,4],'Lead the leather forward from each wing to a padded scroll.'],
    ['Nail|Scroll stud|Stud','arm-tacks','Arm upholstery tacks',[3,3,4],'Secure the arm fronts with brass rows and circular stud patterns.']
  ]],
  ['Reader’s chair','chamber/reader.py#upholstery','Added',[
    ['Piped top|Carved crest','chair-crown','Arched crest',[2,3,3],'Edge the raised centre of the back with wood and piping.'],
    ['Rolled wing|Ear|Wing panel|Wing crest','chair-wings','Padded chair wings',[3,3,4],'Close the sides of the back with rolled wings and upholstered gussets.'],
    ['Wing piping|Wing edging','wing-trim','Wing piping and wood trim',[2,3,3],'Trace each wing from the lower gusset to its rounded top.'],
    ['Reeded arm front|Tooled leather front|Carved arm rail','arm-fronts','Tooled arm fronts',[3,3,4],'Frame the leather inserts between the wooden uprights.'],
    ['Carved scroll|Turned beading|Inner roll|Leather roundel','arm-scrolls','Carved scroll fronts',[3,3,4],'Finish each arm roll with turned rings around a leather roundel.']
  ]],
  ['Reader’s chair','chamber/reader.py#wrap','Rebuilt',[
    ['Woven indigo','chair-throw','Indigo travel shawl',[3,4,4],'Drape a folded length of cloth over the near arm and let the hem fall forward.'],
    ['Gold braid|Border|Knotted tassels','throw-trim','Shawl braid and fringe',[3,3,4],'Follow the folds with gilt borders and a fringe of twisted strands.'],
    ['North stars','throw-embroidery','Embroidered north stars',[3,3,4],'Stitch six eight-point stars across the shawl.']
  ]],
  ['Books in use','chamber/reader.py#table','Rebuilt',[
    ['Small table|Pedestal sleeve','side-table','Pedestal reading table',[3,3,4],'Support the stack of books on a turned walnut stem with a brass sleeve.'],
    ['Patera trim','side-tray','Table rim and pedestal bands',[2,3,3],'Trace the integral tray and pedestal with seven narrow rings.'],
    ['Cover board|Page edges|Flat spine','reading-pile','Books beside the chair',[3,3,4],'Stack four closed volumes at different angles within reach of the seat.']
  ]],
  ['Books in use','chamber/reader.py#table','Added',[
    ['Cross band|Bookplate|Gathered leaves','reading-pile-tooling','Reading pile bindings',[2,3,3],'Mark the spines and exposed fore edges of the four books on the pedestal.']
  ]],
  ['Sky','trial/sky.py#build','Relit',[
    ['Outer sky','sky-plane','Emissive sky backdrop',[4,4,4],'Shows the distant world through the vault and in reflections.']
  ]],
  ['Lighting','trial/build.py#camera','Base',[
    ['Reading desk','room-camera','Fixed desk camera',[5,4,4],'Keeps framing and scale constant across the mood study.']
  ]],
  ['Lighting','trial/lighting.py#build','Relit',[
    ['Day star','sun-key','Directional sun',[5,4,4],'Drives the main changes in shadow length and direction.'],
    ['Skylight','skylight','Broad skylight',[4,3,4],'Opens the blue side of the room.'],
    ['West window','west-window','West window light',[3,3,3],'Keeps the left face of the recorder visible.'],
    ['Linen return','linen-return','Warm linen bounce',[3,3,3],'Softens the front-facing shadows.'],
    ['Edge','edge-light','Warm edge light',[3,3,3],'Separates metal edges from the dark wall.'],
    ['Strip','strip-light','Glass strip reflection',[3,3,3],'Draws a tall reflection across the curved assembly.'],
    ['Vault','vault-light','Vault fill',[3,3,3],'Makes the arches and upper wall visible under low light.'],
    ['Desk sky','desk-sky','Desktop sky return',[3,3,3],'Brings cool highlights onto the working plane.'],
    ['East gallery','east-gallery','East gallery light',[4,3,4],'Casts changing light through the screened right side.'],
    ['Bedside','bedside-light','Sleeping nook light',[3,3,3],'Separates the bunk and curtain from the doorway.'],
    ['Books','shelf-light','Library light',[3,3,3],'Keeps the book spines readable behind the glass.'],
    ['Ring light','ring-light','Brass ring light',[3,3,3],'Lifts highlights on the instrument rings.'],
    ['Rim','rim-light','Right rim light',[3,3,4],'Separates the outer yoke and rings from the chair.'],
    ['Reading lamp','lamp-light','Reading lamp light',[5,4,4],'Separates the atlas illumination from the time of day.']
  ]],
  ['Lighting','chamber/shine.py#expose','Relit',[
    ['Pilot light','bedside-pilot','Berth wick light',[3,3,3],'Centre the warm point source inside the suspended oil lantern.'],
    ['Pilot light.001','shelf-pilot','Shelf wick light',[3,3,3],'Light the tray and bindings around the library lantern.'],
    ['Pilot light.002','niche-pilot','Niche pilot',[3,3,3],'Cast warm light across the amber globe and quartz cluster.'],
    ['Bunk lantern','atelier-sconce','Lantern spill',[3,3,4],'Spread the wick light over the quilt and nearby books.'],
    ['Light through the inner arch','arch-light','Inner arch light',[3,3,4],'Carry a warm strip through the deep opening to the berth.'],
    ['Shadow on the quilt','quilt-light','Quilt fill',[2,3,3],'Keep cool detail on the linen opposite the lantern.'],
    ['Lower edge','atelier-lower-edge','Press foot light',[2,3,3],'Outline the lower brass rim on the press.'],
    ['Reflection of the high sash','high-sash-reflection','High sash reflection',[3,3,4],'Draw a narrow window reflection along the upper instrument.'],
    ['Glancing light','atelier-glancing','Glancing desk light',[3,3,4],'Graze the brass and writing surface from behind the instrument.'],
    ['Cool return','atelier-blue-corner','Cool instrument return',[2,3,3],'Fill the shadow side of the press with a blue reflection.'],
    ['Horizon below the glass','glass-horizon','Low horizon reflection',[3,3,4],'Mark the lower edge of the glass with a warm horizontal strip.'],
    ['Winding stem','winding-light','Winding stem light',[2,3,3],'Catch the projecting brass work beside the spindle.'],
    ['Copper return','copper-light','Copper pipe light',[2,3,3],'Trace a warm edge along the pressure lines.'],
    ['Ivy against the light','atelier-leaf-rim','Ivy rim light',[3,3,4],'Separate the trailing ivy from the cupboard behind it.'],
    ['Leaf sheen','atelier-leaf-fill','Leaf sheen',[2,3,3],'Catch the folded upper faces of the leaves.'],
    ['Reading table','reading-table-light','Reading table light',[2,3,3],'Light the stack beside the armchair.'],
    ['Sky across the seat','atelier-chair-sky','Chair skylight',[3,3,4],'Return blue light across the cushion and padded back.'],
    ['Hide edge','atelier-chair-piping','Leather edge light',[2,3,3],'Trace the seam and the forward edge of the upholstery.'],
    ['Lamp return','atelier-lamp-return','Switched paper bounce',[4,3,4],'Return warm light from the pages only while the reading lamp is on.'],
    ['Light on the table rim','lamp-rim-light','Switched desk rim light',[3,3,4],'Catch the edge of the desk beneath the lit shade.'],
    ['Niche','atelier-niche','Niche fill',[3,3,4],'Light the specimens from inside the arched display.'],
    ['Spill from the west arch','passage-spill','West passage spill',[3,3,4],'Carry cool light into the passage between the arches.'],
    ['Day on the page','page-daylight','Page daylight',[3,3,4],'Keep the printed spread legible under the changing sky.'],
    ['Clasp and tacks','chair-fastener-light','Fastener glints',[2,3,3],'Catch the case clasp and chair tacks with a small warm source.'],
    ['Light on the tilt','globe-tilt-light','Globe tilt light',[2,3,3],'Lift the inclined globe and its outline above the darker shelf.'],
    ['Door panels','cupboard-light','Cabinet door light',[2,3,3],'Separate the raised fields and mouldings on the cupboard doors.'],
    ['Light from the planet','planet-light','Planet light',[4,3,4],'Cast broad cool directional light into the room after dark.'],
    ['Blue hour','blue-hour','Blue hour fill',[3,3,4],'Carry blue light onto the foreground as daylight falls.'],
    ['Planet veil','planet-veil','Planet reflection',[2,3,3],'Lay a narrow blue reflection across the instrument.'],
    ['Reflected sash','cool-sash','Cool sash reflection',[3,3,4],'Draw a tall cool window shape on the polished surfaces.'],
    ['Moon from the stern','stern-light','Rear moonlight',[3,3,4],'Wash the far west arch with light at night.'],
    ['Narrow leaf','leaf-slit','Narrow leaf light',[2,3,3],'Pick out individual hanging leaves against the dark case.'],
    ['Blue edge in glass','crystal-rim','Blue glass edge',[3,3,4],'Set a cool strip along the side of the crystal.'],
    ['Horizon against the armchair','atelier-chair-rim','Horizon behind the chair',[3,3,4],'Outline the chair with a rim that cools towards night.'],
    ['Reflected window','window-return','Window return on leather',[3,3,4],'Reflect the tall window along the side of the chair.'],
    ['Cascade','berth-cascade','Berth cascade',[3,3,4],'Carry warm overhead light down the west opening.']
  ]],
  ['Lighting','chamber/shine.py#shutters','Relit',[
    ['Eastern slats','atelier-east-sun','Eastern shutter light',[4,4,4],'Send low sunlight through the side louvres.'],
    ['Clerestory','high-sun','High window sun',[4,3,4],'Cast broad shadows through the roof shutters.'],
    ['Solar fan','fan-sun','Solar fan light',[4,3,4],'Project the slats of the distant fan towards the work surface.'],
    ['Sun on the bookcase','atelier-book-glint','Sun on the shelves',[3,3,4],'Restrict a warm beam to the bookcase and the books in use.'],
    ['Sun on table','table-sun','Sun on the writing surface',[4,3,4],'Cast strong bands through real obstructions onto the lacquer and its seams.'],
    ['Raking light','table-rake','Raking desk light',[3,3,4],'Catch the ridges of the varnish at a shallow angle.'],
    ['Edge of table','table-edge-light','Desk edge sunlight',[3,3,4],'Light the worn edge through the eastern shutters.'],
    ['West sun on the glass','glass-sun','Western reflection in the flint',[4,3,4],'Place the low sun in the polished facets when the disc lies beyond the sky plane.']
  ]]
];

// Exact Blender names or study:part references. One mesh keeps one owner
// even when several features are visible on its surface.
const shared={
  'atelier-weight-trim':[['star-glass:poise.moulding0','star-glass:poise.moulding1','star-glass:poise.moulding2','star-glass:poise.moulding3','star-glass:poise.rule0','star-glass:poise.rule1'],
    'These six rings belong to the packed counterweight.'],
  'atelier-weight-stem':[['star-glass:poise.shaft','star-glass:poise.collet0','star-glass:poise.collet1','star-glass:poise.end0','star-glass:poise.end1'],
    'The shaft belongs to the counterpoise arm. Both collets and their end rings belong to the weight.'],
  'atelier-bearing-cuts':[['star-glass:bearing.flutes','star-glass:bearing.rule'],
    'A single curve carries the flutes beside a turned rule. Both belong to the bearing.'],
  'atelier-fan-vault':[['Over the door'],
    'The door head now follows the curved opening and carries the infill in the same mesh.'],
  'strip-charts':[['Fine gold dust'],
    'The dotted paths and the scattered points belong to one gold print curve.'],
  'lamp-lining':[['reading-lamp:shade'],
    'The cream reflector occupies the inner material slot of the spun shade.'],
  'lamp-beads':[['reading-lamp:shade','reading-lamp:socket'],
    'The rolled beads are built into the profiles of the shade and socket.'],
  'atlas-edges':[['atlas:edges.left','atlas:edges.right','atlas:leaves.left','atlas:leaves.right'],
    'The cut edges share the four page blocks. Two additional meshes carry the visible paper fibres.'],
  'atlas-rules':[['atlas:sheet.left','atlas:sheet.right'],
    'The fine borders are printed directly on both sheets.'],
  'atlas-grid':[['atlas:sheet.left'],
    'The sidereal grid belongs to the underlying engraving on the verso.'],
  'atlas-triangulation':[['atlas:sheet.left'],
    'The raised linework follows the printed chart on the left sheet.'],
  'atlas-stars':[['atlas:sheet.left','The linked stars'],
    'The verso carries the original engraving. The larger symbols share the separate linework mesh.'],
  'atlas-stipple':[['atlas:sheet.left','atlas:sheet.right','The linked stars','Copperplate spiral'],
    'Fine points share the engraved sheets and both added fields of ink.'],
  'atlas-galaxy':[['atlas:sheet.right'],
    'The raised spiral lies over the printed diagram on the right sheet.'],
  'atlas-plate':[['atlas:sheet.right'],
    'The frame of the plate is printed on the recto.'],
  'atlas-notes':[['atlas:sheet.right'],
    'The fine type belongs to the printed right sheet.']
};

// The sky is one plane. Material and image passes add no native parts.
const effects=[
  ['Cobalt press','press-fired','Fired cobalt finish',[3,4,4],'Show pooling and fine losses where the blue glaze thins.','chamber/finish.py#fired',
    'The enamel shader varies cobalt, exposed metal and clear coat together on the press.',['Fired enamel']],
  ['Star glass','flint-laps','Coloured crown facets',[4,4,4],'Break the reflected window into pale blue, amber and silver flashes.','chamber/optic.py#jewel',
    'Six coloured lap materials and the front cover occupy the same cut shell.',['star-glass:globe.shell']],
  ['Star glass','flint-backing','Lapis backing',[4,3,4],'Give the two bright sights a dark ground that responds to daylight.','chamber/optic.py#reveal',
    'The reverse-painted backing uses a separate material slot on the same crystal.',['star-glass:globe.shell']],
  ['Writing table','desk-wax','Wax and worn stain',[3,4,4],'Break the sky reflection along the grain of the desk.','chamber/finish.py#wax',
    'The varnish shader varies stain, surface relief and coat roughness on the writing top.',['Walnut writing surface']],
  ['Writing table','atelier-slats','Sunlit stripes',[4,4,4],'Project broken bands of sunlight across the working plane.','chamber/shine.py#shutters',
    'Three directional lights are linked to the lacquer, its board seams and the marks along the grain.'],
  ['Atlas','atelier-spectrum','Spectrum on paper',[3,3,4],'Scatter a narrow arc of colour across the left leaf.','chamber/finish.py#atlas',
    'Five overlapping colour bands use the surface coordinates of the verso.',['atlas:sheet.left']],
  ['Atlas','atelier-underprint','Indigo underprint',[3,4,4],'Soften the field around the linked stars and deepen the spiral.','chamber/atlas.py#wash',
    'The page materials carry the diluted first impression and the blue wash below the two ink meshes.',['atlas:sheet.left','atlas:sheet.right']],
  ['Atlas','atlas-whorl','Spiral wash',[3,3,4],'Echo the copperplate with a second broken spiral of blue.','chamber/atlas.py#whorl',
    'The recto shader twists two bands of pigment along the coordinates of the printed leaf.',['atlas:sheet.right']],
  ['Sky','sky-gradient','Sky and horizon',[4,3,4],'Shift the upper sky and horizon from night to daylight.','trial/air.py#strip',
    'A height gradient and a warm horizon band blend with the changing daylight.',['Outer sky']],
  ['Sky','stellar-dust','Nebular dust band',[2,3,3],'Break the dark sky into faintly luminous regions.','trial/air.py#strip',
    'Layered noise bends the diagonal nebula above the planet.',['Outer sky']],
  ['Sky','star-field','Distant star field',[3,3,4],'Give the night sky a scatter of fine lights.','trial/sky.py#stars',
    'A generated star field joins the sky before the atmosphere and planet are drawn.',['Outer sky']],
  ['Sky','planet','Ringed planet',[4,4,4],'Balance the glass at the desk with a larger sphere beyond the window.','trial/air.py#strip',
    'A projected disc with a lit limb and a shaded side occupies the sky plane.',['Outer sky']],
  ['Sky','planet-belts','Planetary cloud belts',[3,3,4],'Give the planet a turbulent banded surface.','trial/air.py#strip',
    'The belts follow the projected curvature of the disc.',['Outer sky']],
  ['Sky','planet-rings','Inclined rings',[4,4,4],'Lead the eye diagonally across the window.','trial/air.py#strip',
    'The far arc passes behind the disc and the near arc crosses the visible face.',['Outer sky']],
  ['Sky','atelier-storms','Planetary storms',[3,3,4],'Turn the cloud belts around elliptical storms.','trial/air.py#strip',
    'Four local vortices distort the coordinates used to draw the bands.',['Outer sky']],
  ['Sky','high-cloud','Cirrus',[3,3,4],'Break up the low sunlight above the horizon.','chamber/horizon.py#strip',
    'A raked layer of wind streaks crosses the upper cloud field at low sun.',['Outer sky']],
  ['Sky','cloud-banks','Cumulus banks',[4,3,4],'Frame the ridge at different depths beneath the planet.','trial/air.py#strip',
    'Layered billows overlap the distant panorama.',['Outer sky']],
  ['Sky','ridge','Distant ridge',[3,3,4],'Carry the hilltop observatory above the clouds.','chamber/horizon.py#ridge',
    'Serrated ridges, snow edges and haze share the sky image.',['Outer sky']],
  ['Sky','distant-observatory','Hilltop observatory',[3,3,4],'Show another inhabited place on the summit.','chamber/horizon.py#ridge',
    'Eight small towers with ribbed domes and lit windows appear along the ridge.',['Outer sky']],
  ['Sky','sun-disc','Solar disc and halo',[4,3,4],'Locate the daylight source beyond the window.','trial/air.py#strip',
    'The disc is drawn when the light rig supplies a position on the sky plane.',['Outer sky']],
  ['Sky','atelier-solar-rays','Solar rays',[3,3,4],'Extend the glare beyond the edge of the disc.','chamber/horizon.py#strip',
    'Radial slivers overlay the existing solar halo in raking light.',['Outer sky']],
  ['Lighting','world-light','Exterior ambient field',[4,3,4],'Fill unlit surfaces with the changing exterior colour.','trial/lighting.py#build',
    'The world shader sets the ambient colour and strength from the sky rig.'],
  ['Lighting','optical-bloom','Highlight bloom',[3,3,4],'Soften the brightest reflections and emissive points.','chamber/shine.py#expose',
    'The compositor sets glare strength, threshold and size for this room.'],
  ['Lighting','joinery-shade','Joinery occlusion',[4,4,4],'Seat the small fittings against the surfaces they touch.','chamber/shelter.py#mask',
    'The Joinery pass samples nearby geometry within 19 mm of eligible shaded surfaces.'],
  ['Lighting','recess-shade','Recess occlusion',[4,4,4],'Keep depth in recesses beneath the furniture and fittings.','chamber/shelter.py#mask',
    'The Recess pass samples obstructions out to 264 mm before bloom and colour conversion.'],
  ['Surface finish','turned-metal','Turned metal grain',[3,4,4],'Distinguish spun fittings from the long copper tubes.','chamber/finish.py#machined',
    'Brass, gold, bronze, copper and olive metal shaders mix circular and lengthwise striations.'],
  ['Surface finish','hatching','Dry surface hatching',[3,3,4],'Break up the grain on wood, leather and the walls.','chamber/finish.py#paint',
    'Small differences in material colour and relief follow a slanted hatch pattern.'],
  ['Surface finish','air-veil','Distant colour veil',[3,3,4],'Cool the passage behind the desk.','chamber/finish.py#paint',
    'The camera sees a distance tint on selected materials without adding diffuse light.'],
  ['Surface finish','gouache','Gouache strokes',[4,4,4],'Carry brush marks around the surfaces of the room.','chamber/gouache.cjs#render',
    'Four stroke passes use rendered depth and normals before the final layer of finer marks.'],
  ['Surface finish','print-grain','Print grain and highlights',[3,3,4],'Preserve fine marks and the centre of the solar disc in the final print.','chamber/gouache.cjs#finish',
    'The finishing pass blends the source back into the brushwork and adds fine grain.']
];

// Keep the missing original roles addressable, with no ratings or carriers.
const absent=[
  ['Cobalt press','strip-ticks','Chart margin ticks','Mark the advance of the paper along the tape edges.',
    'The packed tape has continuous edge curves and dotted paths. The original two rows of margin ticks are absent.'],
  ['Observatory','wall-rails','Rear wall rails','Carry the horizontal brass lines across the rear wall.',
    'The rear wall has pilasters and vertical incisions. The original four horizontal wires are absent.']
];
module.exports={groups,shared,effects,absent};
