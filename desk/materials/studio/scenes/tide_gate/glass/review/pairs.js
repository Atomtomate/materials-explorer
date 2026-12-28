const glassPairs=[
  {
    "id": "front",
    "name": "Daylight · Clear window",
    "group": "Through the crown",
    "images": [
      [
        "Original",
        "review/plates/shift-day.original.webp"
      ],
      [
        "Clear AR",
        "review/plates/light-day.finish-ar.webp"
      ]
    ],
    "focus": [
      52,
      52
    ],
    "finding": "The daylight star gains a clearer edge",
    "observe": "The cuts move outward by 5°. A low-index layer covers both faces of the front window. The star looks bluer against the cliff, while some greenery shows through the open spaces.",
    "recipe": "Hatch-3 · Day at 38° · 288 × 288 · 36 samples · Seed 1827 · Cycles CUDA · AgX",
    "rows": [
      [
        "Edge contrast · linear",
        "0.442",
        "0.471"
      ],
      [
        "Edge contrast · print",
        "0.154",
        "0.175"
      ],
      [
        "Blue separation · print",
        "37",
        "51"
      ],
      [
        "Facet contrast · print",
        "0.087",
        "0.108"
      ],
      [
        "Blue by the tips · B − R",
        "25",
        "19"
      ],
      [
        "Sun point · over 235",
        "0",
        "11"
      ]
    ]
  },
  {
    "id": "dawn",
    "name": "Dawn · Clear window",
    "group": "Through the crown",
    "images": [
      [
        "Original",
        "review/plates/light-dawn.original.webp"
      ],
      [
        "Clear AR",
        "review/plates/bench-dawn.pick-ar.webp"
      ]
    ],
    "focus": [
      52,
      52
    ],
    "finding": "A slightly clearer view of the lit facets",
    "observe": "The same jewel and circuits are active in both views. The star pass measures the light from the jewel reaching the camera. The two lower arms stand out more clearly.",
    "recipe": "Hatch-3 · Dawn at 22.5° · 288 × 288 · 36 samples · Seed 1827 · Cycles CUDA · AgX",
    "rows": [
      [
        "Edge contrast · linear",
        "0.831",
        "0.847"
      ],
      [
        "Edge contrast · print",
        "0.402",
        "0.425"
      ],
      [
        "Star pass · median Y",
        "0.983",
        "1.035"
      ],
      [
        "Star · linear median Y",
        "1.131",
        "1.171"
      ],
      [
        "Left shoulder · over 220",
        "15",
        "12"
      ],
      [
        "Right shoulder · over 220",
        "0",
        "2"
      ]
    ]
  },
  {
    "id": "ar-chart",
    "name": "Oblique chart · Clear window",
    "group": "Through the crown",
    "images": [
      [
        "Original",
        "review/plates/bench-angle.original.webp"
      ],
      [
        "Clear AR",
        "review/plates/bench-angle.pick-ar.webp"
      ]
    ],
    "focus": [
      64,
      50
    ],
    "finding": "All 30 sampled marks read clearly",
    "observe": "Follow the gold ring just above the right arm. A faint copper reflection still crosses the left arm. Both long side reflections are present.",
    "recipe": "Dawn bench at 25° · Camera 35° · 544 × 544 · 32 samples · Seed 173 · Cycles CUDA · AgX",
    "rows": [
      [
        "Left ticks out of 15",
        "15",
        "15"
      ],
      [
        "Right ticks out of 15",
        "10",
        "15"
      ],
      [
        "Right tick contrast",
        "0.554",
        "0.880"
      ],
      [
        "Split profiles out of 151 · R",
        "25",
        "0"
      ],
      [
        "Chart contrast",
        "0.909",
        "0.963"
      ],
      [
        "Contrast under glare",
        "0.607",
        "0.850"
      ]
    ]
  },
  {
    "id": "clear-blue",
    "name": "Daylight · Blue beside the tips",
    "group": "Through the crown",
    "images": [
      [
        "Clear AR",
        "review/plates/light-day.finish-ar.webp"
      ],
      [
        "Cool · 0.08",
        "review/plates/gentle-day.quiet-fine.webp"
      ]
    ],
    "focus": [
      52,
      56
    ],
    "finding": "A blue surround with some leaves still visible",
    "observe": "The cooler rear face darkens the view between the arms. The lower branches keep half their local detail. The star separates more strongly by lightness and less by colour.",
    "recipe": "Hatch-3 · Day at 38° · 288 × 288 · 36 samples · Seed 1827 · Cycles CUDA · AgX",
    "rows": [
      [
        "Edge contrast · print",
        "0.175",
        "0.227"
      ],
      [
        "Blue separation · print",
        "51",
        "39"
      ],
      [
        "Blue by the tips · B − R",
        "19",
        "35"
      ],
      [
        "Blue by the tips · out of 439",
        "227",
        "280"
      ],
      [
        "Upper foliage · detail",
        "100%",
        "73%"
      ],
      [
        "Lower foliage · detail",
        "100%",
        "50%"
      ]
    ]
  },
  {
    "id": "turn",
    "name": "Dawn · Single return",
    "group": "Through the crown",
    "images": [
      [
        "Clear AR",
        "review/plates/bench-dawn.pick-ar.webp"
      ],
      [
        "One outer return",
        "review/plates/bench-dawn.trim-clear.webp"
      ]
    ],
    "focus": [
      99,
      46
    ],
    "finding": "One small reflection clears the hoop",
    "observe": "The right-hand point sits just above the horizontal brass ring. The central view and the left shoulder stay almost identical.",
    "recipe": "Hatch-3 · Dawn at 22.5° · 288 × 288 · 36 samples · Seed 1827 · Cycles CUDA · AgX",
    "rows": [
      [
        "Left shoulder · over 220",
        "12",
        "12"
      ],
      [
        "Right shoulder · over 220",
        "2",
        "14"
      ],
      [
        "Dawn bevel · over 235",
        "0",
        "10"
      ],
      [
        "Star pass · median Y",
        "1.035",
        "1.035"
      ],
      [
        "Edge contrast · linear",
        "0.847",
        "0.847"
      ],
      [
        "Edge contrast · print",
        "0.425",
        "0.425"
      ]
    ]
  },
  {
    "id": "air",
    "name": "Daylight · Without glass",
    "group": "Background and tips",
    "images": [
      [
        "Open air",
        "review/plates/light-day.open-air.webp"
      ],
      [
        "Clear AR",
        "review/plates/light-day.finish-ar.webp"
      ]
    ],
    "focus": [
      50,
      50
    ],
    "finding": "The cliff remains visible without the dome",
    "observe": "The landscape itself crosses the sight line. The air control removes both refracting walls and the drops, so the background also shifts position.",
    "recipe": "Hatch-3 · Day at 38° · 288 × 288 · 36 samples · Seed 1827 · Cycles CUDA · AgX",
    "rows": [
      [
        "Edge contrast · linear",
        "0.418",
        "0.471"
      ],
      [
        "Edge contrast · print",
        "0.216",
        "0.175"
      ],
      [
        "Blue separation · print",
        "70",
        "51"
      ],
      [
        "Facet contrast · print",
        "0.130",
        "0.108"
      ]
    ]
  },
  {
    "id": "satin",
    "name": "Daylight · Far wall",
    "group": "Background and tips",
    "images": [
      [
        "Clear",
        "review/plates/light-day.finish-ar.webp"
      ],
      [
        "Satin · 0.24",
        "review/plates/light-day.finish-satin.webp"
      ]
    ],
    "focus": [
      52,
      60
    ],
    "finding": "The grey circle is too plain",
    "observe": "The green ledge under the arms almost disappears while the upper branches stay sharp. The soft finish on the rear glass looks like a separate solid disc.",
    "recipe": "Hatch-3 · Day at 38° · 288 × 288 · 36 samples · Seed 1827 · Cycles CUDA · AgX",
    "rows": [
      [
        "Edge contrast · linear",
        "0.471",
        "0.353"
      ],
      [
        "Edge contrast · print",
        "0.175",
        "0.092"
      ],
      [
        "Blue separation · print",
        "51",
        "53"
      ],
      [
        "Blue by the tips · B − R",
        "19",
        "21"
      ],
      [
        "Upper foliage · detail",
        "100%",
        "100%"
      ],
      [
        "Lower foliage · detail",
        "100%",
        "29%"
      ]
    ]
  },
  {
    "id": "soft",
    "name": "Daylight · Wider fade",
    "group": "Background and tips",
    "images": [
      [
        "Satin · 0.24",
        "review/plates/light-day.finish-satin.webp"
      ],
      [
        "Soft · 0.115",
        "review/plates/gentle-day.quiet-soft.webp"
      ]
    ],
    "focus": [
      56,
      57
    ],
    "finding": "The grey circle breaks up",
    "observe": "A wider transition and a gentler finish bring back a suggestion of green beneath the star. The leaves still merge into broad patches.",
    "recipe": "Hatch-3 · Day at 38° · 288 × 288 · 36 samples · Seed 1827 · Cycles CUDA · AgX",
    "rows": [
      [
        "Edge contrast · print",
        "0.092",
        "0.144"
      ],
      [
        "Blue by the tips · B − R",
        "21",
        "19"
      ],
      [
        "Rear fade width · px",
        "16.0",
        "33.9"
      ],
      [
        "Upper foliage · detail",
        "100%",
        "54%"
      ],
      [
        "Lower foliage · detail",
        "29%",
        "38%"
      ],
      [
        "Green on ledge · out of 254",
        "0",
        "157"
      ]
    ]
  },
  {
    "id": "cool",
    "name": "Daylight · Rear colour",
    "group": "Background and tips",
    "images": [
      [
        "Soft · 0.115",
        "review/plates/gentle-day.quiet-soft.webp"
      ],
      [
        "Cool · 0.115",
        "review/plates/gentle-day.quiet-blue.webp"
      ]
    ],
    "focus": [
      53,
      54
    ],
    "finding": "The blue returns at all eight tips",
    "observe": "Only the surface colour changes. The view around the arms gets darker while the star stays close to its previous brightness. The lower foliage is still diffuse.",
    "recipe": "Hatch-3 · Day at 38° · 288 × 288 · 36 samples · Seed 1827 · Cycles CUDA · AgX",
    "rows": [
      [
        "Edge contrast · print",
        "0.144",
        "0.215"
      ],
      [
        "Blue separation · print",
        "52",
        "39"
      ],
      [
        "Blue by the tips · B − R",
        "19",
        "36"
      ],
      [
        "Blue by the tips · out of 439",
        "218",
        "304"
      ],
      [
        "Upper foliage · detail",
        "54%",
        "53%"
      ],
      [
        "Lower foliage · detail",
        "38%",
        "42%"
      ]
    ]
  },
  {
    "id": "fine",
    "name": "Daylight · Less blur",
    "group": "Background and tips",
    "images": [
      [
        "Cool · 0.115",
        "review/plates/gentle-day.quiet-blue.webp"
      ],
      [
        "Cool · 0.08",
        "review/plates/gentle-day.quiet-fine.webp"
      ]
    ],
    "focus": [
      50,
      63
    ],
    "finding": "The lower ledge begins to break up",
    "observe": "The clearer of the two cool finishes shows more leaves through the upper wires and a broken edge below. The narrow point of sun remains above the right arm.",
    "recipe": "Hatch-3 · Day at 38° · 288 × 288 · 36 samples · Seed 1827 · Cycles CUDA · AgX",
    "rows": [
      [
        "Edge contrast · print",
        "0.215",
        "0.227"
      ],
      [
        "Blue separation · print",
        "39",
        "39"
      ],
      [
        "Blue by the tips · B − R",
        "36",
        "35"
      ],
      [
        "Upper foliage · detail",
        "53%",
        "73%"
      ],
      [
        "Lower foliage · detail",
        "42%",
        "50%"
      ],
      [
        "Lower foliage · correlation",
        "0.51",
        "0.76"
      ]
    ]
  },
  {
    "id": "day-shift",
    "name": "Daylight · First 5°",
    "group": "Shoulder placement",
    "images": [
      [
        "50° shoulder",
        "review/plates/shift-day.original.webp"
      ],
      [
        "55° shoulder",
        "review/plates/shift-day.plus5.webp"
      ]
    ],
    "focus": [
      96,
      14
    ],
    "finding": "A small reflection of the sun returns",
    "observe": "Look just above and to the right of the star. The polished patch catches the sun, but the centre shows much the same view through to the cliff.",
    "recipe": "Hatch-3 · Day at 38° · 288 × 288 · 36 samples · Seed 1827 · Cycles CUDA · AgX",
    "rows": [
      [
        "Edge contrast · linear",
        "0.442",
        "0.441"
      ],
      [
        "Edge contrast · print",
        "0.154",
        "0.154"
      ],
      [
        "Blue separation · print",
        "37",
        "37"
      ],
      [
        "Sun point · over 235",
        "0",
        "11"
      ],
      [
        "Left shoulder · over 220",
        "1",
        "3"
      ],
      [
        "Right shoulder · over 220",
        "22",
        "22"
      ]
    ]
  },
  {
    "id": "day-edges",
    "name": "Daylight · Another 5°",
    "group": "Shoulder placement",
    "images": [
      [
        "55° shoulder",
        "review/plates/shift-day.plus5.webp"
      ],
      [
        "60° shoulder",
        "review/plates/shift-day.plus10.webp"
      ]
    ],
    "focus": [
      96,
      14
    ],
    "finding": "A smoother rim",
    "observe": "The more distant cuts buy a wider range of viewing angles. At the jetty the 55° glass keeps more of the broken side reflections.",
    "recipe": "Hatch-3 · Day at 38° · 288 × 288 · 36 samples · Seed 1827 · Cycles CUDA · AgX",
    "rows": [
      [
        "Edge contrast · linear",
        "0.441",
        "0.441"
      ],
      [
        "Edge contrast · print",
        "0.154",
        "0.154"
      ],
      [
        "Blue separation · print",
        "37",
        "37"
      ],
      [
        "Sun point · over 235",
        "11",
        "8"
      ],
      [
        "Left shoulder · over 220",
        "3",
        "0"
      ],
      [
        "Right shoulder · over 220",
        "22",
        "19"
      ]
    ]
  },
  {
    "id": "shoulder",
    "name": "Oblique chart · First 5°",
    "group": "Shoulder placement",
    "images": [
      [
        "50° shoulder",
        "review/plates/bench-angle.original.webp"
      ],
      [
        "55° shoulder",
        "review/plates/shift-angle.plus5.webp"
      ]
    ],
    "focus": [
      76,
      51
    ],
    "finding": "The right-hand ticks return",
    "observe": "Follow the gold line just above the horizontal arm. The shifted cut keeps the ring whole. The two upright reflections stay bright.",
    "recipe": "Dawn bench at 25° · Camera 35° · 544 × 544 · 32 samples · Seed 173 · Cycles CUDA · AgX",
    "rows": [
      [
        "Left ticks out of 15",
        "15",
        "15"
      ],
      [
        "Right ticks out of 15",
        "10",
        "15"
      ],
      [
        "Right tick contrast",
        "0.554",
        "0.878"
      ],
      [
        "Split profiles out of 151 · R",
        "25",
        "0"
      ],
      [
        "Chart contrast",
        "0.909",
        "0.909"
      ],
      [
        "Contrast under glare",
        "0.607",
        "0.607"
      ]
    ]
  },
  {
    "id": "edges",
    "name": "Oblique chart · Another 5°",
    "group": "Shoulder placement",
    "images": [
      [
        "55° shoulder",
        "review/plates/shift-angle.plus5.webp"
      ],
      [
        "60° shoulder",
        "review/plates/shift-angle.plus10.webp"
      ]
    ],
    "focus": [
      87,
      42
    ],
    "finding": "Little more to gain here",
    "observe": "The extra shift reduces the bright right shoulder in this view. Six vertices stay spherical to preserve the droplet seats.",
    "recipe": "Dawn bench at 25° · Camera 35° · 544 × 544 · 32 samples · Seed 173 · Cycles CUDA · AgX",
    "rows": [
      [
        "Right ticks out of 15",
        "15",
        "15"
      ],
      [
        "Right tick contrast",
        "0.878",
        "0.879"
      ],
      [
        "Split profiles out of 151 · R",
        "0",
        "0"
      ],
      [
        "Left flag · Y₉₅",
        "2.773",
        "2.773"
      ],
      [
        "Right flag · Y₉₅",
        "2.072",
        "1.994"
      ]
    ]
  },
  {
    "id": "smooth",
    "name": "Oblique chart · Uncut control",
    "group": "Shoulder placement",
    "images": [
      [
        "Uncut and wet",
        "review/plates/shift-angle.smooth.webp"
      ],
      [
        "55° shoulder",
        "review/plates/shift-angle.plus5.webp"
      ]
    ],
    "focus": [
      87,
      32
    ],
    "finding": "What the cuts contribute",
    "observe": "A chain of small planes catches the sky along the right edge. The gold ring reads almost as well as it does behind a smooth surface.",
    "recipe": "Dawn bench at 25° · Camera 35° · 544 × 544 · 32 samples · Seed 173 · Cycles CUDA · AgX",
    "rows": [
      [
        "Right ticks out of 15",
        "15",
        "15"
      ],
      [
        "Right tick contrast",
        "0.879",
        "0.878"
      ],
      [
        "Split profiles out of 151 · R",
        "0",
        "0"
      ],
      [
        "Left flag · Y₉₅",
        "2.783",
        "2.773"
      ],
      [
        "Right flag · Y₉₅",
        "2.035",
        "2.072"
      ]
    ]
  },
  {
    "id": "both",
    "name": "Daylight · Inner coating",
    "group": "Coating on the window",
    "images": [
      [
        "Outer coating only",
        "review/plates/shift-day.plus5.webp"
      ],
      [
        "Both faces",
        "review/plates/light-day.finish-both.webp"
      ]
    ],
    "focus": [
      50,
      50
    ],
    "finding": "A modest gain in blue",
    "observe": "The same 1.38 film on the cavity side of the sight window increases the star’s separation from the cliff. The greenery beyond it stays sharp.",
    "recipe": "Hatch-3 · Day at 38° · 288 × 288 · 36 samples · Seed 1827 · Cycles CUDA · AgX",
    "rows": [
      [
        "Edge contrast · linear",
        "0.441",
        "0.456"
      ],
      [
        "Edge contrast · print",
        "0.154",
        "0.163"
      ],
      [
        "Blue separation · print",
        "37",
        "44"
      ],
      [
        "Between arms · print SD",
        "21.1",
        "21.7"
      ],
      [
        "Facet contrast · print",
        "0.089",
        "0.092"
      ]
    ]
  },
  {
    "id": "ar",
    "name": "Daylight · Coating index",
    "group": "Coating on the window",
    "images": [
      [
        "Index 1.38",
        "review/plates/light-day.finish-both.webp"
      ],
      [
        "Index 1.23",
        "review/plates/light-day.finish-ar.webp"
      ]
    ],
    "focus": [
      50,
      50
    ],
    "finding": "A clearer sight through the front",
    "observe": "The points separate more clearly from the background. The same change reveals more of the landscape.",
    "recipe": "Hatch-3 · Day at 38° · 288 × 288 · 36 samples · Seed 1827 · Cycles CUDA · AgX",
    "rows": [
      [
        "Edge contrast · linear",
        "0.456",
        "0.471"
      ],
      [
        "Edge contrast · print",
        "0.163",
        "0.175"
      ],
      [
        "Blue separation · print",
        "44",
        "51"
      ],
      [
        "Facet contrast · print",
        "0.092",
        "0.108"
      ],
      [
        "Blue by the tips · B − R",
        "22",
        "19"
      ]
    ]
  },
  {
    "id": "ar-glare",
    "name": "Oblique chart · Glare",
    "group": "Coating on the window",
    "images": [
      [
        "Outer coating only",
        "review/plates/shift-angle.plus5.webp"
      ],
      [
        "Clear AR",
        "review/plates/bench-angle.pick-ar.webp"
      ]
    ],
    "focus": [
      42,
      46
    ],
    "finding": "A clearer target with two reflections",
    "observe": "The 55° glass faces match. The new two-sided treatment reduces the central veil while retaining both lateral highlights.",
    "recipe": "Dawn bench at 25° · Camera 35° · 544 × 544 · 32 samples · Seed 173 · Cycles CUDA · AgX",
    "rows": [
      [
        "Chart contrast",
        "0.909",
        "0.963"
      ],
      [
        "Contrast under glare",
        "0.607",
        "0.850"
      ],
      [
        "Left flag · Y₉₅",
        "2.773",
        "2.498"
      ],
      [
        "Right flag · Y₉₅",
        "2.072",
        "2.071"
      ]
    ]
  },
  {
    "id": "oblique-turn",
    "name": "Oblique chart · Outer return",
    "group": "Side reflections",
    "images": [
      [
        "Clear AR",
        "review/plates/bench-angle.pick-ar.webp"
      ],
      [
        "One outer return",
        "review/plates/bench-angle.trim-clear.webp"
      ]
    ],
    "focus": [
      80,
      52
    ],
    "finding": "The outer return leaves the ticks clear",
    "observe": "The single outer facet adds a point at dawn. The chart keeps its clear right-hand ring and both shoulder reflections at 35°.",
    "recipe": "Dawn bench at 25° · Camera 35° · 544 × 544 · 32 samples · Seed 173 · Cycles CUDA · AgX",
    "rows": [
      [
        "Left ticks out of 15",
        "15",
        "15"
      ],
      [
        "Right ticks out of 15",
        "15",
        "15"
      ],
      [
        "Split profiles out of 151 · R",
        "0",
        "0"
      ],
      [
        "Chart contrast",
        "0.963",
        "0.963"
      ],
      [
        "Contrast under glare",
        "0.850",
        "0.850"
      ],
      [
        "Right flag · Y₉₅",
        "2.071",
        "2.075"
      ]
    ]
  },
  {
    "id": "bevel",
    "name": "Daylight · Extra cuts",
    "group": "Side reflections",
    "images": [
      [
        "Natural point",
        "review/plates/light-day.finish-satin.webp"
      ],
      [
        "Pair of bevels",
        "review/plates/light-day.finish-cut.webp"
      ]
    ],
    "focus": [
      99,
      15
    ],
    "finding": "A second white patch crowds the first",
    "observe": "The broad return beside the sun has hard edges. The inner bevel also sends some direct rays to a second image of the gold ring on the oblique chart.",
    "recipe": "Hatch-3 · Day at 38° · 288 × 288 · 36 samples · Seed 1827 · Cycles CUDA · AgX",
    "rows": [
      [
        "Left shoulder · over 220",
        "2",
        "2"
      ],
      [
        "Right shoulder · over 220",
        "22",
        "46"
      ],
      [
        "Sun point · over 235",
        "11",
        "10"
      ],
      [
        "Day bevel · over 235",
        "2",
        "27"
      ]
    ]
  },
  {
    "id": "inlay",
    "name": "Daylight · Reflective inlay",
    "group": "Side reflections",
    "images": [
      [
        "Bare cuts",
        "review/plates/light-day.finish-cut.webp"
      ],
      [
        "High-index inlay",
        "review/plates/light-day.ribbon-satin.webp"
      ]
    ],
    "focus": [
      12,
      12
    ],
    "finding": "A weak return for the extra coating",
    "observe": "The inlay changes some dark blue shapes across the top. The left shoulder still has only two bright samples above 220 in the print.",
    "recipe": "Hatch-3 · Day at 38° · 288 × 288 · 36 samples · Seed 1827 · Cycles CUDA · AgX",
    "rows": [
      [
        "Left shoulder · Y₉₅",
        "0.546",
        "0.547"
      ],
      [
        "Right shoulder · Y₉₅",
        "0.799",
        "0.797"
      ],
      [
        "Left shoulder · over 220",
        "2",
        "2"
      ],
      [
        "Right shoulder · over 220",
        "46",
        "47"
      ]
    ]
  },
  {
    "id": "dawn-cut",
    "name": "Dawn · Paired bevels",
    "group": "Side reflections",
    "images": [
      [
        "Original",
        "review/plates/light-dawn.original.webp"
      ],
      [
        "Satin and two cuts",
        "review/plates/light-dawn.finish-cut.webp"
      ]
    ],
    "focus": [
      99,
      45
    ],
    "finding": "An outer return clears the brass",
    "observe": "The new point appears beside the right-hand hoop. The broad rear patch also lowers the star’s contrast in this combined trial.",
    "recipe": "Hatch-3 · Dawn at 22.5° · 288 × 288 · 36 samples · Seed 1827 · Cycles CUDA · AgX",
    "rows": [
      [
        "Edge contrast · linear",
        "0.831",
        "0.701"
      ],
      [
        "Edge contrast · print",
        "0.402",
        "0.243"
      ],
      [
        "Dawn bevel · over 235",
        "0",
        "10"
      ],
      [
        "Left shoulder · over 220",
        "15",
        "15"
      ],
      [
        "Right shoulder · over 220",
        "0",
        "14"
      ]
    ]
  },
  {
    "id": "oblique-double",
    "name": "Oblique chart · Two returns",
    "group": "Side reflections",
    "images": [
      [
        "Clear AR",
        "review/plates/bench-angle.pick-ar.webp"
      ],
      [
        "Two returns and satin",
        "review/plates/bench-angle.finish-cut.webp"
      ]
    ],
    "focus": [
      76,
      51
    ],
    "finding": "The gold ring breaks away from the scale",
    "observe": "Look just below three o’clock. A second piece of the ring appears about nine pixels away. The ticks still read correctly. The satin patch behind the card also softens the background.",
    "recipe": "Dawn bench at 25° · Camera 35° · 544 × 544 · 32 samples · Seed 173 · Cycles CUDA · AgX",
    "rows": [
      [
        "Left ticks out of 15",
        "15",
        "15"
      ],
      [
        "Right ticks out of 15",
        "15",
        "15"
      ],
      [
        "Right tick contrast",
        "0.880",
        "0.880"
      ],
      [
        "Split profiles out of 151 · R",
        "0",
        "21"
      ],
      [
        "Contrast under glare",
        "0.850",
        "0.850"
      ]
    ]
  },
  {
    "id": "glass-grade",
    "name": "Bench · Crown and flint",
    "group": "Glass grades",
    "images": [
      [
        "N-BK7",
        "review/plates/grades-front.grades-b.webp"
      ],
      [
        "N-SF11",
        "review/plates/grades-front.grades-f.webp"
      ]
    ],
    "focus": [
      48,
      50
    ],
    "finding": "A warmer ridge and a brighter reflection",
    "observe": "The index and bulk absorption change together. Compare the lower ridge through both walls and the pale strip across the dark backing.",
    "recipe": "Dawn bench at 25° · Camera 0° · 544 × 544 · 32 samples · Seed 173 · Cycles CPU · AgX",
    "rows": [
      [
        "Chart contrast",
        "0.920",
        "0.871"
      ],
      [
        "Contrast under glare",
        "0.494",
        "0.332"
      ],
      [
        "Ice · linear R",
        "1.300",
        "1.276"
      ],
      [
        "Ice · linear G",
        "2.317",
        "2.185"
      ],
      [
        "Ice · linear B",
        "3.395",
        "3.040"
      ],
      [
        "Ice · print B",
        "242.16",
        "239.68"
      ]
    ]
  },
  {
    "id": "interface",
    "name": "Bench · Index alone",
    "group": "Glass grades",
    "images": [
      [
        "Index 1.51872",
        "review/plates/grades-front.grades-b0.webp"
      ],
      [
        "Index 1.79192",
        "review/plates/grades-front.grades-f0.webp"
      ]
    ],
    "focus": [
      46,
      50
    ],
    "finding": "Raising the index strengthens the reflection",
    "observe": "Both grades have zero absorption here. The higher index costs light at the surfaces and bends the rays differently. More light reaches the dark sample by reflection.",
    "recipe": "Dawn bench at 25° · Camera 0° · 544 × 544 · 32 samples · Seed 173 · Cycles CPU · AgX",
    "rows": [
      [
        "Chart contrast",
        "0.920",
        "0.871"
      ],
      [
        "Contrast under glare",
        "0.494",
        "0.333"
      ],
      [
        "Ice · linear R",
        "1.305",
        "1.292"
      ],
      [
        "Ice · linear G",
        "2.323",
        "2.217"
      ],
      [
        "Ice · linear B",
        "3.410",
        "3.209"
      ],
      [
        "Navy · print B",
        "67.41",
        "79.00"
      ]
    ]
  },
  {
    "id": "crown",
    "name": "Bench · Crown absorption",
    "group": "Glass grades",
    "images": [
      [
        "No bulk loss",
        "review/plates/grades-front.grades-b0.webp"
      ],
      [
        "N-BK7",
        "review/plates/grades-front.grades-b.webp"
      ]
    ],
    "focus": [
      50,
      50
    ],
    "finding": "Less than one blue level on the bright sample",
    "observe": "The two pictures look almost the same. Adding crown absorption with the index fixed at 1.51872 lowers mean blue on the bright point by just 0.079 print levels.",
    "recipe": "Dawn bench at 25° · Camera 0° · 544 × 544 · 32 samples · Seed 173 · Cycles CPU · AgX",
    "rows": [
      [
        "Chart contrast",
        "0.920",
        "0.920"
      ],
      [
        "Contrast under glare",
        "0.494",
        "0.494"
      ],
      [
        "Ice · linear R",
        "1.305",
        "1.300"
      ],
      [
        "Ice · linear G",
        "2.323",
        "2.317"
      ],
      [
        "Ice · linear B",
        "3.410",
        "3.395"
      ],
      [
        "Ice · print B",
        "242.24",
        "242.16"
      ]
    ]
  },
  {
    "id": "flint",
    "name": "Bench · Flint absorption",
    "group": "Glass grades",
    "images": [
      [
        "No bulk loss",
        "review/plates/grades-front.grades-f0.webp"
      ],
      [
        "N-SF11",
        "review/plates/grades-front.grades-f.webp"
      ]
    ],
    "focus": [
      45,
      77
    ],
    "finding": "The lower sky warms behind two flint walls",
    "observe": "The index stays at 1.79192. The blue loss is easier to see against the distant ridge. Light from the star passes through only one wall.",
    "recipe": "Dawn bench at 25° · Camera 0° · 544 × 544 · 32 samples · Seed 173 · Cycles CPU · AgX",
    "rows": [
      [
        "Chart contrast",
        "0.871",
        "0.871"
      ],
      [
        "Contrast under glare",
        "0.333",
        "0.332"
      ],
      [
        "Ice · linear R",
        "1.292",
        "1.276"
      ],
      [
        "Ice · linear G",
        "2.217",
        "2.185"
      ],
      [
        "Ice · linear B",
        "3.209",
        "3.040"
      ],
      [
        "Ice · print B",
        "241.13",
        "239.68"
      ]
    ]
  },
  {
    "id": "match",
    "name": "Bench · Same index",
    "group": "Glass grades",
    "images": [
      [
        "N-SF11",
        "review/plates/grades-front.grades-f.webp"
      ],
      [
        "N-LAF21",
        "review/plates/grades-front.grades-l.webp"
      ]
    ],
    "focus": [
      55,
      76
    ],
    "finding": "Equal index, different absorption",
    "observe": "Both samples use the same assigned green index of 1.79192. N-LAF21 restores some blue through the lower half of the glass, while the central glare persists.",
    "recipe": "Dawn bench at 25° · Camera 0° · 544 × 544 · 32 samples · Seed 173 · Cycles CPU · AgX",
    "rows": [
      [
        "Chart contrast",
        "0.871",
        "0.871"
      ],
      [
        "Contrast under glare",
        "0.332",
        "0.333"
      ],
      [
        "Ice · linear R",
        "1.276",
        "1.285"
      ],
      [
        "Ice · linear G",
        "2.185",
        "2.207"
      ],
      [
        "Ice · linear B",
        "3.040",
        "3.158"
      ],
      [
        "Ice · print B",
        "239.68",
        "240.61"
      ]
    ]
  },
  {
    "id": "cavity",
    "name": "Calibration · Air cavity",
    "group": "Glass grades",
    "images": [
      [
        "Broken control",
        "review/plates/meter4-front.grades-splitf.webp"
      ],
      [
        "One volume shader",
        "review/plates/meter4-front.grades-meterf.webp"
      ]
    ],
    "focus": [
      50,
      50
    ],
    "finding": "A false amber disc from an unclosed light path",
    "observe": "Both plates use the same absorption. On the left half, light crosses one wall. On the right it crosses two. A duplicate shader prevents the ray from leaving the medium at the cavity and exaggerates its colour.",
    "recipe": "N-SF11 absorption · Straight rays · Unit radiance · 544 × 544 · 4 samples · Seed 173 · Cycles CPU · AgX",
    "rows": [
      [
        "One wall · measured B",
        "26.55%",
        "94.80%"
      ],
      [
        "One wall · predicted B",
        "94.80%",
        "94.80%"
      ],
      [
        "Two walls · measured B",
        "3.14%",
        "89.87%"
      ],
      [
        "Two walls · predicted B",
        "89.86%",
        "89.86%"
      ]
    ]
  }
];
