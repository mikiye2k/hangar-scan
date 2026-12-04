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
         'accuracy of the sensor sets the score. The Focus Premium has a ranging error of &plusmn;1 mm, a ranging noise '
         'of 0.1 mm at 10 m on white and 0.3 mm on dark grey, and an angular accuracy of 19 arcsec. The same unit '
         'measures the coded wall targets, so the position of each scan is known to about 1 mm, without a laser tracker '
         'or a robot arm. The 13 units (3 on the roof, 10 on the catwalks) scan at the same time. A scanner with several'
         ' millimetres of noise costs less, but most of its points would fall outside the 3 mm band.<br/><br/>The '
         'disadvantage is the standoff: from the catwalks and the roof it is 15 to 40 m, where the angular error grows '
         'to 1.4 to 3.7 mm. The catwalk units also see the tops of the fuselage and wings only at a shallow angle. For '
         'this reason, the roof units stay in the design: without them, coverage within 10 mm on the 787 falls from 98.4'
         ' % to 91.0 %.<br/><br/><b>Price:</b> FARO sells the Focus Premium through authorized resellers and does not '
         'publish a price. The budget price is the SurveyingEpic listing for a new Focus Premium 150 with SCENE software'
         ' and the power block. Low: $21,500 at Echo Surveying, with SCENE and a tripod. High: $31,400 at 3D Scanner '
         'Tech. Listings at $5,750 to $8,150 do not state if the unit is new or used, so the BOM leaves them out. The '
         'FARO scanners are approximately 82 % of the total. If you use this design, ask a reseller for a quote early.'),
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
         'does not publish a price for a continuous-power supply. Basis: the Focus battery charger, $251 on eBay. Low: a'
         ' used original FARO power supply, $24 on eBay. The high value is an allowance. A third-party supply can void '
         'the FARO warranty, so the BOM assumes the FARO part.'),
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
         "<b>Justification:</b> The Husky carries the rover's FARO under the object, where no fixed scanner can see: the"
         ' bottom of the fuselage, the undersides of the wings and tail, and the lowest parts of the sides. It is 0.39 m'
         ' tall and rated for 75 kg, so the scanner, mast and lidars are well within its limits, and the scanner head at'
         ' 0.90 m clears the wings. In the 787 run it made 20 stations and used about 13 % of its battery. The A200 is '
         "also the robot that Clearpath's official 3D models show, so the 3-D viewer shows the real robot.<br/><br/>The "
         'disadvantage is run time: about 3 h on the standard lead-acid battery, and 2.4 h with the 39 W of sensors and radio '
         'it also powers. For this reason, the rover checks its '
         'battery before every stop and charges at its dock when it needs to.<br/><br/><b>Price:</b> Clearpath no longer'
         ' sells the A200 new. A used A200 sold on eBay for $14,888 (best offer accepted). Low: a used university lab '
         'unit, listed at $10,500 on eBay. High: a new Husky at $19,000 to $24,000 (robozaps.com).'),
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
         '<b>Justification:</b> The same FARO Focus Premium as the fixed scanners, held at 0.90 m on the mast. One model'
         ' everywhere means every scan has the same accuracy, uses the same target method and shares one set of spare '
         'parts. A cheaper mobile scanner would be noisier, and its scans of the underside would be less accurate than '
         'the rest of the point cloud.<br/><br/>The disadvantage is that it has its own battery, about 4 h (FARO '
         "brochure), separate from the Husky's. For this reason, the battery check covers both, and a spare battery is "
         'on the next line.<br/><br/><b>Price:</b> The same as the fixed scanner line.'),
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
         'have to stop while the scanner charges at the dock.<br/><br/>The disadvantage is that a person has to make the'
         ' swap. For this reason, a fully hands-off run still charges at the dock, and the spare is for long jobs with a'
         ' crew on site.<br/><br/><b>Price:</b> Batteryweb, $542.99. High: its regular price of $667.99. A FARO original'
         ' costs more. Make sure that this battery fits the Focus Premium before you buy it.'),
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
         '<b>Justification:</b> The OS0-32 sees 360 deg around and 90 deg up and down, out to 45 m (15 m on dark '
         "surfaces with 10 % reflectivity), at 17 W. That covers the rover's full 1.05 m height, so a wing or engine "
         "hanging between 0.5 and 1.1 m is seen before the rover reaches it. It tracks the rover's position against the "
         'hangar map to within a few centimetres, checks the path before each drive and marks low items on the floor, '
         'such as a hose, as no-drive. Without it, the rover has only wheel odometry between stations; in the simulation'
         ' that put the rover up to 1 m off its path and caused 7 collisions in the corner test. A 2-D lidar sees only '
         'one flat slice at its own height and would miss those overhangs.<br/><br/>The disadvantage is that it is not a'
         ' certified safety device. For this reason, the SICK nanoScan3 in Safety and Calibration stops the rover for '
         'people.<br/><br/><b>Price:</b> Ouster launch price, $6,000. Low: a new unit on eBay at $2,171.89. High: '
         '$7,500, an allowance for a current reseller price with the mount and cable.'),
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
         '<b>Justification:</b> The WiBotic kit charges the rover at its dock with no plug and no person present, at up '
         'to 300 W. It has a transmitter in a weatherproof station, a receiver and mounts for the Husky. The rover '
         'drives in, charges and goes back to work, so a long run needs no operator. A plug-in charger would need a '
         'person every time.<br/><br/>The disadvantage is that Clearpath does not publish a price for the kit. For this '
         'reason, the budget uses the closest dock with a public price.<br/><br/><b>Price:</b> Basis: the closest dock '
         'with a public price, the Deep Robotics Lynx dock at $4,800. Low: the Hello Robot Stretch dock at $995. High: '
         '$8,000, an allowance. Ask Clearpath for a quote for the WiBotic kit.'),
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
         '<b>Justification:</b> A 0.4 m piece of 80/20 1530 aluminium extrusion bolted to the Husky top plate, with a '
         'top plate and the FARO quick-mount adapter. It puts the scanner head at 0.90 m, high enough to see the belly '
         'at a good angle and low enough to fit under the wings. A taller mast would see more but would sway more when '
         'the rover stops.<br/><br/>The disadvantage is that it is a custom part. For this reason, it uses standard '
         'extrusion and a stock adapter, so any machine shop can build it.<br/><br/><b>Price:</b> Estimate. The '
         'extrusion costs approximately $1.50 to $1.90 per inch: $115.99 for a 72 in bar (Zoro) and $144.53 for a 97 in '
         'bar (Steiner Electric). The plates, brackets and adapter make up the rest (engineer judgement).'),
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
         'Built from parts. Dell lists the Precision 3680 from $1,129. A 128 GB DDR5 kit (Corsair Vengeance) costs '
         '$1,494.99 and a 4 TB WD_BLACK SN850X costs $619.99, both at Newegg. The high value is for a faster CPU and a '
         '$2,216.99 memory kit. 128 GB of memory is enough to merge the 100 million points of a 787 scan.'),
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
         'Linovision list price, $649. Low: a back-order listing at $599. High: the EU store price of EUR 749.99, '
         'approximately $820 with duties. The 10G port carries the scan data from the 13 fixed scanners to the '
         'workstation. A Moxa or Kyland switch with the same ports also works, but those are sold on quote.'),
        ('Network cabling',
         'Various',
         'Shielded outdoor Cat6, 2 boxes of 1000 ft, with connectors',
         1,
         800,
         600,
         1190,
         'distributor',
         'homedepot.com',
         'https://www.homedepot.com/p/Micro-Connectors-Inc-Micro-Connectors-1000-ft-Blue-Solid-Shielded-STP-CAT6-Outdoor-UV-Resistant-Bulk-Ethernet-Cable-TR4-560BL-OUT/307835315',
         'Approximately 600 m of cable runs along the catwalks and up to the roof, so the job needs 2 boxes of 1000 ft. '
         'Home Depot lists shielded outdoor Cat6 at $250.87 to $468.62 per box. The $800 is 2 boxes at $323.99 plus '
         'approximately $150 for connectors and patch panel parts (estimate).'),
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
         'DigiKey, $1,411 (Newegg, $1,410). Low: Industrial Networking, $1,209.31. High: the wide-temperature -T '
         'version, $1,478.18. The access point is high on a wall, so the rover has a strong signal anywhere on the '
         'floor.'),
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
         'Zoro, $662.99. The high value allows for the wide-temperature -T version and antennas. The client connects the'
         ' rover and its scanner to the hangar Wi-Fi.'),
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
         'Full Compass, $789. Low: the CDW sale price, $732.99. High: Office Depot, $949.99. The UPS keeps the '
         'workstation and the switch on through a short power cut, so a merge in progress is not lost and the PLY file '
         'is not left incomplete.'),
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
         'There is no public price for the FORT Wireless E-Stop, which Clearpath stocks as a kit. Basis: the closest '
         'remote e-stop for a mobile robot with a public price, the Eddyfi Probot remote e-stop at $1,320. Low: a wired '
         'e-stop station at the dock, from $22 (AutomationDirect). High: approximately $3,000 for a SIL 3 handheld with '
         'a vehicle safety controller (estimate). The Husky also has an e-stop button on its body.'),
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
         'Easysigns sells aluminium composite signs from $8.27 per square foot, so a 24 x 24 in panel costs '
         'approximately $33 and 160 panels cost $5,280. Low: 4OVER4, from $29 per panel. High: a matte, non-reflective '
         'print at approximately $45 per panel (estimate). The targets are on the 4 inner walls at 2, 9, 15 and 18.5 m, '
         'one every 8 m. The challenge FAQ confirms that targets do not count as sensors.'),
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
         'Estimate. A contractor cost guide gives $60 to $180 per hour for each crew member and $150 to $400 for the '
         'total station. Basis: 2 people x 9 h x $120, plus $275, approximately $2,500. The guide is a general source, '
         'so replace this with a quote from a local survey firm. The survey gives the target coordinates; the simulation'
         ' gives it an error of 0.7 mm. Repeat it if a wall panel is replaced.'),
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
         'Doig Corp (authorized SICK distributor), $4,099. Low: Kempston Controls, $3,673.46. High: RS Components, '
         '$5,419.60. A listing at $1,893.67 is left out because it is probably surplus stock. This is a certified safety'
         ' scanner (Type 3, SIL 2). If a person walks into its 3 m protective field, it opens the Husky e-stop circuit, '
         'independently of the software. The Ouster is not a safety device. One unit covers 275 deg at the front and '
         'sides; a second unit at the back gives full coverage.'),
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
         'Tiger Supplies, $549.95. Low: another Tiger listing, $517.75. High: the AdirPro list price, $725.93. 145 mm is'
         ' the standard size for the FARO Focus. The spheres stand on magnetic bases on the floor, and the survey crew '
         'measures their centres. At the day-one check and before each customer part, every scanner must find the same '
         'centres within 2 mm.'),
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
         'Zoro, $112.99. Low: a similar HQRP light at $25.86 (Best Buy). High: the Crown forklift version at $195.88. '
         'The light shines a blue spot on the floor ahead of the rover, so people see it approach even when it is under '
         'a wing. It runs on the 24 V Husky battery.'),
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
         'Estimate. FARO does not publish a price. Buying guides give $850 to $2,400 per scanner, and most of them use '
         '$1,450 per year. Ask a FARO service center for a quote. Most FARO warranty plans include annual certification,'
         ' so the first year can be covered. Send a maximum of 2 scanners at a time, so the other 12 keep working.'),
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
         'Estimate. The channel prices are real; the rest is engineer judgement. Replace it with a quote from a vendor '
         'or fabricator. 2 P1000 channels, 10 ft each: $50 each at Crescent Electric, $114 at Elliott Electric. The beam'
         ' clamps, bracing and the machined inverted mount make up most of the $1,000. The hanger holds a scanner upside'
         ' down 3.5 m below the ridge, above the crane. A structural engineer must approve the roof attachment.'),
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
         'Estimate. The channel price is real; the fittings and plate are engineer judgement. Replace it with a quote '
         'from a vendor or fabricator. Parts: one 10 ft P1000 channel ($50 to $114), post clamps, fittings and a FARO '
         'mounting plate. The bracket holds the scanner 0.5 m inside and above the guardrail, so the rail does not block'
         ' the view down.'),
        ('Installation',
         'Installer',
         '100 ft boom lift for 1 week and 2 technicians for 3 days',
         1,
         8700,
         5500,
         12400,
         'estimate',
         'dozr.com',
         'https://dozr.com/blog/boom-lift-rental-cost',
         'Estimate from published rental and labour rates. Replace it with quotes from a rental company and an '
         'installer. The roof scanners are at 27.5 m, so the job needs a 100 ft boom lift; a scissor lift is too short. '
         'Rental guides give $2,600 to $4,800 per week, plus $50 to $400 for delivery. Labour: 2 technicians x 3 days x '
         '8 h = 48 h at $60 to $150 per hour. Basis: a $3,700 lift, $200 delivery and 48 h at $100.'),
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
         'Estimate. The main parts have real prices; the wiring and labour are engineer judgement. A Blue Sea 5026 '
         '12-circuit fuse block costs $60.59 (Zoro) or $50.99 (Kartek). A Pilz PNOZ s4 24 V safety relay costs $108.87 '
         'to $220 new on eBay. Wire, connectors and fuses add approximately $150, and 16 h of build and test at $100 per'
         ' hour make up the rest. The 4 added devices take 24 V directly from the Husky battery, so no voltage '
         'converters are necessary. The relay takes the SICK safety outputs and opens the Husky e-stop circuit.'),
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
         'Estimate. The plate price is real; the machining is engineer judgement. Replace it with a quote from a vendor '
         'or fabricator. A 12 x 12 in piece of 1/4 in 6061 plate costs $37.69 (Zoro). Approximately 4 h of machining at '
         '$100 per hour and the fasteners make up the rest. One bracket holds the Ouster at 0.50 m, and one holds the '
         'SICK low on the front of the Husky.'),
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
         'Standard Electric Supply, $291.11 per pack of 50 (approximately $5.82 per hook). High: Elliott Electric, '
         '$364.92. With a hook every 5 ft along 600 m of cable, the job needs approximately 400 hooks, or 8 packs. The '
         'installation line includes the work to attach them.'),
    ]),
]
