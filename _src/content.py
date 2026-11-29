"""Copy for the portfolio prototype, drafted from Landon's decks. [TO WRITE]/[TO CONFIRM] mark unsourced facts."""

BIO = ("Industrial design student at Western Washington University. I enjoy solving everyday problems "
       "with objects that are practical, playful, and thoughtful.")

# section: (slug, title, [paragraph html], [(img, alt)], cols)
PROJECTS = [
    dict(id="wedge", num="01", name="WEDGE", kind="NAPKIN HOLDER", hero="h_wedge",
         alt="WEDGE napkin holder, close-up with a stack of napkins",
         line="Napkin holder",
         meta=[("Type", "Sheet-metal napkin holder for restaurants")],
         sections=[
             ("overview", "Overview", ["WEDGE is a restaurant napkin holder folded from a single piece of metal, with no screws or rivets to see. Research into existing holders compared their added utility, how easily a napkin comes out and how much table space they take. [TO WRITE: the brief or constraint, and who it is for.]"],
              [], 1),
             ("ideation", "Ideation", ["Thumbnail sheets explored directions from one-piece bent and box forms to spines, drapes and interlocking frames. "
                                       "Five concepts were then refined, each as a sketch and a paper sketch model: Pen & Paper, Stilt, Plat, Nook and Slab."],
              [("wedge_concepts", "Napkin holder concept development: thumbnail and direction sheets", "wide"),
               ("wedge_pen", "Pen & Paper concept sketch"), ("wedge_m_pen", "Pen & Paper sketch model"),
               ("wedge_stilt", "Stilt concept sketch"), ("wedge_m_stilt", "Stilt sketch model"),
               ("wedge_plat", "Plat concept sketch"), ("wedge_m_plat", "Plat sketch model"),
               ("wedge_nook", "Nook concept sketch"), ("wedge_m_nook", "Nook sketch model"),
               ("wedge_sk1", "Slab concept sketch"), ("wedge_m_slab", "Slab sketch model")], 2),
             ("construction", "Construction", ["The flat blank was cut from a 13.5 × 6 in sheet of metal, then bent and finished in the shop. [TO CONFIRM: cutting method and finishing process.]"],
              [("wedge_shop", "Working the metal at the bench grinder"), ("wedge_blank", "WEDGE in progress: the bent metal blank"),
               ("wedge_cut", "WEDGE cut pattern: the flat blank inside a 13.5 × 6 in sheet", "wide")], 2),
             ("final", "Final", [],
              [("wedge_overview", "WEDGE napkin holder in brushed metal", "wide"), ("wedge_detail", "WEDGE bend detail"), ("wedge_ctx", "WEDGE holding napkins on a restaurant table")], 2),
         ]),
    dict(id="moai", num="02", name="MOAI", kind="DESKTOP AC UNIT", hero="h_moai",
         alt="MOAI desktop AC unit, rendered in black",
         line="Desktop AC unit",
         meta=[("Type", "Small, quiet air conditioner for home offices"), ("Tools", "Rhino, KeyShot")],
         sections=[
             ("overview", "Overview", ["MOAI is a desktop air conditioner for remote and hybrid workers that keeps cool air within arm’s reach without getting in the way of their work."], [], 1),
             ("research", "Research + product teardown", ["Current desk fans and portable AC units are bulky, take up desk space, need ice or vibrate while you work. Users care how it looks but put ease of use and fit with the workspace first."],
              [("moai_teardown", "Component teardown of an existing desktop cooling unit: housings, grilles, fan, filter, tank and circuit board")], "side"),
             ("ideation", "Ideation", ["Directions included a desk clip-on, a windowsill unit, surround cooling, a desktop unit and multidirectional airflow."],
              [("moai_thumbs", "MOAI thumbnail sketches"), ("moai_m4", "MOAI cardboard and block models with comparison objects"), ("moai_m1", "MOAI pink foam sketch models")], 1),
             ("refinement", "Refinement", ["The desktop direction was refined in sketches and foam models."],
              [("moai_concepts", "MOAI concept sketches", "wide"), ("moai_sk1", "MOAI final sketch with exploded view", "wide"), ("moai_m2", "MOAI yellow foam model"), ("moai_m3", "MOAI yellow foam model on a desk"), ("moai_desk", "MOAI yellow foam model in use at a desk")], 3),
             ("final", "Final", ["Final renders detail the light slider, louvre tab and USB-C power."],
              [("moai_f1", "MOAI render with light slider", "wide"), ("moai_f2", "MOAI louvres lit blue"), ("moai_f3", "MOAI power button detail"), ("moai_f4", "MOAI USB-C port detail")], 3),
         ]),
    dict(id="anar", num="03", name="ANAR KARI", kind="POMEGRANATE TOOLSET", hero="h_anar",
         alt="Anar Kari pomegranate bowl and muddler, stained with pomegranate juice",
         line="Pomegranate toolset",
         meta=[("Type", "Wood and aluminum kitchen tools"), ("Team", "Dhwani & Landon")],
         sections=[
             ("overview", "Overview", ["ANAR KARI is a wood and aluminum toolset that makes preparing pomegranates easier while honoring the careful ritual around the fruit."], [], 1),
             ("research", "Research", ["Interviews covered the people, dishes and traditions around the fruit. We tested current methods, from mortar and pestle to hammering and shaking, and studied blade length and shape, bowl size and pestle shape."],
              [("anar_cultural", "Cultural understanding: dishes, interviews and the ritual around the fruit"),
               ("anar_testing", "Current products and testing: pressing, tapping, mortar and pestle, straining")], 1),
             ("drivers", "Design drivers", ["Current tools remove seeds by force, which takes away from a delicate process. The set should connect to the family and cultural traditions around the fruit and be recognizably made for pomegranates."],
              [("anar_moodboard", "Anar Kari moodboard")], 1),
             ("ideation", "Ideation", ["Shared memories of the fruit and three target tasks, preparing, juicing and tea making, guided the concepts."],
              [("anar_sk1", "Anar Kari concept sketches"), ("anar_sk2", "Anar Kari bowl form sketches")], 2),
             ("prototypes", "Prototypes", ["Prototypes and aril studies refined the bowl, muddler and blade forms."],
              [("anar_clay", "Aril exploration in clay"), ("anar_p1", "Foam prototype of bowl and muddler"), ("anar_p2", "Wood prototypes"), ("anar_p3", "Testing a wood prototype by hand")], 2),
             ("build", "Build + staining", ["Built in the shop, then stained with fresh pomegranate juice. We tested blended or crushed, brushed or soaked, boiled and gradient methods."],
              [("anar_b1", "Turning the bowl on the lathe"), ("anar_b2", "Clamping during the build"), ("anar_staining", "Pomegranate juice staining tests", "wide")], 2),
             ("final", "Final + testing", ["The final set includes a scoring knife, a muddler and a bowl with a spout, tested through scoring, pressing, separating and pouring."],
              [("anar_f1", "Anar Kari bowl and muddler"), ("anar_f2", "Anar Kari final set"), ("anar_f3", "Muddler and scoring knife detail"), ("anar_t1", "Scoring a pomegranate"), ("anar_t2", "Separating arils into the bowl"), ("anar_t3", "Pouring juice from the spout")], 2),
         ]),
    dict(id="bubble", num="04", name="Bubble", kind="KIDS' ALARM CLOCK + TIMER", hero="h_bubble",
         alt="Bubble alarm clock in coral, teal and yellow",
         line="Kids' alarm clock and timer",
         meta=[("Type", "Playful alarm clock with a removable timer"), ("Team", "Landon & Zetta Prendergast"), ("Users", "Kids 6–12")],
         sections=[
             ("overview", "Overview", ["Bubble is an alarm clock with a removable timer that helps kids wake up and keep track of time."], [], 1),
             ("research", "Research", ["Many kids can’t keep phones in their rooms at night, yet need alarms and timers while they are learning to tell time. "
                                       "Today’s clocks are jarring, too bright or too dark, and hard to set. These early school years are when time-management habits take shape, and a clock children can read and set independently gives them ownership of their routines."], [], 1),
             ("ideation", "Ideation + form", ["Sketches and form studies converged on a round, bubble-like body."],
              [("bubble_sketch", "Bubble sketches", "wide"), ("bubble_form", "Bubble form exploration", "wide"),
               ("bubble_sketch2", "Bubble clock sketches"), ("bubble_line", "Bubble line drawing")], 2),
             ("interface", "Interface", ["Time, date, alarm, menu, volume, brightness and sounds, kept to as few physical buttons as possible."],
              [("bubble_uiboard", "Bubble menu and screens: time, date, alarm, volume, brightness and sounds")], 1),
             ("cmf", "CMF", ["Energetic, playful, approachable, whimsical.",
                             '<span class="lw-palette"><span class="lw-sw"><i style="background:#54849C"></i><b>Teal</b><small>Pantone 5483 C · hard plastic</small></span><span class="lw-sw"><i style="background:#E03C31"></i><b>Bright red</b><small>Pantone 179 C · soft plastic, silicone</small></span><span class="lw-sw"><i style="background:#91323B"></i><b>Dark red</b><small>Pantone 492 C · hard plastic</small></span><span class="lw-sw"><i style="background:#F0B46C"></i><b>Yellow</b><small>Pantone 141 C · matte plastic</small></span></span>'],
              [("bubble_cmfboard", "Bubble CMF references")], 1),
             ("final", "Final", ["The timer comes off the base for studying or free time."],
              [("bubble_face", "Bubble main clock face"),
               ("bubble_exploded", "Bubble exploded view, labeled: control ring, PCB, speaker module, magnets, e-ink display, turn + click ring, battery and wireless charging coil"),
               ("bubble_r3", "Bubble timer on a desk")], 1),
         ]),
    dict(id="fern", num="05", name="Fern", kind="PLEIN AIR WATERCOLOR BAG", hero="h_fern",
         alt="Fern watercolor bag open with brushes and paints",
         line="Watercolor bag",
         meta=[("Type", "Plein air watercolor bag"), ("Materials", "Sunforger canvas, elastic, foam")],
         sections=[
             ("overview", "Overview", ["Fern is a watercolor bag for plein air painters like <strong>Raul Beardsley</strong>, who loses pigments and tools in larger bags, fights mold and mildew where pigment and water collect, and finds water awkward to carry and use."], [], 1),
             ("question", "How might we", ["<span style=\"font-size:24px; line-height:1.3; font-weight:600; letter-spacing:-0.02em\">How might we help plein air watercolor artists transition between environments, while minimizing friction from setup and cleanup?</span>"], [], 1),
             ("research", "Research", ["A survey of existing watercolor kits, rolls and pouches."],
              [("fern_supplies", "The supplies a plein air kit has to hold"), ("fern_kits", "Existing watercolor kits and pouches")], 1),
             ("ideation", "Ideation", ["Sketches explored bag layouts and closures."],
              [("fern_sketches", "Fern ideation sketches")], 1),
             ("prototyping", "Prototyping", ["Canvas sketch models, then sewn prototypes."],
              [("fern_modelboard", "Fern canvas sketch models"), ("fern_protoboard", "Sewing the Fern prototypes")], 1),
             ("cmf", "CMF", ["<strong>Sage Sunforger canvas</strong> resists water and mildew. <strong>Brown cloth</strong> marks the touchpoints, <strong>terracotta and tan elastic</strong> close it and <strong>foam pads</strong> give it structure. The elastic was dyed by hand."],
              [("fern_cmfboard", "Fern materials, and hand-dyeing the elastic")], 1),
             ("final", "Final", [],
              [("fern_f3", "Fern open while painting", "wide"), ("fern_kit", "Fern open, labeled: brushes, pen and pencil, cleaning rag, water bottle and an Altoids tin for palette and pigment", "wide"), ("fern_f2", "Fern held closed in one hand"), ("fern_f1", "Fern carried closed at the side")], 2),
         ]),
    dict(id="axio", num="06", name="AXIO", kind="FACE WASH + MOISTURIZER", hero="h_axio",
         alt="AXIO amber face wash and moisturizer bottles",
         line="Skincare set",
         meta=[("Type", "Refillable face wash and moisturizer bottles"), ("Tools", "Illustrator, Rhino, KeyShot")],
         sections=[
             ("overview", "Overview", ["AXIO is a refillable face wash and moisturizer pair for a style-driven urban creative who finds today’s products masculine, loud and underperforming. He wants a set that fits a small counter, with a sturdy, premium pump."], [], 1),
             ("ideation", "Ideation", [],
              [("axio_sketches", "AXIO sketches: bottle pairs that nest, contrast, stand apart or unify, dispensing heads, and five refined concepts", "wide"),
               ("axio_foam2", "Foam sketch models with pumps, testing the hierarchy between the two bottles", "wide")], 1),
             ("refinement", "Refinement", ["The dispensing head, angles and profiles were refined in sketches, Illustrator and foam."],
              [("axio_dispense", "Six dispensing heads on the tapered pair: press-down open, pump in profile (starred), removable cap, gel pump, flip cap and foam pump"),
               ("axio_foam3", "Foam blocks testing the pair in different orientations"),
               ("axio_prop", "Illustrator proportion studies: the bottles' side angles at ratios from 1/4 to 1/8"),
               ("axio_profiles", "Refined Illustrator profiles of the two bottles with their dispensing heads"),
               ("axio_foam5", "Refined foam model of the pair in profile", "wide")], 2),
             ("cmf", "CMF", ['<span class="lw-palette"><span class="lw-sw"><i style="background:#6F4433"></i><b>Cambridge Brown</b><small>Pantone 19-1242 TCX · refined, timeless</small></span><span class="lw-sw"><i style="background:#F1EFEE"></i><b>Wispy Clouds</b><small>Pantone 11-3900 TCX · elegant, authentic</small></span><span class="lw-sw"><i style="background:#2D282C"></i><b>Black Onyx</b><small>Pantone 19-4003 TCX · premium, performance</small></span></span>'],
              [("axio_refboard", "CMF references: lifestyle quality, presentation and image, intentional and refined")], 1),
             ("final", "Final", [],
              [("axio_f1", "AXIO in profile: the tall and short bottles side by side", "wide"),
               [("axio_f2", "AXIO amber bottles with black dispensing heads"), ("axio_f3", "AXIO pump head lifted from the bottle, showing the dip tube")]], 2),
         ]),
    dict(id="andon", num="07", name="ANDON", kind="TABLE LIGHT", hero="h_andon",
         alt="ANDON table light glowing in a dark room",
         line="Table light",
         meta=[("Type", "Framed table light with a glowing paper insert"), ("Materials", "Yupo, polystyrene")],
         sections=[
             ("overview", "Overview", ["ANDON is a framed table light whose paper insert shapes a soft, graded glow."], [], 1),
             ("inspiration", "Inspiration", ["Geometric, simple, fun. References included Venini glass and Japanese andon lanterns."],
              [("andon_bottles", "Venini Bolle bottles by Tapio Wirkkala"), ("andon_lanterns", "Paper andon lanterns glowing on a wooden table")], 2),
             ("ideation", "Ideation", ["Sketches explored lantern forms, boxes and frame layouts."],
              [("andon_sketches", "ANDON sketches: concept grids, form and box explorations, frame layouts and the dimensioned frame")], 1),
             ("exploration", "Light studies", ["Paper and card studies tested folds, cut patterns and layers, and were photographed lit to compare the patterns they cast."],
              [("andon_studies", "Light studies: five folding patterns lit from behind, then ten cut-pattern inserts tested in the lamp box")], 1),
             ("refinement", "Refinement", ["The insert profile was refined through a series of lit tests."],
              [("andon_work", "Drawing insert templates beside the lamp"), ("andon_r3", "Cut insert templates"), ("andon_profiles", "Five insert profiles tested lit in the lamp", "wide")], 2),
             ("final", "Final", [],
              [("andon_f2", "ANDON lit against a dark backdrop"), ("andon_f3", "ANDON by a window in daylight")], 1),
         ]),
    dict(id="vivarium", num="08", name="Vivarium", kind="COMING SOON", hero="c_viv", soon=True,
         alt="Vivarium, blurred preview",
         line="Coming soon: climate-controlled enclosure",
         meta=[("Type", "Climate-controlled enclosure for first-time reptile and amphibian keepers"), ("Status", "In progress")],
         sections=[
             ("overview", "Overview", ["Vivarium is a climate-controlled enclosure for first-time reptile and amphibian keepers, designed as a GIA project."], [], 1),
             ("user", "The user", ["<strong>Avery Daniels</strong>, 23, a first-time keeper setting up a first enclosure at home. Avery wants a healthy animal and the companionship that comes with it, and worries about getting the habitat wrong without knowing it."],
              [], 1),
             ("journey", "Journey", ["Pick an animal, buy the kit, set it up, check it, keep it right. Pain points: live feeding, cleaning the tank, misting, knowing the right temperature and opposing climate controls."],
              [], 1),
             ("insights", "Insights", ["<strong>Too much falls on the keeper.</strong> The right numbers depend on the animal, checking takes several tools and a reading only says so much.",
                                       "<strong>Climate goes wrong quietly.</strong> One number hides the gradient, humidity swings with every misting, light serves different functions, and the three pull against each other."],
              [], 1),
             ("question", "How might we", ["<span style=\"font-size:24px; line-height:1.3; font-weight:600; letter-spacing:-0.02em\">How might we help first-time keepers take better care of their animals in an easy to set up and maintain habitat?</span>"], [], 1),
             ("principles", "Principles", ["<strong>Lead with the answer:</strong> right or not, at a glance, with numbers on request. <strong>System knowledge:</strong> the product knows each animal’s targets. <strong>Measure each zone:</strong> warm side, cool side, basking spot. <strong>One thing to set up:</strong> one consolidated point of information."],
              [("viv_mood1", "Vivarium moodboard: planted greenhouse"), ("viv_mood2", "Vivarium moodboard: dark materials")], 2),
             ("next", "Coming soon", ["The final design is in progress. [TO WRITE: expected date or what to look for.]"], [], 1),
         ]),
]

