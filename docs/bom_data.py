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
         'out. The FARO scanners are 83 % of the total, so a reseller quote is the first step before ordering.'),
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
         '<b>Justification:</b> The rover carries a fourteenth Focus Premium under the object, where the fixed units '
         'cannot see: the bottom of the fuselage, the undersides of the wings and tail, and the lowest parts of the sides.'
         ' The Husky is 0.39 m high and has a rated payload of 75 kg, so the scanner, mast and lidar are well inside its '
         'limits, and the scanner head at 0.90 m fits under the wings. Run time is 3 h nominal on the stock lead-acid '
         'battery. In the 787 run the rover made 20 stations and used about 10 % of its battery. A new Husky costs more, '
         'and the A200 matches the official Clearpath meshes that the simulation shows.<br/><br/><b>Price:</b> Clearpath '
         'no longer sells the A200 new, so the price comes from the used market. The budget figure is a used A200 that '
         'sold on eBay for $14,888 with a best offer accepted. A used unit from a university lab is listed on eBay at '
         '$10,500 or best offer, which sets the low end. A new Husky costs $19,000 to $24,000 (robozaps.com), so $24,000 '
         'is the high end.'),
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
         'The same model as the fixed units, so all scans have one noise model and the same target procedure. It runs on '
         'its own battery, about 4 h typical (FARO brochure). The price follows the fixed scanner line above.'),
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
         'Swap in for a long mission instead of waiting at the dock. Batteryweb sells it for $542.99, down from a regular '
         'price of $667.99, which sets the high end. A FARO original costs more; confirm the fit with the Focus Premium '
         'before buying.'),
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
         '<b>Justification:</b> Without a lidar, the rover drives on wheel odometry between stations. In the simulation, 2'
         ' % odometry drift on a 70 m drive put the rover up to about 1 m off its path, and it hit a low part 7 times in '
         'the corner test. A 2-D lidar was tried first, but it sees one slice at its mounting height, and the rover with '
         'its scanner mast is 1.05 m tall, so a wing or an engine hanging between 0.5 and 1.1 m would be missed. The OS0 '
         'sees 90 deg vertically, so it covers the whole height of the rover. It localizes the rover against the hangar '
         'map to a few centimetres, looks ahead before each leg, and stops to replan if the way is blocked. Clearpath '
         'lists the Ouster OS0, OS1 and OS2 as supported 3-D lidar accessories and installs the ROS driver when it ships '
         'one on a robot. Range 0.3 to 45 m (15 m at 10 % reflectivity), 360 x 90 deg, 17 W. It is not a certified safety '
         'device; the SICK nanoScan3 line below covers that.<br/><br/><b>Price:</b> Ouster launched the OS0-32 at $6,000, '
         'and that is the budget figure. A new unit is listed on eBay at $2,171.89, which sets the low end. The $7,500 '
         'high end is an allowance for a current reseller price with the mount and cable.'),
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
         "transmitter in a weatherproof station, a receiver and mounts for the Husky, 300 W maximum. Clearpath's store "
         'shows no price for it. The budget figure of $4,800 comes from the closest autonomous charging dock with a public'
         ' price, the Deep Robotics Lynx dock. The Hello Robot Stretch dock at $995 sets the low end, and $8,000 is an '
         'allowance at the high end. Clearpath should quote the real kit.'),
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
         'Husky top plate. The extrusion costs about $1.50 to $1.90 per inch: Zoro lists a 72 in bar at $115.99 and '
         'Steiner Electric a 97 in bar at $144.53. The plates, brackets and adapter make up the rest of the $250, which is'
         ' an estimate.'),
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
         'merge needs the 128 GB. The $3,250 is built from parts: Dell lists the Precision 3680 from $1,129, a 128 GB (2 x'
         ' 64 GB) DDR5 kit is $1,494.99 at Newegg (Corsair Vengeance), and a 4 TB WD_BLACK SN850X is $619.99 at Newegg. A '
         'faster CPU and a $2,216.99 memory kit bring it to $4,500. Memory prices are changing quickly at the time of '
         'writing.'),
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
         'About 600 m of cable runs along the catwalks and up to the roof hangers, so the job needs two 1000 ft boxes. '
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
         'Mounted high on a wall so the rover has a clear signal anywhere on the floor. DigiKey lists it at $1,411, and '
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
         'Links the rover and its scanner to the hangar network. Zoro lists the AWK-1137C-US at $662.99 (Zoro # G4842637).'
         ' The $800 high end is an allowance for the wide-temperature -T version and antennas.'),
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
         'Hangs a scanner upside down 3.5 m below the ridge and above the crane, so its blind cone points at the roof. It '
         'uses two 10 ft P1000 channels, which cost $50 each at Crescent Electric ($4.99 per foot) and $114 at Elliott '
         'Electric. The beam clamps, bracing and the machined inverted mount make up most of the $1,000, which is an '
         'estimate. A structural engineer must check the roof attachment.'),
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
         'Holds the scanner 0.5 m inside the guardrail and above it, so the rail does not block the view down. It uses one'
         ' 10 ft P1000 channel ($50 to $114), post clamps and fittings, and a FARO mounting plate. The fittings and plate '
         'are estimated.'),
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
         'The roof scanners are at 27.5 m and the highest targets at 18.5 m, so a scissor lift is too short and the job '
         'needs a 100 ft boom lift. Rental guides give $2,600 to $4,800 per week for the 100 to 125 ft class, plus $50 to '
         '$400 for delivery. Labour is 2 technicians x 3 days x 8 h = 48 h, billed at $60 to $150 per hour (commercial '
         'electricians earn $21 to $50 per hour, Housecall Pro). The $8,700 is a $3,700 lift, $200 delivery and 48 h at '
         '$100. Quotes from a rental company and an installer should replace it.'),
    ]),
]
