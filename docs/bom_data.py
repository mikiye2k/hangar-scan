"""Bill of materials data for the PDF (tools/make_bom.py). Prices in USD, estimates from public
sources, not quotes. Each line: (item, make_model, qty, unit, low, high, basis, source_label, source_url, notes)."""

FARO_JUST = (
    "<b>Justification:</b> The challenge counts a surface point as covered only when an output point lies within 3 mm "
    "of it. That needs survey-grade range and angle accuracy from tens of metres away: the Focus Premium lists "
    "&plusmn;1 mm ranging error, 0.1&ndash;0.3 mm ranging noise at 10 m, 19 arcsec angular accuracy and about 2 mm 3D "
    "accuracy at 10 m. Each unit also measures the coded wall targets, so its own pose is known to about 1 mm (rule 8) "
    "with no tracking system. Fixed units have no joints to move and scan in parallel, so the 787 is fully scanned in "
    "24 min (GMR sample: 312 min). In simulation this design gives 56.8 % coverage within 3 mm on the 787 (GMR "
    "sample: 0.13 %). A cheaper scanner with several-mm noise would put most points outside the 3 mm band; fewer units "
    "would leave the tops and the nose/tail ends at grazing angles. The 14 FARO units are about 87 % of the total. "
    "<b>Price:</b> reseller listings for a new Focus Premium 150 with SCENE and power block; FARO sells via quote, so "
    "confirm with an authorized reseller. Secondhand Focus units would lower this line further."
)

