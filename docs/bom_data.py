"""Bill of materials for the PDF (tools/make_bom.py). Prices in US dollars from public listings.

Each line: (item, make, model, qty, unit, low, high, basis, source_label, url, notes).
Basis: list, distributor, reseller list, secondhand, estimate, quote required.
"""

SECTIONS = [
    ('FIXED SCANNING SYSTEM', [
        ('Terrestrial laser scanner, fixed',
         'FARO',
         'Focus Premium 150 with SCENE and power block',
         13,
         29900,
         21500,
         31400,
         'reseller list',
         'surveyingepic.com',
         'https://surveyingepic.com/terrestrial-3d-scanner/faro-focus-premium-150-scanner',
         '<b>Justification:</b> The score counts a surface point only when an output point is within 3 mm of it, so the '
         'sensor sets the result. The Focus Premium has a ranging error of &plusmn;1 mm, a ranging noise of 0.1 mm at 10 m '
         'on white and 0.3 mm on dark grey, and an angular accuracy of 19 arcsec. From the catwalks and the roof the '
         'standoff is 15 to 40 m, where the angular term is the largest: 1.4 mm at 15 m and 3.7 mm at 40 m, mostly along the '
         'surface. The same unit measures the coded wall targets, so each scan is placed to about 1 mm with no tracker and '
         'no arm. Three units hang from the roof (R1 to R3), six stand on the 12 m catwalks (N1 to N3, S1 to S3) and four on '
         'the 6 m catwalks (E1, E2, W1, W2). They scan at the same time, and each fine scan of the 787 takes about 30 s. A '
         'scanner with several millimetres of noise costs less, but most of its points would fall outside the 3 mm band. A test on the '
         '787 without the three roof units shows what they add: coverage within 10 mm fell from 98.2 % to 91.3 %, and on '
         'the upward-facing surfaces (the top of the fuselage and wings, about a third of the area) from 98.5 % to 78.4 %. '
         'Within 3 mm, the overall figure fell from 56.7 % to 52.1 %. The catwalk units see those surfaces only at a '
         'shallow angle, so the roof units stay in the design.<br/><br/><b>Price:</b> FARO sells the Focus Premium through authorized resellers and lists no public price. The '
         'budget price comes from the SurveyingEpic listing for a new Focus Premium 150 with SCENE software and the power '
         'block. Other listings run from $21,500 at Echo Surveying (with SCENE and a tripod) to $31,400 at 3D Scanner Tech. '
         'Some sites show $5,750 to $8,150, but they do not state whether the unit is new or used, so the BOM leaves them '
         'out. The FARO scanners are 88 % of the total, so a reseller quote is the first step before ordering.'),
        ('Mains power for the fixed scanners',
         'FARO',
         'AC power supply for continuous operation',
         13,
         250,
         24,
         400,
         'estimate',
         'ebay.com',
         'https://www.ebay.de/itm/186400874965',
         'The fixed units run from outlets on the catwalks and the roof, so they do not stop for a battery change. FARO does '
         'not list a price for a continuous-power supply for the Focus. Low: an original FARO power supply for the Focus '
         'charger base sells used on eBay for about $24. A Focus battery charger sells for $251 on eBay. The line uses $250 per '
         'unit until FARO confirms the part. FARO warns that a third-party supply can void the warranty, so buy the FARO '
         'part.'),
    ]),
    ('ROVER SYSTEM', [
        ('Mobile platform',
         'Clearpath Robotics',
         'Husky A200 (secondhand)',
         1,
         14888,
         10500,
         24000,
         'secondhand',
         'ebay.com',
         'https://www.ebay.com/itm/186866853684',
         '<b>Justification:</b> The rover carries a fourteenth Focus Premium under the object, where the fixed units cannot '
         'see: the bottom of the fuselage, the undersides of the wings and tail, and the lowest parts of the sides. The Husky is 0.39 m high and '
         'has a rated payload of 75 kg, so the scanner, mast and lidar are well inside its limits, and the scanner head at '
         '0.90 m fits under the wings. Run time is 3 h nominal on the stock lead-acid battery. In the 787 run the rover made '
         '20 stations and used about 10 % of its battery. A new Husky costs more, and the A200 matches the official '
         'Clearpath meshes that the simulation shows.<br/><br/><b>Price:</b> Clearpath no longer sells the A200 new. Basis: '
         'a used A200 sold on eBay for $14,888 (best offer accepted). Low: a used A200 from a university lab, listed on eBay '
         'at $10,500 or best offer. High: $19,000 to $24,000 for a new Husky (robozaps.com).'),
        ('Terrestrial laser scanner on the rover',
         'FARO',
         'Focus Premium 150 with SCENE and power block',
         1,
         29900,
         21500,
         31400,
         'reseller list',
         'surveyingepic.com',
         'https://surveyingepic.com/terrestrial-3d-scanner/faro-focus-premium-150-scanner',
         'The same model as the fixed units, so all scans have one noise model and the same target procedure. It runs on its '
         'own battery, about 4 h typical (FARO brochure). Price basis as above.'),
        ('Spare scanner battery',
         'FARO compatible',
         'Power Block replacement, 14.4 V 6750 mAh (ACCS-PWR-0014)',
         1,
         543,
         543,
         668,
         'distributor',
         'batteryweb.com',
         'https://batteryweb.com/collections/survey-test-equipment/products/faro-3d-laser-scanner-replacement-battery-144v-6750mah-li-ion',
         'Swap in for a long mission instead of waiting at the dock. Batteryweb lists it from $542.99 (regular price '
         '$667.99). A FARO original costs more; confirm the fit with the Focus Premium before you buy.'),
        ('Rover 3-D navigation lidar',
         'Ouster',
         'OS0-32 (32 beams, 90 deg vertical)',
         1,
         6000,
         2172,
         7500,
         'manufacturer',
         'businesswire.com (Ouster)',
         'https://www.businesswire.com/news/home/20200106005289/en/Ouster-Releases-New-Ultra-Wide-View-OS0-Lidar',
         '<b>Justification:</b> Without a lidar, the rover drives on wheel odometry between stations. In the simulation, 2 % '
         'odometry drift on a 70 m drive put the rover up to about 1 m off its path, and it hit a low part 7 times in the '
         'corner test. A 2-D lidar was tried first, but it sees one slice at its mounting height, and the rover with '
         'its scanner mast is 1.05 m tall, so a wing or an engine hanging between 0.5 and 1.1 m would be missed. The OS0 '
         'sees 90 deg vertically, so it covers the whole height of the rover. It localizes the rover against the hangar map '
         'to a few centimetres, looks ahead before each leg, and stops to replan if the way is blocked. Clearpath lists the '
         'Ouster OS0, OS1 and OS2 as supported 3-D lidar accessories and installs the ROS driver when it ships one on a '
         'robot. Range 0.3 to 45 m (15 m at 10 % reflectivity), 360 x 90 deg, 17 W. It is not a certified safety scanner; '
         'the rover runs alone in a closed hangar.<br/><br/><b>Price:</b> Ouster launched the OS0-32 at $6,000. Low: a new '
         'unit on eBay at $2,171.89. High: an allowance for a current reseller price with mount and cable.'),
        ('Autonomous charging',
         'Clearpath Robotics / WiBotic',
         'Husky UGV Wireless Charging Kit',
         1,
         4800,
         995,
         8000,
         'quote required',
         'maverickdrone.com',
         'https://www.maverickdrone.com/products/charging-dock-s10-pro',
         'The rover charges at its dock with nobody there, so a run stays fully autonomous. The kit has a WiBotic '
         "transmitter in a weatherproof station, a receiver and mounts for the Husky, 300 W maximum. Clearpath's store shows "
         'no price. Basis: the closest priced autonomous charging dock for a field robot, the Deep Robotics Lynx dock, '
         '$4,800. Low: Hello Robot Stretch dock, $995. Ask Clearpath for a quote.'),
        ('Scanner mast',
         'Custom fabrication',
         'Aluminium extrusion mast and FARO mounting plate',
         1,
         250,
         150,
         500,
         'estimate',
         'zoro.com',
         'https://zoro.com/8020-extrusion-15s-72-in-l-15-in-w-3-in-h-1530-72/i/G2654513',
         '80/20 1530 aluminium extrusion, cut to about 0.4 m, with a top plate and the FARO quick-mount adapter, on the '
         'Husky top plate. The extrusion costs about $1.50 to $1.90 per inch (Zoro lists a 72 in bar at $115.99; Steiner '
         'Electric a 97 in bar at $144.53). The plates, brackets and adapter make up the rest (estimate).'),
    ]),
    ('COMPUTE AND NETWORKING', [
        ('Processing workstation',
         'Dell',
         'Precision 3680 Tower, upgraded to 128 GB DDR5 and a 4 TB NVMe drive',
         1,
         3250,
         3250,
         4500,
         'list',
         'dell.com',
         'https://dell.com/en-us/shop/desktop-computers/precision-3680-tower-workstation/spd/precision-t3680-workstation/s001dpt3680mtus_vp',
         'Runs registration, merging and the output. A 787 scan at standard density has about 100 million points, so the '
         'merge needs the 128 GB. Basis: Dell lists the Precision 3680 from $1,129; a 128 GB (2 x 64 GB) DDR5 kit is '
         '$1,494.99 at Newegg (Corsair Vengeance) and a 4 TB WD_BLACK SN850X is $619.99 at Newegg. High: a faster CPU and a '
         '$2,216.99 memory kit. Memory prices are volatile at the time of writing.'),
        ('Industrial Ethernet switch',
         'Linovision',
         'POE-SW716GM-10G, 16-port gigabit, 4 x 10G SFP+, DIN rail, L3 managed',
         1,
         649,
         599,
         820,
         'list',
         'linovision.com',
         'https://global.linovision.com/products/poe-sw716gm-10g',
         'Connects the 13 fixed scanners and the workstation; the 10G uplink carries the scan data to the workstation. '
         'Linovision lists it at $649 (earlier listing) and $599 (back-order). High: the EU store price of EUR 749.99 with '
         'duties, about $820. A non-PoE version or a Moxa / Kyland switch with the same ports is also suitable; those are '
         'sold on quote.'),
        ('Network cabling',
         'Various',
         'Shielded outdoor Cat6, two 1000 ft boxes, with connectors',
         1,
         800,
         600,
         1190,
         'distributor',
         'homedepot.com',
         'https://www.homedepot.com/p/Micro-Connectors-Inc-Micro-Connectors-1000-ft-Blue-Solid-Shielded-STP-CAT6-Outdoor-UV-Resistant-Bulk-Ethernet-Cable-TR4-560BL-OUT/307835315',
         'About 600 m of cable along the catwalks and up to the roof hangers, so two 1000 ft boxes. Home Depot lists '
         'shielded outdoor Cat6 at $250.87 to $468.62 per box. Basis: two boxes at $323.99 plus about $150 for shielded '
         'connectors and patch panel parts (estimate).'),
        ('Hangar Wi-Fi access point',
         'Moxa',
         'AWK-3131A-US',
         1,
         1411,
         1209,
         1478,
         'distributor',
         'digikey.com',
         'https://www.digikey.com/en/products/detail/icomtech-inc/AWK-3131A-US/15198169',
         'Mounted high on a wall so the rover has a clear signal anywhere on the floor. DigiKey lists it at $1,411 (Newegg $1,410). Low: '
         'Industrial Networking, $1,209.31. High: the -40 to 75 deg C version (-T), $1,478.18.'),
        ('Rover Wi-Fi client',
         'Moxa',
         'AWK-1137C-US',
         1,
         663,
         663,
         800,
         'distributor',
         'zoro.com',
         'https://zoro.com/moxa-80211n-wireless-client-us-band-0-to-60c-awk-1137c-us/i/G4842637',
         'Links the rover and its scanner to the hangar network. Zoro lists the AWK-1137C-US at $662.99 (Zoro # G4842637). '
         'High: allowance for the wide-temperature -T version and antennas.'),
    ]),
    ('SAFETY AND CALIBRATION', [
        ('Wireless emergency stop',
         'FORT Robotics (or equivalent)',
         'Wireless E-Stop',
         1,
         1320,
         22,
         3000,
         'quote required',
         'store.eddyfi.com',
         'https://store.eddyfi.com/optional-remote-emergency-stop-probottm.html',
         'Lets the crew stop the rover from anywhere in the hangar. The Husky also has an e-stop button on its body. FORT '
         'sells its Wireless E-Stop on quote (Clearpath stocks it as a kit). Basis: the closest priced remote e-stop for a '
         "mobile robot, Eddyfi's optional remote e-stop for the Probot, $1,320. Low: a wired e-stop control station at the dock, from $22 (AutomationDirect). High: a SIL 3 "
         'handheld with a vehicle safety controller (estimate).'),
        ('Registration targets',
         'Printed in house',
         'Coded checkerboard targets printed on 24 x 24 in aluminium composite, 160 pieces',
         1,
         5280,
         4640,
         7200,
         'list',
         'easysigns.com',
         'https://www.easysigns.com/products/details/aluminum-composite-panel-signs',
         'On the four inner walls at 2, 9, 15 and 18.5 m, one every 8 m. Every scanner fits its pose to the targets it sees. '
         'Targets are not sensors (FAQ). Easysigns lists aluminium composite signs from $8.27 per square foot, so a 24 x 24 '
         'in panel is about $33 and 160 panels are $5,280. Low: 4OVER4 starts at $29 per panel. High: $45 per panel for a '
         'matte, non-reflective print (estimate).'),
        ('Target survey',
         'Survey contractor',
         'Total-station survey of the 160 target centres, 1 day',
         1,
         2500,
         1100,
         4000,
         'estimate',
         'contractor cost guide',
         'https://partner.kurlon.com/news/cost-to-hire-a-surveyor-2026-8211-adnan-painting-and-remodeling.html',
         'Gives the target coordinates that the pipeline uses; the simulation assumes 0.7 mm survey error. One day for a '
         'two-person crew with a total station. Basis: a contractor cost guide gives $60 to $180 per hour per crew member '
         'and $150 to $400 for the total station. 2 people x 9 h x $120 plus $275 is about $2,500. The source is weak; get a '
         'quote from a local survey firm. Do the survey again if a wall panel is replaced.'),
    ]),
    ('INTEGRATION AND FABRICATION', [
        ('Roof hanger',
         'Custom fabrication',
         'Unistrut P1000 drop with beam clamps and inverted FARO mount',
         3,
         1000,
         600,
         2000,
         'estimate',
         'crescentelectric.com',
         'https://www.crescentelectric.com/product/123028/p1000-10gr-deep-solid-strut-channel-10-ft-x-1-58-inch-x-1-58-inch-green-steel-12-gauge',
         'Hangs a scanner upside down 3.5 m below the ridge and above the crane, so its blind cone points at the roof. Two '
         '10 ft P1000 channels are $50 (Crescent Electric, $4.99 per foot) to $114 (Elliott Electric) each. The beam clamps, '
         'bracing and the machined inverted mount make up most of the cost (estimate). A structural engineer must '
         'check the roof attachment.'),
        ('Catwalk bracket',
         'Custom fabrication',
         'Unistrut P1000 cantilever clamped to the guardrail posts',
         10,
         400,
         250,
         800,
         'estimate',
         'crescentelectric.com',
         'https://www.crescentelectric.com/product/123028/p1000-10gr-deep-solid-strut-channel-10-ft-x-1-58-inch-x-1-58-inch-green-steel-12-gauge',
         'Holds the scanner 0.5 m inside the guardrail and above it, so the rail does not block the view down. One 10 ft '
         'P1000 channel ($50 to $114), post clamps and fittings, and a FARO mounting plate (estimate for the '
         'fittings and plate).'),
        ('Installation',
         'Installer',
         '100 ft boom lift for 1 week and two technicians for 3 days',
         1,
         8700,
         5500,
         12400,
         'estimate',
         'dozr.com',
         'https://dozr.com/blog/boom-lift-rental-cost',
         'The roof scanners are at 27.5 m and the highest targets at 18.5 m, so a scissor lift is too short; this needs a '
         '100 ft boom lift. Rental guides give $2,600 to $4,800 per week for the 100 to 125 ft class, plus $50 to $400 for '
         'delivery. Labour: 2 technicians x 3 days x 8 h = 48 h at $60 to $150 per hour billed (commercial electricians earn '
         '$21 to $50 per hour, Housecall Pro). Basis: $3,700 lift, $200 delivery, 48 h at $100. Replace it with quotes from '
         'a rental company and an installer.'),
    ]),
]