# Gallery: one grid of tiles. Each tile is (label shown on the tile, pieces); the first piece is the tile's image,
# and clicking opens the image viewer at it (arrows step through the tile's pieces; captions show there).
GALLERY = [   # (name, one line, images): the first image is the tile and the page's hero; the rest run in process order
    ("Sketches", "Concept sheets and studies of nature and objects.", [
        ("g_vases", "Glass vessel studies"), ("g_vases2", "Venini vase studies"), ("g_wayfinder", "Wayfinder concept sheet"),
        ("g_klink", "Klink & Klang, ergonomic VR controllers"), ("g_domino", "Domino, dual power bank"),
        ("g_punchy", "Punchy, a punching machine that fights back"), ("g_projectx", "Project X, a Hot Wheels concept"),
        ("g_samba", "adidas Samba, Japan version"), ("g_trees", "Tree textures, graphite studies"), ("g_still", "Still life, line drawing"),
        ("g_maple", "Japanese maple study sheet"), ("g_frog", "Poison dart frog study sheet"), ("g_pom", "Pomegranate study sheet")]),
    ("Form studies", "Studies in ribbon, volume, line and plane, then color.", [
        ("g_fs_4177", "Ribbon study"), ("g_fs_4181", "Ribbon study, arches"), ("g_fs_4183", "Ribbon study, loops"),
        ("g_fs_4171", "Volume study, stacked planes"), ("g_fs_4174", "Volume study"),
        ("g_fs_4233", "Line study in wire"), ("g_fs_4235", "Line study in wire"), ("g_fs_4276", "Line study in wire"),
        ("g_fs_4307", "Plane study, repeated forms"), ("g_fs_4309", "Plane study, fanned fins"), ("g_fs_4310", "Plane study, arches"),
        ("g_fs_4366", "Line and plane study"), ("g_fs_4370", "Line and plane study"), ("g_fs_4374", "Line and plane study"),
        ("g_fs_4751", "Color and form study"), ("g_fs_4752", "Color and form study"), ("g_fs_4756", "Color and form study"),
        ("g_fs_4786", "Color and form study"), ("g_fs_4787", "Color and form study")]),
    ("Ceramics", "A tea set, bowls and a glazed vase.", [("g_ceramics", "Tea set and bowls"), ("g_vase", "Glazed vase")]),
    ("Jewelry", "Hammered brass and copper pendants and a braided bracelet.", [
        ("g_jw93", "Hammered brass and copper pendant"), ("g_jw99", "Hammered pendant"), ("g_jw86", "Brass and copper pendants"),
        ("g_jw102", "Brass pendant with a tree"), ("g_jw96", "Brass pendant with a green stone"), ("g_jw89", "Braided copper and brass bracelet")]),
    ("PIVOT", "A flip-up loupe holder with a built-in headlight, from concept sketches and AI explorations to final renders.", [
        ("g_pivot", "PIVOT: flip-up loupe holder + headlight"), ("g_pv_concepts", "PIVOT concept sheet: lamp and lens layouts"),
        ("g_pv_line", "PIVOT line drawing"), ("g_pv_ai1", "AI rendering exploration"), ("g_pv_ai2", "AI rendering exploration, navy strap"),
        ("g_pv_r1", "PIVOT render, lens down"), ("g_pv_r2", "PIVOT render, three-quarter view"), ("g_pv_r3", "PIVOT headlight detail")]),
    ("Penguino", "A handheld gaming device, from breadboard prototypes and a printed case to the finished console.", [
        ("g_penguino", "Penguino, a handheld gaming device"), ("g_pen_plan", "Penguino planning sheet: components and layout"),
        ("g_pen_bread", "Breadboard prototype driving the screen"), ("g_pen_lcd", "Screen test on the breadboard"),
        ("g_pen_cad", "Penguino case front in CAD"), ("g_pen_print", "First printed case with the screen and controls"),
        ("g_penguino2", "Penguino electronics and controls"), ("g_pen_sprites", "Penguino title and sprite pixel art"),
        ("g_pen_final", "Penguino, finished, with the game running")]),
    ("OVO", "Packaging for a video game, from sketches and a dieline to cut-and-folded prototypes and the finished family.", [
        ("g_ovo", "OVO video game packaging"), ("g_ovo_sheet", "OVO color and form ideation sheet"), ("g_ovo_dims", "OVO dimensioned sketches"),
        ("g_ovo_dieline", "OVO dieline and logo studies"), ("g_ovo_panels", "Cut chipboard panels"), ("g_ovo3", "Building the OVO packaging"),
        ("g_ovo_proto", "Chipboard OVO prototype"), ("g_ovo_lid", "OVO lid with the logo"), ("g_ovo2", "OVO packaging family")]),
    ("Lighter", "Two lighter concepts: a CAT-themed lighter and a Nintendo lighter with a blue jet flame.", [
        ("g_lighter", "CAT lighter, close-up"), ("g_lighter2", "CAT lighter, lit"),
        ("g_lighter3", "Nintendo lighter with a blue jet flame"), ("g_lighter4", "Nintendo lighter from above")]),
    ("Rain Roller", "Rain Roller, from render to installed prototype.", [("g_rain", "Rain Roller"), ("g_rain2", "Rain Roller installed")]),
    ("Uzumaki", "A pendant lamp of wire and parchment spirals.", [("g_uzumaki", "Uzumaki: wire and parchment lamp")]),
    ("ELMER", "A wearable elephant head, from cardboard structure to finished piece.", [
        ("g_elmer", "ELMER, worn"), ("g_elmer2", "ELMER cardboard structure"), ("g_elmer3", "ELMER in progress"),
        ("g_elmer4", "ELMER in progress"), ("g_elmer5", "ELMER on a plinth")]),
    ("Handheld", "A digital photograph stitching everyday handheld objects into one pencil-like form, to show the cylinder they all share.", [
        ("g_handheld", "Handheld: everyday objects stitched into one pencil-like form"),
        ("g_handheld2", "Handheld in progress: the objects cut out and arranged"),
        ("g_hh_stack", "Handheld in progress: stacking the objects along one axis")]),
    ("Shinkansen", "Cyanotypes with Japanese rail tickets: castles, torii and temples printed in blue.", [
        ("g_shinkansen", "Shinkansen: cyanotype of Japanese castles over rail tickets"),
        ("g_shk_tests", "Cyanotype tests: flowers, leaves and a Buddha"),
        ("g_shk_prints", "Cyanotype prints of Japanese landmarks and a rail ticket"),
        ("g_shk_strip", "Long cyanotype print of torii and pagodas")]),
    ("Rowing logo", "A logo for MI Rowing, from sketches and type options to shirts.", [
        ("g_rowing", "MI Rowing logo"), ("g_rowing5", "MI Rowing logo sketches"), ("g_rowing4", "MI Rowing logo options"),
        ("g_rowing2", "MI Rowing logo on a shirt"), ("g_rowing3", "MI Rowing logo on a shirt")]),
    ("Record table", "A table for a vinyl collection and turntable, from sketches to the finished piece.", [
        ("g_record", "Record table for a vinyl collection and turntable"), ("g_record5", "Record table sketch sheet"),
        ("g_record4", "Record table parts"), ("g_record3", "Record table frame"), ("g_record2", "Record table corner")]),
]