SECTIONS = [
    ("SCANNING", [
        ("Terrestrial laser scanner, fixed (roof hangers R1-R3, 12 m catwalk N1-N3/S1-S3, 6 m catwalk E1/E2/W1/W2)",
         "FARO Focus Premium 150 (scanner, SCENE, power block)", 13, 29900, 21500, 31400, "reseller list",
         "surveyingepic.com", "https://surveyingepic.com/terrestrial-3d-scanner/faro-focus-premium-150-scanner",
         FARO_JUST + " Low: Echo Surveying $21,500 (with SCENE and tripod, echosurveying.com). High: 3D Scanner Tech "
         "$31,400 (3dscannertech.com)."),
        ("Terrestrial laser scanner on the rover (M1)", "FARO Focus Premium 150 (same as above)", 1, 29900, 21500, 31400,
         "reseller list", "surveyingepic.com", "https://surveyingepic.com/terrestrial-3d-scanner/faro-focus-premium-150-scanner",
         "Same product, so all scans share one noise model and one calibration. It scans the belly, the lower wing and "
         "stabiliser surfaces and the low sides that the fixed units see only at grazing angles. Battery about 4 h "
         "(FARO brochure); the rover returns to its dock to charge when needed (rule 3)."),
        ("2-D navigation and safety lidar on the rover", "SICK TiM571-2050101", 1, 2772, 2500, 2855, "distributor",
         "motion.com", "https://www.motion.com/products/sku/09141496",
         "Localizes the rover against the hangar map to a few cm while it drives and sees obstacles at 0.28 m height, so "
         "the rover stops and replans before it can touch the object. 25 m range, 270 deg, 0.33 deg, 15 Hz. In the edge-case "
         "test of a low part in a corner it removed 7 of 7 collisions. Low: eBay $2,500 or best offer. High: Motion $2,855."),
    ]),
    ("ROVER", [
        ("Mobile platform", "Clearpath Robotics Husky A200 (secondhand)", 1, 14888, 10500, 24000, "used",
         "ebay.com listings", "https://www.ebay.com/itm/186866853684",
         "Carries the FARO at 0.90 m under the wings and fuselage. 75 kg payload against about 10 kg of scanner, mast "
         "and lidar, 1 m/s, 3 h nominal run time (Clearpath manual; UMD). The A200 matches Clearpath's official 3-D "
         "meshes used in the simulation. Point estimate: a used A200 sold on eBay for $14,888; low: another used A200 listed at $10,500 or best offer (ebay.com/itm/186866853684, ebay.ca/itm/204411051256). High: new Husky $19,000-24,000 (robozaps.com)."),
        ("Autonomous charging dock", "Clearpath Husky UGV Wireless Charging Kit (WiBotic)", 1, 5000, 3000, 8000,
         "quote required", "store.clearpathrobotics.com", "https://store.clearpathrobotics.com/products/husky-ugv-wireless-charging-kit",
         "Lets the rover charge without a person, so the run stays fully autonomous (rule 10). Clearpath lists the kit "
         "without a public price. Basis: comparable robot charging docks list at $995 (Hello Robot) to $4,800 "
         "(Deep Robotics Lynx); the range is wide by design."),
        ("Scanner mast and FARO mounting plate", "Custom aluminium extrusion mast, FARO quick-mount adapter", 1, 800, 500, 1500,
         "estimate", "estimate, see note", "",
         "Holds the scanner head at 0.90 m on the Husky top plate. Engineer judgement for a one-off part; replace with a "
         "fabricator quote."),
        ("Rover Wi-Fi client", "Moxa AWK-1137C-US", 1, 663, 663, 800, "distributor", "zoro.com",
         "https://www.zoro.com", "Links the rover and its scanner to the hangar network. Same part and price as GMR's sample BOM."),
        ("Wireless emergency stop", "FORT Robotics Wireless E-Stop (or equivalent)", 1, 1500, 350, 3000, "quote required",
         "automate.org", "https://www.automate.org",
         "Lets the crew stop the rover from anywhere in the hangar. The Husky also has its own e-stop button."),
    ]),
    ("MOUNTS AND STRUCTURES", [
        ("Roof hanger for an inverted scanner (R1-R3)", "Custom steel drop rod with beam clamps and inverted FARO mount", 3, 1500, 1000, 3000,
         "estimate", "estimate, see note", "",
         "Hangs a scanner upside down 3.5 m below the roof ridge, above the crane, so its blind cone points at the roof. "
         "Engineer judgement for a one-off part; a structural engineer checks the roof attachment."),
        ("Catwalk cantilever bracket (N1-N3, S1-S3, E1, E2, W1, W2)", "Custom steel bracket clamped to the guardrail posts", 10, 800, 500, 1500,
         "estimate", "estimate, see note", "",
         "Holds each scanner 0.5 m inside the guardrail and above it, so the rail does not block the view down. "
         "Engineer judgement."),
        ("Coded survey targets", "Printed coded checkerboard targets on aluminium composite, 0.6 m", 160, 15, 10, 25,
         "estimate", "estimate, see note", "",
         "On the four inner walls at 2, 9, 15 and 18.5 m, every 8 m. Every scanner fits its pose to the targets it sees. "
         "Not sensors (FAQ). Estimate for prints and panels."),
        ("Target survey", "Total-station survey of the 160 target centres (service, 1 day)", 1, 3000, 2000, 6000,
         "estimate", "estimate, see note", "",
         "Gives the surveyed target coordinates the pipeline uses (about 0.7 mm). Done once at installation."),
        ("Installation", "Lift rental and two technicians, 2 days", 1, 4000, 2500, 7000, "estimate", "estimate, see note", "",
         "Mounts the 13 scanners, brackets and targets, and runs the cables. Engineer judgement."),
    ]),
    ("POWER, COMPUTE AND NETWORK", [
        ("Scanner mains power", "FARO AC power supply for continuous operation", 13, 400, 250, 600, "estimate",
         "estimate, see note", "",
         "The fixed scanners run from catwalk and roof outlets, so they never stop for a battery change. Estimate; "
         "confirm the part with FARO."),
        ("Processing workstation", "Tower workstation, 16-core CPU, 128 GB RAM, 4 TB NVMe", 1, 4500, 3000, 6000, "estimate",
         "estimate, see note", "",
         "Runs the pipeline: registration, merging and the 100 M-point output. 128 GB RAM for the merge at standard "
         "density. Estimate from typical retail prices."),
        ("Industrial switch", "DIN-rail managed switch with 10G SFP+ uplinks", 1, 1200, 360, 2000, "estimate", "zoro.com",
         "https://www.zoro.com", "Connects the 13 fixed scanners. Same basis as GMR's sample BOM."),
        ("Hangar Wi-Fi access point", "Moxa AWK-3131A-US (or equivalent)", 1, 1000, 700, 1500, "estimate",
         "estimate, see note", "", "High on the wall, with line of sight to the floor for the rover."),
        ("Network cabling", "Cat6 cable to 13 scanner positions (about 600 m) with terminations", 1, 1500, 800, 3000,
         "estimate", "estimate, see note", "", "Estimate for materials."),
    ]),
]
