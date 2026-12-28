/* Shared by the offline research reader and concept detail queries.
 * Each comparison is tied to one bench exposure pair in library.js. */
((data) => {
  if (typeof module === 'object' && module.exports) module.exports = data;
  else globalThis.BenchGuide = data;
})({
  "sections": {
    "air": {
      "title": "Air & weather",
      "file": "AIR.md",
      "note": "Follow a ray through air, compare six kinds of suspended matter and see which tricks the room already uses."
    },
    "medium": {
      "title": "Glass & liquids",
      "file": "TRANSMISSION.md",
      "note": "Find the coefficients, check the units and separate surfaces, long paths, suspended particles and focusing."
    },
    "light": {
      "title": "Light & colour",
      "file": "EMISSION.md",
      "note": "Trace the energy, separate a glowing surface from a reflection and choose a control for the next experiment."
    }
  },
  "studies": {
    "extinction": {
      "section": "air",
      "kind": "Controlled render",
      "title": "Where did the beam go?",
      "summary": "Equal losses in the direct beam can leave very different pictures.",
      "change": "Replace a pure absorber with a pure scatterer. Both remove light from the original ray at 0.85 m⁻¹.",
      "held": "An open sight, a 0.6 m path and a 1.2 m path. The same side lights illuminate both cells.",
      "result": "The absorbing cells darken the chart. The scattering cells also gather stray light. The black surround gives it away.",
      "limit": "The direct fractions come from the extinction law. The camera records the total arriving light. A simple subtraction cannot recover every path through the scatterer.",
      "next": "Double the length and halve the coefficient. Keep optical depth fixed. Shield one side of the cell and meter the dark ring again.",
      "links": [
        "airlight",
        "absorption",
        "water"
      ],
      "refs": [
        "processes",
        "beer",
        "transfer",
        "volume"
      ],
      "watch": "Compare the black ring around the middle disc.",
      "focus": [
        0.5,
        0.5
      ],
      "extra": [
        [
          "open",
          "Open paths"
        ]
      ],
      "field": "air",
      "cases": [
        "air",
        "water",
        "dust"
      ]
    },
    "airlight": {
      "section": "air",
      "kind": "Controlled render",
      "title": "When the far marker fades",
      "summary": "Mist can brighten the dark face of a marker while hiding its shape.",
      "change": "Fill the space between the three sightings with a uniform scattering medium at 0.78 m⁻¹.",
      "held": "The three targets emit the same black and white levels. The slotted wall, sun, viewing position and exposure stay fixed.",
      "result": "The black field lifts with distance. On the far marker the star loses contrast even though it still emits the same amount of light.",
      "limit": "This short, dense tabletop model illustrates relative contrast. Its coefficient does not stand for a meteorological visibility range.",
      "next": "Move the mist into the last third of the space. Preserve the far marker’s integrated optical depth and see which near details return.",
      "links": [
        "phase",
        "extinction",
        "dust"
      ],
      "refs": [
        "transfer",
        "wmo",
        "haze"
      ],
      "watch": "Read the black faces from left to right.",
      "focus": [
        0.798,
        0.38
      ],
      "extra": [
        [
          "forward",
          "Forward scattering"
        ]
      ],
      "field": "air",
      "cases": [
        "air",
        "sky"
      ]
    },
    "phase": {
      "section": "air",
      "kind": "Controlled render",
      "title": "The direction of the haze",
      "summary": "The same amount of mist can reveal a different pattern of sunlight.",
      "change": "Increase the mean scattering cosine g from 0 to 0.66 in a Henyey–Greenstein phase function.",
      "held": "The mist stays at 0.78 m⁻¹. Sunlight enters through the same physical slots from the same direction.",
      "result": "The broad veil gives way to bands of light. Watch the narrow dark lane just to the right of the last marker.",
      "limit": "Changing the direction distribution also changes the contribution of the side lights. This single value of g describes a model, not a measured droplet population.",
      "next": "Move just the source behind, beside and in front of the same volume. Repeat with a droplet phase function and a stated particle diameter.",
      "links": [
        "airlight",
        "clouds",
        "dust"
      ],
      "refs": [
        "phase",
        "scatter",
        "mie"
      ],
      "watch": "Follow a bright lane from the top of the frame.",
      "focus": [
        0.812,
        0.32
      ],
      "extra": [
        [
          "dry",
          "Clear reference"
        ]
      ],
      "field": "air",
      "cases": [
        "air",
        "dust",
        "sky"
      ]
    },
    "dust": {
      "section": "air",
      "kind": "Controlled render",
      "title": "A veil and a handful of specks",
      "summary": "Individual flecks need a different test from the haze between them.",
      "change": "Add a fixed arrangement of small translucent flakes. No flake emits light.",
      "held": "Keep the underlying mist, its direction response, the three markers and the slot lighting. Repeat the pair with a different sampling seed.",
      "result": "A few flakes catch the light in front of the dark fields. Their positions persist when the sampling noise changes.",
      "limit": "These large flakes stand in for visible motes. They do not predict the colour, concentration or movement of airborne mineral dust.",
      "next": "Close one slot with the flakes fixed. Then compare a dry dust phase function to the present background haze at equal direct loss.",
      "links": [
        "phase",
        "airlight",
        "extinction"
      ],
      "refs": [
        "dust",
        "aerosol",
        "haze"
      ],
      "watch": "Find a fleck in a shaded lane and compare it with clear air.",
      "focus": [
        0.56,
        0.65
      ],
      "extra": [
        [
          "dry",
          "Clear reference"
        ]
      ],
      "field": "dust",
      "cases": [
        "dust",
        "locker"
      ]
    },
    "condensation": {
      "section": "air",
      "kind": "Sculpted volume",
      "title": "A curl above the cup",
      "summary": "A gap above the liquid separates the hot surface from the visible plume.",
      "change": "Add a small, winding field of scattering droplets. Its density fades with height. There is no glow in the volume.",
      "held": "Keep the cup, dark liquid surface, rear light, enamel ribs and exposure in place.",
      "result": "The nominally white droplets pick up warm light. A strip behind the curl becomes less distinct, while the rim stays sharp.",
      "limit": "The visible part represents condensed water. The gas is invisible here. The density field is drawn in three dimensions and has no heat or fluid dynamics.",
      "next": "Keep the droplet field and change just the backlight. Try a bright backdrop, then isolate condensation on a cold window as a surface study.",
      "links": [
        "airlight",
        "clouds",
        "water"
      ],
      "refs": [
        "cup",
        "steam",
        "scatter"
      ],
      "watch": "Follow the first visible curl above the lip.",
      "focus": [
        0.52,
        0.47
      ],
      "field": "air",
      "cases": [
        "air",
        "glass"
      ]
    },
    "clouds": {
      "section": "air",
      "kind": "Scattering limits",
      "title": "Inside a small cloud",
      "summary": "Light that scatters again can reach the shaded core of a cloud.",
      "change": "Raise the Cycles volume bounce limit from one to eight. Only the allowed number of scattering events changes.",
      "held": "One sculpted density field, the same broken lower edge, warm and cool sources and a fixed phase parameter of 0.58.",
      "result": "More paths reach the underside of the bank. The core fills in and the bright edge stands out less.",
      "limit": "Eight is a test ceiling. Neither pass establishes convergence or the optical properties of a full-size cloud. There is no weather simulation.",
      "next": "Compare eight, sixteen and thirty-two events at two seeds. Once the core change falls within repeat noise, move the camera sideways to check parallax.",
      "links": [
        "phase",
        "condensation",
        "airlight"
      ],
      "refs": [
        "cloud",
        "paths",
        "transfer"
      ],
      "watch": "Watch the shadow under the tallest lobe.",
      "focus": [
        0.506,
        0.515
      ],
      "field": "sky",
      "cases": [
        "sky",
        "air"
      ]
    },
    "absorption": {
      "section": "medium",
      "kind": "Measured inputs",
      "title": "Why a glass edge turns green",
      "summary": "A weak tint becomes much easier to see along a long path.",
      "change": "Swap the bulk coefficients of two window glasses. The first chart is open. The next two sit behind 6 mm and 60 mm of material.",
      "held": "White emitting targets, a straight view and no surface reflection. The three RGB channels stand in for 650, 550 and 450 nm.",
      "result": "The red patch loses much more of its signal in the long standard sample. More red survives the low-iron sample at the same length.",
      "limit": "Rubin measured particular samples. Three wavelength samples illustrate channel loss. Predicting an actual colour also needs a source spectrum and colour matching functions.",
      "next": "Repeat the two paths with a measured filter such as BG39 and several more wavelengths. Add the front and back faces only after checking the internal fractions.",
      "links": [
        "transmission",
        "frost",
        "water"
      ],
      "refs": [
        "rubin",
        "plate",
        "beer",
        "filter"
      ],
      "watch": "Compare the red squares under the rightmost star.",
      "focus": [
        0.804,
        0.533
      ],
      "extra": [
        [
          "open",
          "Open paths"
        ],
        [
          "opal",
          "Globe recipe · 5 / 20 mm"
        ]
      ],
      "field": "glass",
      "cases": [
        "glass",
        "fluids",
        "water"
      ]
    },
    "transmission": {
      "section": "medium",
      "kind": "Measured indices",
      "title": "The view through a tilted plate",
      "summary": "A clear plate can shift the chart and reflect light even with no bulk tint.",
      "change": "Use the d-line indices of two glasses, 1.51680 for N-BK7 and 1.78472 for N-SF11.",
      "held": "The left chart stays open. Two white, polished 24 mm plates sit in air at 0° and 39°. Absorption is zero.",
      "result": "With the higher index, the middle chart dims and the right disc moves further sideways. The two faces of the angled plate remain parallel.",
      "limit": "Each index is a single value at 587.6 nm applied to all three channels. These plates isolate the index. They omit dispersion, coatings and the actual bulk tint.",
      "next": "Add a measured anti-reflection film on one face only. Compare the reflected and transmitted light separately, then repeat at a second angle.",
      "links": [
        "frost",
        "absorption",
        "water"
      ],
      "refs": [
        "snell",
        "crown",
        "flint",
        "film"
      ],
      "watch": "Use the fixed rim to judge the shift of the right disc.",
      "focus": [
        0.818,
        0.5
      ],
      "extra": [
        [
          "open",
          "Open paths"
        ]
      ],
      "field": "glass",
      "cases": [
        "glass",
        "fluids",
        "shallows"
      ]
    },
    "frost": {
      "section": "medium",
      "kind": "Controlled render",
      "title": "When the rules run together",
      "summary": "A rough surface can erase detail without absorbing any more light.",
      "change": "Raise the roughness of both transmitting faces from 0 to 0.33 on the same pair of plates.",
      "held": "The refractive index is 1.51680. The chart, gap, tilt, surrounding lights and zero bulk absorption are fixed.",
      "result": "The thin lines almost disappear. The large white centre and the red, green and blue marks remain visible as soft patches.",
      "limit": "The rule contrast measures image detail. It does not measure total transmitted energy, and this roughness is a shader setting rather than a grit number.",
      "next": "Move just the chart closer to the pane. Compare a ground face with a smooth plate full of small inclusions at the same contrast.",
      "links": [
        "transmission",
        "absorption",
        "extinction"
      ],
      "refs": [
        "diffuser",
        "snell",
        "plate"
      ],
      "watch": "Inspect the white strokes beside the middle disc.",
      "focus": [
        0.501,
        0.5
      ],
      "extra": [
        [
          "open",
          "Open paths"
        ]
      ],
      "field": "fluids",
      "cases": [
        "fluids",
        "glass"
      ]
    },
    "water": {
      "section": "medium",
      "kind": "Measured inputs",
      "title": "How far does red travel?",
      "summary": "The path through pure water matters even without suspended sediment.",
      "change": "Enable the absorption measured by Pope and Fry. Compare the open chart with 1 m and 10 m of pure water.",
      "held": "The targets are identical. There is no surface, particulate scattering, ripple or focused light. The three channels sample 650, 550 and 450 nm.",
      "result": "At 10 m, very little of the red sample remains. Most of the blue still reaches the viewer. The visible white centre turns blue-green.",
      "limit": "These are internal fractions over path length at 22 °C. A viewing path can be much longer than the depth below the surface. The colour is illustrative.",
      "next": "Add suspended particles before adding surface waves. Match the direct loss of a dyed sample and a turbid one, then compare their side views. Repeat the boundary test with a second liquid.",
      "links": [
        "extinction",
        "absorption",
        "transmission"
      ],
      "refs": [
        "water",
        "waterindex",
        "turbidity",
        "caustics",
        "waves"
      ],
      "watch": "Read the bottom colour strip through the long path.",
      "focus": [
        0.805,
        0.536
      ],
      "field": "water",
      "cases": [
        "water",
        "fluids",
        "shallows"
      ]
    },
    "emission": {
      "section": "light",
      "kind": "Controlled render",
      "title": "Does the star light the paper?",
      "summary": "The shadow beside a brass fin gives the answer.",
      "change": "Switch on the emitting surface of one opal bead. It sits just in front of an uncoated paper dial.",
      "held": "The room lights, material reflectance, fin, dial and exposure stay fixed. There is no point light hidden inside the bead.",
      "result": "The paper picks up blue light. The narrow shadow on its right gets much less of it. A bright pixel at the centre alone could not show that.",
      "limit": "This tests an invented light source in open air. It does not establish how much light reaches a clip inside the globe, or what powers a real star marking.",
      "next": "Place a clear cover between bead and dial. Repeat with the globe’s actual coating, then disable one bead in the room and compare the neighbouring clip.",
      "links": [
        "bloom",
        "fluorescence",
        "afterglow"
      ],
      "refs": [
        "emission",
        "area",
        "channels"
      ],
      "watch": "Look just to the right of the vertical brass fin.",
      "focus": [
        0.576,
        0.5
      ],
      "extra": [
        [
          "beacon-halo",
          "With bloom"
        ]
      ],
      "field": "signal",
      "cases": [
        "signal",
        "fluids"
      ]
    },
    "bloom": {
      "section": "light",
      "kind": "One exposure",
      "title": "A halo on the print",
      "summary": "A wider glow can come entirely from the way a picture is processed.",
      "change": "Process one copy with Blender Bloom. Its threshold is 1.65, size 0.51 and strength 0.32.",
      "held": "The two outputs share one Cycles render and one denoised input. No camera, shader or light is re-evaluated.",
      "result": "The white point spreads across the compass. Some thin lines lose contrast. The input to the compositor still contains the very same shadow.",
      "limit": "This tests an image filter. It cannot infer scattering in air, a lens prescription or a change of exposure. The ring numbers below use display codes.",
      "next": "Remove bloom. Add a small physical scattering volume between the viewer and the bead. Compare which side of a foreground screen each glow can reach.",
      "links": [
        "emission",
        "airlight",
        "phase"
      ],
      "refs": [
        "halo",
        "area",
        "processes"
      ],
      "watch": "Inspect the star tips and the gold collar around the bead.",
      "focus": [
        0.477,
        0.5
      ],
      "extra": [
        [
          "unlit",
          "Source off"
        ]
      ],
      "field": "signal",
      "cases": [
        "signal"
      ]
    },
    "fluorescence": {
      "section": "light",
      "kind": "Illustrative RGB response",
      "title": "Which mark answers the blue light?",
      "summary": "An ordinary reflection, a prompt response and a persistent mark share one dial.",
      "change": "Keep the blue lamp on. Enable a green response on the upper halves of the centre and right stars only.",
      "held": "The left star always reflects normally. A physical mask shields the lower halves from the blue source. A weak viewing light stays on.",
      "result": "The left tip reflects blue. Two tips add green. Switch off the blue source in the time sequence and only the right tip continues to emit.",
      "limit": "The blue illumination and reflected spill are rendered. The additional emission is explicitly keyed to the exposed mask. Cycles does not calculate a fluorescence spectrum or quantum yield here.",
      "next": "Replace the response with measured excitation and emission data. Keep one uncoated sample and repeat under a different lamp before applying the idea to the globe.",
      "links": [
        "afterglow",
        "emission",
        "bloom"
      ],
      "refs": [
        "prompt",
        "daylight",
        "channels",
        "spectral"
      ],
      "watch": "Compare the top and bottom points of the left and middle stars.",
      "focus": [
        0.49,
        0.5
      ],
      "extra": [
        [
          "rest",
          "Before"
        ],
        [
          "release",
          "Just off"
        ],
        [
          "later",
          "12 s later"
        ]
      ],
      "field": "signal",
      "cases": [
        "signal",
        "glass"
      ]
    },
    "afterglow": {
      "section": "light",
      "kind": "Illustrative RGB response",
      "title": "What survives switch-off?",
      "summary": "Remove the exciting light and watch the charged part of the last star.",
      "change": "Advance the response clock by 12 seconds. The right tip starts at 2.4 units and halves every 4 seconds.",
      "held": "The blue lamp is off in both frames. The left star, the centre star and all lower halves have zero added emission.",
      "result": "Only the exposed part of the last star retains an added source. After three half-lives its prescribed strength is one eighth of the starting value.",
      "limit": "This decay is an illustration. Real pigments can fade on several timescales. A visible delay alone does not establish molecular phosphorescence.",
      "next": "Measure several time points after a known charging interval. Compare a single exponential with a slower tail and test a second charging duration.",
      "links": [
        "fluorescence",
        "emission",
        "bloom"
      ],
      "refs": [
        "persistence",
        "phosphor",
        "traps"
      ],
      "watch": "Watch the upper point on the right, with the centre as a control.",
      "focus": [
        0.595,
        0.5
      ],
      "extra": [
        [
          "rest",
          "Before"
        ],
        [
          "blue",
          "Reflection"
        ],
        [
          "excited",
          "Excited"
        ]
      ],
      "field": "signal",
      "cases": [
        "signal"
      ]
    }
  },
  "future": [
    {
      "name": "Clean air and sky colour",
      "via": "airlight",
      "question": "How much colour comes from molecules alone?",
      "trial": "Use one sun and a long, aerosol-free path. Compare blue and red at two view angles before adding a measured aerosol.",
      "refs": [
        "gas",
        "processes"
      ]
    },
    {
      "name": "A cold window",
      "via": "condensation",
      "question": "Is the softness in the air or on the surface?",
      "trial": "Move a fixed droplet layer onto a pane. Slide the viewpoint past it and watch the distant grid through one bead.",
      "refs": [
        "dew",
        "snell"
      ]
    },
    {
      "name": "Beams above low mist",
      "via": "extinction",
      "question": "When does a beam become easier to see than its source?",
      "trial": "Keep the two light towers at fixed bearings. Add a raised fog bank between them. Measure each pupil, the adjacent unlit sky and a section of the beam as density rises.",
      "refs": [
        "wmo",
        "processes",
        "phase"
      ],
      "application": "air"
    },
    {
      "name": "Dust in a sunlit slot",
      "via": "dust",
      "question": "Which marks belong to individual fibres?",
      "trial": "Keep the cotton fibres in one place. Run a second seed with the shutter open and closed. Change the shape of the beam before trying a measured mineral aerosol in place of the haze.",
      "refs": [
        "dust",
        "aerosol"
      ],
      "application": "locker"
    },
    {
      "name": "Droplet size",
      "via": "phase",
      "question": "Can a single phase parameter describe a narrow aureole?",
      "trial": "Keep beam extinction fixed. Compare two particle radii with a droplet model and sample the angular profile close to the source.",
      "refs": [
        "mie",
        "scatter"
      ]
    },
    {
      "name": "Coatings and filters",
      "via": "transmission",
      "question": "Does the reflection change with viewing angle or path length?",
      "trial": "Use one polished plate. Compare a film on one face with a coloured filter in the bulk. Measure a reflected white source and a transmitted one.",
      "refs": [
        "film",
        "filter"
      ],
      "application": "glass"
    },
    {
      "name": "Water with suspended matter",
      "via": "water",
      "question": "Can the same beam loss hide two different water samples?",
      "trial": "Match a scattering suspension to a dyed tank along the beam. Add a side view and a dark target. Record the collection angle.",
      "refs": [
        "turbidity",
        "transfer"
      ],
      "application": "water"
    },
    {
      "name": "Caustics",
      "via": "water",
      "question": "Did the dark patch lose energy or did the surface focus it elsewhere?",
      "trial": "Replace a flat boundary with a single frozen wave over a diffuse floor. Start with a clear, lossless medium. Integrate the bright and dark bands together.",
      "refs": [
        "caustics",
        "snell",
        "waves"
      ],
      "application": "shallows"
    },
    {
      "name": "Glass immersed in glycerol",
      "via": "water",
      "question": "When does the submerged part of a rod almost disappear?",
      "trial": "Compare water and glycerol around a single polished rod. Inspect the free surface and the submerged join separately. Keep the meniscus fixed.",
      "refs": [
        "waterindex",
        "glycerol",
        "crown"
      ]
    },
    {
      "name": "Real fluorescent ink",
      "via": "fluorescence",
      "question": "Will the same paint respond to a different lamp?",
      "trial": "Use a measured excitation–emission matrix with two lamp spectra. Check the reflected component against an uncoated sample and transform the result for a standard observer.",
      "refs": [
        "spectral",
        "spectrum"
      ]
    },
    {
      "name": "A filament and a diode",
      "via": "emission",
      "question": "Can two lights match on white paper but look different on the ink?",
      "trial": "First match the brightness on white paper. Then compare a heated filament and a phosphor-converted LED on the same fluorescent sample using measured spectra.",
      "refs": [
        "thermal",
        "led",
        "daylight"
      ]
    }
  ],
  "references": {
    "processes": {
      "title": "PBRT · Volume scattering processes",
      "note": "Absorption, out-scattering, in-scattering and emission.",
      "url": "https://www.pbr-book.org/4ed/Volume_Scattering/Volume_Scattering_Processes"
    },
    "transfer": {
      "title": "PBRT · The equation of transfer",
      "note": "What survives along the ray and what enters it along the way.",
      "url": "https://www.pbr-book.org/4ed/Light_Transport_II_Volume_Rendering/The_Equation_of_Transfer"
    },
    "beer": {
      "title": "PBRT · Transmittance",
      "note": "Optical depth and exponential attenuation in a uniform medium.",
      "url": "https://www.pbr-book.org/4ed/Volume_Scattering/Transmittance"
    },
    "phase": {
      "title": "PBRT · Phase functions",
      "note": "Mean scattering cosine and the sign convention for forward scattering.",
      "url": "https://www.pbr-book.org/4ed/Volume_Scattering/Phase_Functions"
    },
    "wmo": {
      "title": "World Meteorological Organization · Fog and mist",
      "note": "Suspended water droplets and the meteorological meaning of visibility.",
      "url": "https://cloudatlas.wmo.int/en/fog-compared-with-mist.html"
    },
    "haze": {
      "title": "International Cloud Atlas · Haze",
      "note": "Small dry particles and the loss of distant contrast.",
      "url": "https://cloudatlas.wmo.int/en/haze.html"
    },
    "dust": {
      "title": "Atmospheric Chemistry and Physics · Saharan dust",
      "note": "Measurements of the angular distribution of scattered light.",
      "url": "https://acp.copernicus.org/articles/18/17735/2018/"
    },
    "aerosol": {
      "title": "Atmospheric Chemistry and Physics · Dust composition",
      "note": "Absorption and its dependence on the source material.",
      "url": "https://acp.copernicus.org/articles/19/15503/2019/"
    },
    "cloud": {
      "title": "International Cloud Atlas · Clouds",
      "note": "What makes a cloud visible and what can occupy it.",
      "url": "https://cloudatlas.wmo.int/en/definition-of-a-cloud.html"
    },
    "paths": {
      "title": "Kallweit et al. · Deep Scattering",
      "note": "Why light takes many paths inside clouds and why evaluating it is expensive.",
      "url": "https://la.disneyresearch.com/publication/deep-scattering/"
    },
    "mie": {
      "title": "NVIDIA Research · Approximate Mie scattering",
      "note": "A way to move from one angular parameter to size-dependent droplet scattering.",
      "url": "https://research.nvidia.com/labs/rtr/approximate-mie/"
    },
    "cup": {
      "title": "University of Kentucky · A cup of hot water",
      "note": "A small-scale demonstration of visible condensation.",
      "url": "https://www.pa.uky.edu/sciworks/courses/heat/fog.htm"
    },
    "steam": {
      "title": "International Cloud Atlas · Evaporation fog",
      "note": "Water vapour entering cooler air and condensing into droplets.",
      "url": "https://cloudatlas.wmo.int/en/evaporation-fog.html"
    },
    "volume": {
      "title": "Blender · Volume Coefficients",
      "note": "Independent scattering, absorption and emission coefficients in Cycles.",
      "url": "https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/volume_coefficients.html"
    },
    "scatter": {
      "title": "Blender · Volume Scatter",
      "note": "Phase options and anisotropy in Blender 5.2.",
      "url": "https://docs.blender.org/manual/en/5.2/render/shader_nodes/shader/volume_scatter.html"
    },
    "snell": {
      "title": "PBRT · Reflection and transmission",
      "note": "Snell’s law, critical angles and Fresnel reflectance at a smooth boundary.",
      "url": "https://pbr-book.org/4ed/Reflection_Models/Specular_Reflection_and_Transmission"
    },
    "plate": {
      "title": "SCHOTT · TIE-35",
      "note": "Internal transmission, reflection at the faces and external transmittance.",
      "url": "https://media.schott.com/api/public/content/110b56518128431b9f3134627d7f4c4e?download=true&v=7661a42a#page=2"
    },
    "crown": {
      "title": "SCHOTT · N-BK7",
      "note": "Refractive index at the d line, 587.6 nm.",
      "url": "https://us.shop.schott.com/advanced-optics/en/Optical-Glass/SCHOTT-N-BK7/c/glass-SCHOTT%20N-BK7%C2%AE"
    },
    "flint": {
      "title": "SCHOTT · N-SF11",
      "note": "The corresponding index for a dense flint glass.",
      "url": "https://us.shop.schott.com/advanced-optics/en/Optical-Glass/N-SF11/c/glass-N-SF11"
    },
    "rubin": {
      "title": "M. Rubin · Window glasses, Table 2",
      "note": "Optical constants of clear and low-iron samples at 0.45, 0.55 and 0.65 µm.",
      "url": "https://eta-publications.lbl.gov/sites/default/files/13572.pdf#page=14"
    },
    "diffuser": {
      "title": "Edmund Optics · Selecting a diffuser",
      "note": "Ground surfaces redistribute light. Diffusion angle and throughput describe different properties.",
      "url": "https://www.edmundoptics.com/knowledge-center/application-notes/optics/diffuser-selection-guide/"
    },
    "filter": {
      "title": "SCHOTT · BG39 filter glass",
      "note": "A measured spectral filter for a later comparison.",
      "url": "https://us.shop.schott.com/advanced-optics/en/Matt-Filter-Plates/BG39/c/glass-BG39"
    },
    "film": {
      "title": "Edmund Optics · Anti-reflection coatings",
      "note": "Interference, thickness and wavelength at a coated boundary.",
      "url": "https://www.edmundoptics.com/knowledge-center/application-notes/lasers/anti-reflection-coatings/"
    },
    "water": {
      "title": "Pope & Fry · Pure water, Table 3",
      "note": "Absorption in reciprocal metres at three visible wavelengths, measured at 22 °C.",
      "url": "https://indico.nikhef.nl/event/5120/contributions/20059/attachments/7839/10911/PopeFry_AppOpt_1997.pdf#page=9"
    },
    "waterindex": {
      "title": "IAPWS · Refractive index of water",
      "note": "A separate dependence on wavelength, temperature and density.",
      "url": "https://iapws.org/public/documents/cMTlA/rindex.pdf#page=3"
    },
    "turbidity": {
      "title": "USGS · Turbidity",
      "note": "Why a turbidity reading depends on particle properties and the measuring geometry.",
      "url": "https://www.usgs.gov/labs/national-water-quality-laboratory/science/science-topics/turbidity"
    },
    "caustics": {
      "title": "University of Kentucky · Focusing light",
      "note": "How a curved water surface redistributes light on a receiver.",
      "url": "https://www.pa.uky.edu/sciworks/courses/light/lensy.htm"
    },
    "emission": {
      "title": "CIE · Emission",
      "note": "The production of optical radiation by a source.",
      "url": "https://cie.co.at/eilvterm/17-24-001"
    },
    "prompt": {
      "title": "CIE · Fluorescence",
      "note": "The connection between the excitation interval and the emitted light.",
      "url": "https://cie.co.at/eilvterm/17-24-023"
    },
    "daylight": {
      "title": "CIE · Daylight fluorescent colour",
      "note": "Short visible wavelengths and ultraviolet light can both drive a response.",
      "url": "https://cie.co.at/eilvterm/17-22-055"
    },
    "persistence": {
      "title": "CIE · Afterglow",
      "note": "Light continuing after excitation ceases.",
      "url": "https://cie.co.at/eilvterm/17-24-024"
    },
    "traps": {
      "title": "Van den Eeckhout et al. · Persistent luminescence",
      "note": "Trapping and release in materials with long afterglow.",
      "url": "https://www.mdpi.com/1996-1944/3/4/2536"
    },
    "phosphor": {
      "title": "IUPAC · Phosphorescence",
      "note": "Why an observed delay alone cannot identify a molecular transition.",
      "url": "https://goldbook.iupac.org/terms/view/P04569"
    },
    "area": {
      "title": "PBRT · Area lights",
      "note": "How an emitting surface contributes to illumination at another point.",
      "url": "https://pbr-book.org/4ed/Light_Sources/Area_Lights"
    },
    "halo": {
      "title": "Blender · Glare",
      "note": "Bloom and highlight processing in the compositor.",
      "url": "https://docs.blender.org/manual/en/5.2/compositing/types/filter/glare.html"
    },
    "channels": {
      "title": "Cycles 5.2.6 · Spectrum data type",
      "note": "How the renderer represents colour in three channels.",
      "url": "https://raw.githubusercontent.com/blender/blender/v5.2.6/intern/cycles/util/types_spectrum.h"
    },
    "spectral": {
      "title": "Jung et al. · A fluorescent reflectance model",
      "note": "A route to wavelength-dependent excitation and re-emission.",
      "url": "https://publikationen.bibliothek.kit.edu/en/1000120191"
    },
    "gas": {
      "title": "Atmospheric Chemistry and Physics · Molecular scattering",
      "note": "A starting point for the contribution of clean air.",
      "url": "https://acp.copernicus.org/articles/21/14927/2021/"
    },
    "dew": {
      "title": "USGS · Condensation",
      "note": "Where gas becomes liquid, in air and on surfaces.",
      "url": "https://www.usgs.gov/water-science-school/science/condensation-and-water-cycle"
    },
    "glycerol": {
      "title": "Gupta et al. · Glycerol data",
      "note": "Refractive index values for a liquid closer to glass.",
      "url": "https://refractiveindex.info/database/data/organic/C3H8O3%20-%20glycerol/nk/Gupta.yml"
    },
    "led": {
      "title": "U.S. Department of Energy · LED basics",
      "note": "What supplies light in a diode and how white emitters can use phosphors.",
      "url": "https://www.energy.gov/cmei/ssl/led-basics"
    },
    "thermal": {
      "title": "CIE · Incandescence",
      "note": "The role of temperature in visible thermal emission.",
      "url": "https://cie.co.at/eilvterm/17-24-018"
    },
    "spectrum": {
      "title": "CIE · Colorimetry",
      "note": "Standard observers and the conversion from spectral measurements to colour.",
      "url": "https://www.cie.co.at/publications/colorimetry-4th-edition"
    },
    "waves": {
      "title": "Hieronymi and Macke · Underwater irradiance",
      "note": "How sunlight fluctuates with wave slope and depth in a simulated sea.",
      "url": "https://os.copernicus.org/articles/8/455/2012/os-8-455-2012.html"
    }
  },
  "cases": {
    "air": {
      "title": "Sea smoke",
      "hash": "study=air",
      "note": "Compare height, light direction and the loss of the distant buoy."
    },
    "sky": {
      "title": "Clouds and sunlight",
      "hash": "study=sky",
      "note": "Compare the sun’s path to the water with the brightness of a cloud."
    },
    "water": {
      "title": "Tidal shelf",
      "hash": "study=water",
      "note": "Follow the submerged steps and the plume of the spring."
    },
    "glass": {
      "title": "Glass globe",
      "hash": "study=glass",
      "note": "Read the scale through cut, coated and wet glass."
    },
    "signal": {
      "title": "Compass star",
      "hash": "study=signal",
      "note": "Separate the luminous facets, light on the ivory and a response after switch-off."
    },
    "fluids": {
      "title": "Working fluids",
      "hash": "study=fluids",
      "note": "Compare the liquid levels, menisci, bubbles and scale with the pilot on and off."
    },
    "dust": {
      "title": "Dust in the rigging",
      "hash": "study=dust",
      "note": "Separate individual rope fibres from unresolved suspended particles."
    },
    "locker": {
      "title": "Shutter in the harbour",
      "hash": "detail=locker",
      "note": "Open and close the side louvre beneath the signal in the full scene."
    },
    "shallows": {
      "title": "Water caustics",
      "hash": "detail=shallows",
      "note": "Hold the ripples fixed and trace the concentration of daylight on four steps."
    }
  }
});