EXTRAS = [
    ("x_fisheye", "TOOL · KEYSHOT", "Fisheye Studio",
     "A ray-optical fisheye engine for KeyShot renders. Capture a cube with the KeyShot script, warp the view with rings and pins, then animate it on a timeline.",
     "https://landonsw21.github.io/landonwarnecke.com/editor.html", "Fisheye Studio editor with a demo scene in Greige and Pomegranate"),
    ("x_perspective", "TOOL · DRAWING", "Perspective Studio",
     "A browser-based perspective drafting tool, from 1-point up to a full 360° 6-point view, with 3D model import and PNG, JPG or PDF export.",
     "perspective-studio/", "Perspective Studio drafting a two-point perspective"),
]

RESUME = {
    "education": [
        ("2024 – now", "Western Washington University", "B.S. Industrial Design [TO CONFIRM degree name] · Bellingham, WA"),
        ("2023 – 2024", "Bellevue College", "Drawing and sculpture coursework · Bellevue, WA"),
        ("2021 – 2023", "Arizona State University", "Mechanical Engineering · Tempe, AZ"),
    ],
    "experience": [
        ("2023 – 2024", "Pacific Sunwear", "Associate → Assistant Manager"),
        ("Summer 2022", "Mercer Island Thrift Store", "Sales Associate"),
        ("2019", "QFC", "Courtesy Clerk"),
    ],
    "skills": [
        ("Design + visualization", "Illustrator, Photoshop, InDesign, Premiere Pro, Affinity Suite, Figma, Vizcom"),
        ("CAD + rendering", "Rhino, Fusion 360, SketchUp, KeyShot"),
        ("Making", "Arduino, soldering, 3D printing, laser cutting, sewing"),
        ("Working style", "Problem solving, attention to detail, collaboration, adaptability"),
    ],
    "languages": "English, German",
    "activities": [
        ("2012 – 2021", "Destination Imagination", "Team problem-solving challenge; placed 2nd in the world in our division"),
        ("2017 – 2019", "High school tennis", "Captain of the JV team"),
    ],
    "interests": "Toys and games, lighting, home goods, consumer electronics, manga, chess, Pokémon, climbing",
}

CONTACT = [
    ("EMAIL", "landon.warnecke@gmail.com", "mailto:landon.warnecke@gmail.com"),
    ("LINKEDIN", "landonwarnecke.com/linkedin", "https://www.linkedin.com/in/landon-schmidt-warnecke-008637195"),
    ("INSTAGRAM", "@landons_kitchenette", "https://www.instagram.com/landons_kitchenette/"),
    ("GITHUB", "github.com/landonsw21", "https://github.com/landonsw21"),
]

# Cloudflare Turnstile site key (public). The secret lives only in the Worker's settings.
TURNSTILE_SITEKEY = "0x4AAAAAAGLgEPURgpzYe-UI"

# Vertical focus of each card image when the card is collapsed (CSS object-position y). Default 50%.
HERO_FOCUS = {"wedge": "45%", "axio": "22%", "anar": "70%", "andon": "38%", "moai": "4%", "fern": "45%", "bubble": "46%"}
