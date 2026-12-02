"""Bill of materials for the PDF (tools/make_bom.py). Prices in USD, estimates from public sources, not quotes.

Each line: (item, make, model, qty, unit, low, high, basis, source_label, url, notes).
Basis: list, distributor, reseller list, secondhand, estimate, quote required.
"""

SECTIONS = [
    ("FIXED SCANNING SYSTEM", [
        ("Terrestrial laser scanner, fixed", "FARO", "Focus Premium 150 with SCENE and power block", 13,
         29900, 21500, 31400, "reseller list", "surveyingepic.com",
         "https://surveyingepic.com/terrestrial-3d-scanner/faro-focus-premium-150-scanner",
         "<b>Justification:</b> The score counts a surface point only when an output point is within 3 mm of it, so the "
         "sensor sets the result. The Focus Premium has a ranging error of &plusmn;1 mm, a ranging noise of 0.1 mm at 10 m "
         "on white and 0.3 mm on dark grey, and an angular accuracy of 19 arcsec. From the catwalks and the roof the "
         "standoff is 15 to 40 m, where the angular term is the largest: 1.4 mm at 15 m and 3.7 mm at 40 m, mostly along "
         "the surface. The same unit measures the coded wall targets, so each scan is placed to about 1 mm with no tracker "
         "and no arm. Three units hang from the roof (R1 to R3), six stand on the 12 m catwalks (N1 to N3, S1 to S3) and "
         "four on the 6 m catwalks (E1, E2, W1, W2). They scan at the same time, and each fine scan of the 787 takes "
         "about 30 s. A scanner with several millimetres of noise costs less, but most of its points would fall outside "
         "the 3 mm band. We did not test a smaller set of units; the next test is to remove the three roof units and "
         "measure the loss on the 787.<br/><br/>"
         "<b>Price:</b> FARO sells the Focus Premium on quote. Basis: the SurveyingEpic listing for a new Focus Premium "
         "150 with SCENE and the power block. Low: Echo Surveying, $21,500 with SCENE and a tripod. High: 3D Scanner Tech, "
         "$31,400. Other sites list it at $5,750 to $8,150 without stating the condition; we do not use those prices. "
         "This line and the rover scanner are 87 % of the total, so ask an authorized reseller for a quote early."),
        ("Mains power for the fixed scanners", "FARO", "AC power supply for continuous operation", 13,
         400, 250, 600, "estimate", "estimate, see note", "",
         "The fixed units run from outlets on the catwalks and the roof, so they do not stop for a battery change. "
         "There is no public price. Estimate for a scanner power supply (engineer judgement). Confirm the part number "
         "with FARO."),
    ]),
    ("ROVER SYSTEM", [
        ("Mobile platform", "Clearpath Robotics", "Husky A200 (secondhand)", 1,
         14888, 10500, 24000, "secondhand", "ebay.com", "https://www.ebay.com/itm/186866853684",
         "<b>Justification:</b> The rover carries a fourteenth Focus Premium under the object, where the fixed units "
         "cannot see: the belly, the lower surfaces of the wings and stabilisers, and the low sides. The Husky is 0.39 m "
         "high and has a rated payload of 75 kg, so the scanner, mast and lidar are well inside its limits, and the scanner "
         "head at 0.90 m fits under the wings. Run time is 3 h nominal on the stock lead-acid battery. In the 787 run the "
         "rover made 20 stations and used about 10 % of its battery. A new Husky costs more, and the A200 matches the "
         "official Clearpath meshes that the simulation shows.<br/><br/>"
         "<b>Price:</b> Clearpath no longer sells the A200 new. Basis: a used A200 sold on eBay for $14,888 (best offer "
         "accepted). Low: a used A200 from a university lab, listed on eBay at $10,500 or best offer. High: $19,000 to "
         "$24,000 for a new Husky (robozaps.com)."),
        ("Terrestrial laser scanner on the rover", "FARO", "Focus Premium 150 with SCENE and power block", 1,
         29900, 21500, 31400, "reseller list", "surveyingepic.com",
         "https://surveyingepic.com/terrestrial-3d-scanner/faro-focus-premium-150-scanner",
         "The same model as the fixed units, so all scans have one noise model and the same target procedure. It runs on "
         "its own battery, about 4 h typical (FARO brochure). Price basis as above."),
        ("Spare scanner battery", "FARO compatible", "Power Block replacement, 14.4 V 6750 mAh (ACCS-PWR-0014)", 1,
         543, 543, 668, "distributor", "batteryweb.com",
         "https://batteryweb.com/collections/survey-test-equipment/products/faro-3d-laser-scanner-replacement-battery-144v-6750mah-li-ion",
         "Swap in for a long mission instead of waiting at the dock. Batteryweb lists it from $542.99 (regular price "
         "$667.99). A FARO original costs more; confirm the fit with the Focus Premium before you buy."),
        ("Navigation and safety lidar", "SICK", "TiM571-2050101", 1,
         2772, 2500, 2855, "distributor", "motion.com", "https://www.motion.com/products/sku/09141496",
         "<b>Justification:</b> Without it, the rover drives on wheel odometry between stations. In the simulation, 2 % "
         "odometry drift on a 70 m drive put the rover up to about 1 m off its path, and it hit a low part 7 times in the "
         "corner test. With the lidar, the rover localizes against the published hangar map to a few centimetres, looks "
         "ahead before each leg, and stops to replan if the way is blocked. The same test then had no collisions. Range "
         "25 m, 270 deg, 0.33 deg, 15 Hz, statistical error 20 mm.<br/><br/>"
         "<b>Price:</b> Motion lists the TiM571-2050101 at $2,772; a later listing shows $2,855 with a surcharge. "
         "Low: eBay, $2,500 or best offer."),
        ("Autonomous charging", "Clearpath Robotics / WiBotic", "Husky UGV Wireless Charging Kit", 1,
         5000, 3000, 8000, "quote required", "Clearpath store",
         "https://store.clearpathrobotics.com/products/husky-ugv-wireless-charging-kit",
         "The rover charges at its dock with nobody there, so a run stays fully autonomous. Clearpath shows the kit with no "
         "price. Basis: other robot charging docks list at $995 (Hello Robot Stretch dock) to $4,800 (Deep Robotics Lynx "
         "dock). The range is wide by design."),
        ("Scanner mast", "Custom fabrication", "Aluminium extrusion mast and FARO mounting plate", 1,
         800, 500, 1500, "estimate", "estimate, see note", "",
         "Holds the scanner head at 0.90 m on the Husky top plate. Estimate for a one-off part (engineer judgement). "
         "Replace it with a quote from a fabricator."),
    ]),
    ("COMPUTE AND NETWORKING", [
        ("Processing workstation", "Various", "Tower workstation, 16-core CPU, 128 GB RAM, 4 TB NVMe", 1,
         4500, 3000, 6000, "estimate", "estimate, see note", "",
         "Runs registration, merging and the output. A 787 scan at standard density has about 100 million points, so "
         "the merge needs the 128 GB. Estimate from typical retail prices for these parts (engineer judgement)."),
        ("Industrial Ethernet switch", "Various", "DIN-rail managed switch with 10G SFP+ uplinks", 1,
         1200, 360, 2000, "estimate", "zoro.com", "https://www.zoro.com",
         "Connects the 13 fixed scanners and the workstation. Same item and basis as in GMR's sample BOM: an unbranded "
         "industrial 10G switch at $358.99 and a managed industrial switch at $1,389.99."),
        ("Network cabling", "Various", "Cat6 cable to 13 scanner positions, about 600 m, with terminations", 1,
         1500, 800, 3000, "estimate", "estimate, see note", "",
         "Cable runs along the catwalks and up to the roof hangers. Estimate for materials (engineer judgement)."),
        ("Hangar Wi-Fi access point", "Moxa", "AWK-3131A-US (or equivalent industrial AP)", 1,
         1000, 700, 1500, "estimate", "estimate, see note", "",
         "High on a wall, with a line of sight to the floor for the rover. Estimate in the same price class as the "
         "AWK-1137C client."),
        ("Rover Wi-Fi client", "Moxa", "AWK-1137C-US", 1,
         663, 663, 800, "distributor", "zoro.com", "https://www.zoro.com",
         "Links the rover and its scanner to the hangar network. Zoro, $662.99."),
    ]),
    ("SAFETY AND CALIBRATION", [
        ("Wireless emergency stop", "FORT Robotics (or equivalent)", "Wireless E-Stop", 1,
         1500, 350, 3000, "quote required", "automate.org", "https://www.automate.org",
         "Lets the crew stop the rover from anywhere in the hangar. The Husky also has an e-stop button on its body. "
         "There is no public price. Same basis as GMR's sample BOM: a wired e-stop kit at $350 and a remote e-stop "
         "add-on at $1,320."),
        ("Registration targets", "Printed in house", "Coded checkerboard targets on aluminium composite, 0.6 m, 160 pieces", 1,
         2400, 1600, 4000, "estimate", "estimate, see note", "",
         "On the four inner walls at 2, 9, 15 and 18.5 m, one every 8 m. Every scanner fits its pose to the targets it "
         "sees. Targets are not sensors (FAQ). Estimate for prints and panels (engineer judgement)."),
        ("Target survey", "Survey contractor", "Total-station survey of the 160 target centres, 1 day", 1,
         3000, 2000, 6000, "estimate", "estimate, see note", "",
         "Gives the target coordinates that the pipeline uses. The simulation assumes 0.7 mm survey error. Do it once at "
         "installation and again if a wall panel is replaced."),
    ]),
    ("INTEGRATION AND FABRICATION", [
        ("Roof hanger", "Custom fabrication", "Steel drop rod with beam clamps and inverted FARO mount", 3,
         1500, 1000, 3000, "estimate", "estimate, see note", "",
         "Hangs a scanner upside down 3.5 m below the ridge and above the crane, so its blind cone points at the roof. "
         "Estimate for a one-off part. A structural engineer must check the roof attachment."),
        ("Catwalk bracket", "Custom fabrication", "Steel cantilever bracket clamped to the guardrail posts", 10,
         800, 500, 1500, "estimate", "estimate, see note", "",
         "Holds the scanner 0.5 m inside the guardrail and above it, so the rail does not block the view down. Estimate "
         "for a one-off part (engineer judgement)."),
        ("Installation", "Installer", "Lift rental and two technicians, 2 days", 1,
         4000, 2500, 7000, "estimate", "estimate, see note", "",
         "Mounts the 13 scanners, the brackets, the hangers and the targets, and runs the cables. Estimate for a service "
         "visit (engineer judgement); replace it with a quote."),
    ]),
]
