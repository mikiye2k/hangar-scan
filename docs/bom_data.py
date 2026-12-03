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
         'out. The FARO scanners are 82 % of the total, so a reseller quote is the first step before ordering.'),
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
         'The fixed units run from outlets on the catwalks and the roof, so they never stop for a battery change. FARO '
         'lists no price for a continuous-power supply for the Focus. The budget figure of $250 per unit follows the Focus'
         ' battery charger, which sells for $251 on eBay, and stays in place until FARO confirms the part. The lowest '
         'price seen is $24 for a used original FARO power supply for the charger base, also on eBay. The $400 high end is'
         ' an allowance. FARO warns that a third-party supply can void the warranty, so the BOM assumes the FARO part.'),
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
         "<b>Justification:</b> The Husky takes the rover's FARO under the object, where no fixed scanner can see: the "
         'bottom of the fuselage, the undersides of the wings and tail, and the lowest parts of the sides. It is 0.39 m '
         'tall and rated for 75 kg, so the scanner, mast and lidars are well within its limits, and the scanner head at '
         '0.90 m clears the wings. In the 787 run it stopped at 20 spots and used about 10 % of its battery. The A200 is '
         "also the robot that Clearpath's official 3D models show, so the simulation viewer uses the real "
         'robot.<br/><br/>The disadvantage is run time: about 3 h on the standard lead-acid battery. For this reason, the '
         'rover checks its battery before every stop and charges at its dock when it needs to.<br/><br/><b>Price:</b> '
         'Clearpath no longer sells the A200 new. The budget figure is a used A200 that sold on eBay for $14,888 with a '
         'best offer accepted. A used university lab unit listed on eBay at $10,500 sets the low end, and a new Husky at '
         '$19,000 to $24,000 (robozaps.com) sets the high end.'),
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
         '<b>Justification:</b> The same FARO Focus Premium as the fixed scanners, held at 0.90 m on the mast. One model '
         'everywhere means every scan has the same accuracy, uses the same target method and shares one set of spare '
         'parts. A cheaper mobile scanner would be noisier, and its belly scans would no longer match the rest of the '
         'cloud.<br/><br/>The disadvantage is that it has its own battery, about 4 h (FARO brochure), separate from the '
         "Husky's. For this reason, the battery check covers both, and a spare battery is on the next "
         'line.<br/><br/><b>Price:</b> The same as the fixed scanner line above.'),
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
         "<b>Justification:</b> A second battery for the rover's FARO. Swapping it in is quick, so a long scan does not "
         'have to stop while the scanner charges at the dock.<br/><br/>The disadvantage is that a person has to make the '
         'swap. For this reason, a fully hands-off run still charges at the dock, and the spare is for long jobs with a '
         'crew on site.<br/><br/><b>Price:</b> Batteryweb sells it for $542.99, down from a regular price of $667.99, '
         'which sets the high end. A FARO original costs more; check with FARO that it fits the Focus Premium before '
         'buying.'),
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
         '<b>Justification:</b> The OS0-32 sees 360 deg around and 90 deg up and down, out to 45 m (15 m on dark surfaces '
         "with 10 % reflectivity), at 17 W. That covers the rover's full 1.05 m height, so a wing or engine hanging "
         "between 0.5 and 1.1 m is seen before the rover reaches it. It tracks the rover's position against the hangar map"
         ' to within a few centimetres, checks the path before each drive, and stops to find a new path if something is in'
         ' the way. Without it, the rover counts wheel turns between stops; in the simulation that drifted 2 % on a 70 m '
         'drive, put the rover up to 1 m off its path, and caused 7 hits in the corner test. A 2-D lidar sees only one '
         'flat slice at its own height and would miss those overhangs. Clearpath sells the OS0 as a 3-D lidar add-on and '
         'installs its software when it ships one on a robot.<br/><br/>The disadvantage is that it is not a certified '
         'safety device. For this reason, the SICK nanoScan3 in Safety and Calibration handles stopping for '
         'people.<br/><br/><b>Price:</b> Ouster launched the OS0-32 at $6,000, and that is the budget figure. A new unit '
         'on eBay at $2,171.89 sets the low end, and $7,500 allows for a current reseller price with the mount and cable.'),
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
         '<b>Justification:</b> The WiBotic kit charges the rover at its dock with no plug and nobody there, at up to 300 '
         'W. It has a transmitter in a weatherproof station, a receiver and mounts for the Husky. The rover drives in, '
         'charges and goes back to work, so a long run stays hands-off. A plug-in charger would need a person every '
         'time.<br/><br/>The disadvantage is that Clearpath does not show a price for the kit. For this reason, the budget'
         ' uses the closest dock with a public price, and Clearpath has to quote the real kit.<br/><br/><b>Price:</b> The '
         'Deep Robotics Lynx dock at $4,800 is the budget figure. The Hello Robot Stretch dock at $995 sets the low end, '
         'and $8,000 is an allowance at the high end.'),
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
         '<b>Justification:</b> A 0.4 m piece of 80/20 1530 aluminium extrusion bolted to the Husky top plate, with a top '
         'plate and the FARO quick-mount adapter. It puts the scanner head at 0.90 m, high enough to see the belly at a '
         'good angle and low enough to fit under the wings. A taller mast would see more but would sway more when the '
         'rover stops.<br/><br/>The disadvantage is that it is a custom part. For this reason, it uses standard extrusion '
         'and a stock adapter, so any machine shop can build it.<br/><br/><b>Price:</b> The extrusion costs about $1.50 to'
         ' $1.90 per inch: Zoro lists a 72 in bar at $115.99 and Steiner Electric a 97 in bar at $144.53. The plates, '
         'brackets and adapter make up the rest of the $250, an estimate.'),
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
         'This computer puts all the scans together and writes the final file. A full 787 scan at standard quality has '
         'about 100 million points, so it needs 128 GB of memory. The $3,250 is built from parts: Dell lists the Precision 3680 from $1,129, a 128 GB (2 x'
         ' 64 GB) DDR5 kit is $1,494.99 at Newegg (Corsair Vengeance), and a 4 TB WD_BLACK SN850X is $619.99 at Newegg. A '
         'faster CPU and a $2,216.99 memory kit bring it to $4,500.'),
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
         'Wires the 13 fixed scanners to the workstation. Its fast 10G port carries the scan data to the workstation. '
         'Linovision lists it at $649, and a back-order listing shows $599. The EU store sells it for EUR 749.99, about '
         '$820 with duties, which sets the high end. A non-PoE version or a Moxa or Kyland switch with the same ports '
         'would also work, but those are sold on quote.'),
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
         'About 600 m of cable runs along the catwalks and up to the roof scanners, so the job needs two 1000 ft boxes. '
         'Home Depot lists shielded outdoor Cat6 at $250.87 to $468.62 per box. The $800 is two boxes at $323.99 plus '
         'about $150 for shielded connectors and patch panel parts, which is an estimate.'),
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
         'Mounted high on a wall so the rover gets a strong signal anywhere on the floor. DigiKey lists it at $1,411, and '
         'Newegg at $1,410. Industrial Networking has it for $1,209.31. The wide-temperature version (-T, -40 to 75 deg C)'
         ' costs $1,478.18 and sets the high end.'),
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
         'Connects the rover and its scanner to the hangar Wi-Fi. Zoro lists the AWK-1137C-US at $662.99 (Zoro # G4842637).'
         ' The $800 high end allows for the wide-temperature -T version and antennas.'),
        ('Workstation backup power',
         'APC',
         'Smart-UPS SMT1500C, 1500 VA / 1000 W, tower, 120 V',
         1,
         789,
         733,
         950,
         'distributor',
         'fullcompass.com',
         'https://www.fullcompass.com/prod/545836-american-power-conversion-smt1500c-1500va-120v-ups-tower-with-smartconnect',
         'Keeps the workstation and the network switch running through a short power cut, so a 25-minute merge is not lost'
         ' and the PLY is not left half written. Full Compass lists it at $789. CDW has it on sale at $732.99, which sets '
         'the low end, and Office Depot lists it at $949.99, which sets the high end.'),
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
         'sells its Wireless E-Stop on quote, and Clearpath stocks it as a kit. The budget figure of $1,320 comes from the'
         " closest remote e-stop for a mobile robot with a public price, the optional remote e-stop for Eddyfi's Probot. A"
         ' wired e-stop station at the dock costs from $22 at AutomationDirect, which sets the low end. A SIL 3 handheld '
         'with a vehicle safety controller would cost about $3,000, an estimate.'),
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
         'On the four inner walls at 2, 9, 15 and 18.5 m, one every 8 m. Every scanner fits its pose to the targets it '
         'sees. Targets are not sensors (FAQ). Easysigns sells aluminium composite signs from $8.27 per square foot, so a '
         '24 x 24 in panel is about $33 and 160 panels come to $5,280. 4OVER4 starts at $29 per panel. A matte, '
         'non-reflective print would be about $45 per panel, an estimate.'),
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
         'Gives the target coordinates that the pipeline uses; the simulation assumes 0.7 mm survey error. The job takes '
         'one day for a two-person crew with a total station. A contractor cost guide gives $60 to $180 per hour per crew '
         'member and $150 to $400 for the total station, so 2 people x 9 h x $120 plus $275 comes to about $2,500. That '
         'guide is a weak source, so a local survey firm should quote it. The survey must be repeated if a wall panel is '
         'replaced.'),
        ('Rover safety laser scanner',
         'SICK',
         'nanoScan3 NANS3-CAAZ30AN1',
         1,
         4099,
         3673,
         5420,
         'distributor',
         'doigcorp.com',
         'https://www.doigcorp.com/1100334-SICK-NANS3-CAAZ30AN1',
         'A certified safety scanner (Type 3, SIL 2) on the front of the rover. If a person walks into its 3 m protective '
         'field, its safety outputs open the Husky e-stop circuit and the rover stops, whatever the software is doing. The'
         ' Ouster is not a safety device, so this is needed whenever people work in the hangar during a scan. One unit '
         'covers 275 deg at the front and sides; a second one at the back would give full cover. Doig Corp, an authorized '
         'SICK distributor, lists it at $4,099, and that is the budget figure. Kempston Controls has it for $3,673.46, '
         'which sets the low end. RS Components lists it at $5,419.60, which sets the high end. One listing at $1,893.67 '
         'is left out because it is likely surplus stock.'),
        ('Reference spheres for calibration checks',
         'AdirPro / Tiger Supplies',
         '145 mm scanning spheres with magnetic base, set of 6',
         1,
         550,
         518,
         726,
         'distributor',
         'tigersupplies.com',
         'https://tigersupplies.com/products/6-scanning-spheres-145mm-diameter-with-magnetic-base',
         'The reference object for the day-one check and for the check before each customer part. The six spheres go on '
         'magnetic bases on the hangar floor, and the survey crew measures their centres with the total station during the'
         ' target survey. Every scanner then has to find the same centres within 2 mm. 145 mm is the standard size for the'
         ' FARO Focus. Tiger Supplies sells the set for $549.95, and another Tiger listing shows $517.75, which sets the '
         'low end. The AdirPro list price of $725.93 sets the high end. The spheres themselves are not calibrated; the '
         'survey gives them their reference values.'),
        ('Rover warning light',
         'Global Industrial',
         'LED forklift safety spotlight, blue, 10 to 48 V',
         1,
         113,
         26,
         196,
         'distributor',
         'zoro.com',
         'https://www.zoro.com/global-industrial-led-forklift-safety-spotlight-blue-988717/i/G308826736/',
         'Shines a blue spot on the floor ahead of the rover, so people see it coming even when the rover is hidden under '
         'a wing. It runs on the 24 V Husky battery. Zoro lists it at $112.99. The cheapest similar light is an HQRP unit '
         'at $25.86 (Best Buy), and the Crown forklift version at $195.88 sets the high end.'),
        ('Scanner calibration, one round',
         'FARO',
         'Factory calibration and certificate, Focus Premium',
         14,
         1450,
         850,
         2400,
         'estimate',
         'knowledge.faro.com',
         'https://knowledge.faro.com/Hardware/Focus/Focus/Calibration-Certification_and_Maintenance_services_for_the_Focus',
         'Keeps all 14 scanners at their datasheet accuracy. FARO cleans each unit, calibrates it to factory '
         'specifications and issues a new certificate. Most FARO warranty plans include annual certification, so the first'
         ' year may be covered; this line budgets one round after that. FARO lists no public price. Buying guides give '
         '$850 to $2,400 per scanner, and $1,450 per year is the figure most of them use. Ask a FARO service center for a '
         'quote. Two scanners can go out at a time while the other twelve keep working.'),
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
         'Estimate for a custom part: the channel prices are real, and the rest is engineering judgement. A steel '
         'fabricator should quote it before ordering. It hangs a scanner upside down 3.5 m below the ridge and above the '
         'crane, so its blind cone points at the roof. The two 10 ft P1000 channels cost $50 each at Crescent Electric '
         '($4.99 per foot) and $114 at Elliott Electric. The beam clamps, bracing and the machined inverted mount make up '
         'most of the $1,000. A structural engineer must sign off the roof attachment.'),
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
         'Estimate for a custom part: the channel price is real, and the fittings and plate are engineering judgement. A '
         'fabricator should quote it before ordering. It holds the scanner 0.5 m inside the guardrail and above it, so the'
         ' rail does not block the view down. It uses one 10 ft P1000 channel ($50 to $114), post clamps and fittings, and'
         ' a FARO mounting plate.'),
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
         'Estimate built from published rental and labour rates; a rental company and an installer should quote it. The '
         'roof scanners are at 27.5 m and the highest targets at 18.5 m, so a scissor lift is too short and the job needs '
         'a 100 ft boom lift. Rental guides give $2,600 to $4,800 per week for the 100 to 125 ft class, plus $50 to $400 '
         'for delivery. Labour is 2 technicians x 3 days x 8 h = 48 h, billed at $60 to $150 per hour (commercial '
         'electricians earn $21 to $50 per hour, Housecall Pro). The $8,700 is a $3,700 lift, $200 delivery and 48 h at '
         '$100.'),
        ('Rover electrical integration',
         'Custom build',
         '24 V fuse block, safety relay, wiring harness, build and test',
         1,
         2000,
         750,
         4100,
         'estimate',
         'zoro.com',
         'https://www.zoro.com/blue-sea-systems-atoatc-st-blade-fuse-block-system-blue-sea-systems-5026/i/G100688174/',
         'Estimate for a custom build: the main parts have real prices, and the wiring and labour are engineering '
         'judgement. The shop that builds it should quote it. It powers the four devices added to the rover from the '
         "Husky's 24 V battery. All four take 24 V directly (Ouster 9 to 34 V, SICK 24 V, Moxa client 9 to 30 V, warning "
         'light 10 to 48 V), so no voltage converters are needed. A Blue Sea 5026 12-circuit fuse block ($60.59 at Zoro, '
         '$50.99 at Kartek) gives each device its own fuse. A Pilz PNOZ s4 24 V safety relay ($108.87 to $220 new on eBay)'
         ' takes the SICK safety outputs and opens the Husky e-stop circuit. About $150 of wire, connectors and fuses, and'
         ' 16 h of build and test at $100 per hour, make up the rest of the $2,000.'),
        ('Rover sensor brackets',
         'Custom fabrication',
         'Machined 6061 aluminium brackets for the Ouster and the SICK',
         1,
         500,
         200,
         1200,
         'estimate',
         'zoro.com',
         'https://www.zoro.com/zoro-select-plate-stock-al-6061-14-x-12-x-12-in-61p25x12-12/i/G0498836',
         'Estimate for a custom part: the plate price is real, and the machining is engineering judgement. A machine shop '
         'should quote it. One bracket holds the Ouster at its 0.50 m mount point, and one holds the SICK low on the front'
         ' of the Husky. Both are cut from 1/4 in 6061 plate, which Zoro sells at $37.69 for a 12 x 12 in piece. About 4 h'
         ' of machining at $100 per hour and the fasteners make up the rest of the $500.'),
        ('Cable supports on the catwalks',
         'nVent CADDY',
         'CAT32HP 2 in J-hooks, packs of 50',
         8,
         291,
         291,
         365,
         'distributor',
         'standardelectricsupply.com',
         'https://www.standardelectricsupply.com/Erico-CAT32HP-J-Hook',
         'Holds the 600 m of network cable along the catwalk rails and up to the roof, so no cable hangs loose where '
         'people walk. With a hook every 5 ft, that is about 400 hooks, or 8 packs of 50. Standard Electric Supply sells a'
         ' pack for $291.11, about $5.82 per hook. Elliott Electric lists a pack at $364.92, which sets the high end. '
         'Fixing them to the rails is part of the installation line.'),
    ]),
]
