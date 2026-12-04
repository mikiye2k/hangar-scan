"""Build docs/BOM_and_writeup.pdf: hardware BOM (cost justifications in the Notes column) and the
system write-up at the end.

    python tools/make_bom.py
"""
import sys
from datetime import date
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "docs"))
from bom_data import SECTIONS  # noqa: E402

OUT = ROOT / "docs" / "BOM_and_writeup.pdf"
LINK = "https://mikiye2k--hangar-scan-web.us-east.modal.run"
HEAD = ("Hangar Scan Challenge, GrayMatter Robotics (GMR). Submission by Mikiyas Tekie (ID WYECPU). "
        "All prices are budget figures from public listings.")

ss = getSampleStyleSheet()
body = ParagraphStyle("b", parent=ss["BodyText"], fontName="Helvetica", fontSize=8.4, leading=11, spaceAfter=5)
cell = ParagraphStyle("c", parent=body, fontSize=7.2, leading=8.9, spaceAfter=0)
grey = ParagraphStyle("g", parent=cell, textColor=colors.HexColor("#555555"))
hdr = ParagraphStyle("h", parent=cell, fontName="Helvetica-Bold", fontSize=6.8)
h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=15, leading=18, spaceAfter=4)
h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=10.5, leading=13, spaceBefore=7, spaceAfter=3, keepWithNext=1)
big = ParagraphStyle("big", parent=body, fontName="Helvetica-Bold", fontSize=13, leading=16)
BAND = colors.HexColor("#f4ead2")
NO_PUBLIC = {"estimate", "quote required"}


def money(v):
    return f"${v:,.0f}"


def P(t, st=cell):
    return Paragraph(t, st)


def deco(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 6.5)
    canvas.setFillColor(colors.grey)
    w, h = landscape(letter)
    canvas.drawString(14 * mm, 7 * mm, HEAD)
    canvas.drawRightString(w - 14 * mm, 7 * mm, f"Page {doc.page}")
    canvas.restoreState()


def totals():
    t = {"pt": 0, "lo": 0, "hi": 0, "n": 0, "np_n": 0, "np_v": 0}
    for _, items in SECTIONS:
        for it in items:
            q, unit, lo, hi, basis = it[3], it[4], it[5], it[6], it[7]
            t["pt"] += q * unit
            t["lo"] += q * lo
            t["hi"] += q * hi
            t["n"] += 1
            if basis in NO_PUBLIC:
                t["np_n"] += 1
                t["np_v"] += q * unit
    return t


def summary(t):
    lab = ParagraphStyle("lab", parent=cell, fontSize=6.6, textColor=colors.HexColor("#555555"))
    data = [[P("POINT ESTIMATE", lab), P("RANGE", lab), P("LINE ITEMS", lab), P("NO PUBLIC PRICE", lab)],
            [P(money(t["pt"]), big), P(f"{money(t['lo'])} to {money(t['hi'])}", big), P(str(t["n"]), big),
             P(f"{t['np_n']} lines, {100 * t['np_v'] / t['pt']:.0f}% of the value", big)]]
    tb = Table(data, colWidths=[52 * mm, 78 * mm, 34 * mm, 86 * mm])
    tb.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.4, colors.lightgrey),
                            ("LINEAFTER", (0, 0), (-2, -1), 0.4, colors.lightgrey),
                            ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    return tb


def bom_table():
    head = ["ITEM", "MAKE AND MODEL", "QTY", "UNIT PRICE", "EXTENDED", "BASIS", "SOURCE", "NOTES"]
    rows = [[P(h, hdr) for h in head]]
    st = [("LINEBELOW", (0, 0), (-1, 0), 0.8, colors.black), ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]
    for name, items in SECTIONS:
        rows.append([P(f'<font color="#a5780f"><b>{name}</b></font>')] + [""] * 7)
        st.append(("SPAN", (0, len(rows) - 1), (-1, len(rows) - 1)))
        st.append(("NOSPLIT", (0, len(rows) - 1), (-1, len(rows))))  # keep the group name with its first item
        s = slo = shi = 0
        for item, make, model, q, unit, lo, hi, basis, src, url, notes in items:
            s, slo, shi = s + q * unit, slo + q * lo, shi + q * hi
            price = P(money(unit)) if lo == hi == unit else \
                P(f"{money(unit)}<br/><font size=6 color='#555555'>{money(lo)} to {money(hi)}</font>")
            srcp = P(f'<link href="{url}"><font color="#a5780f">{src}</font></link>' if url else src)
            rows.append([P(item), [P(make), P(model, grey)], P(str(q)), price, P(money(q * unit)), P(basis), srcp, P(notes)])
            st.append(("LINEBELOW", (0, len(rows) - 1), (-1, len(rows) - 1), 0.25, colors.lightgrey))
        rows.append([P(f"<b>Subtotal, {name.lower()}</b>"), "", "", "", P(f"<b>{money(s)}</b>"), "",
                     P(f"Range {money(slo)} to {money(shi)}"), ""])
        r = len(rows) - 1
        st += [("SPAN", (0, r), (3, r)), ("SPAN", (6, r), (-1, r)), ("BACKGROUND", (0, r), (-1, r), BAND)]
    t = totals()
    rows.append([P("<b>Total</b>"), "", "", "", P(f"<b>{money(t['pt'])}</b>"), "",
                 P(f"<b>Range {money(t['lo'])} to {money(t['hi'])}</b>"), ""])
    r = len(rows) - 1
    st += [("SPAN", (0, r), (3, r)), ("SPAN", (6, r), (-1, r)), ("LINEABOVE", (0, r), (-1, r), 0.8, colors.black)]
    tb = Table(rows, colWidths=[33 * mm, 37 * mm, 10 * mm, 22 * mm, 19 * mm, 21 * mm, 28 * mm, 81 * mm], repeatRows=1)
    tb.setStyle(TableStyle(st))
    return tb


def plain_table(rows, widths):
    data = [[P(f"<b>{c}</b>", hdr) for c in rows[0]]] + [[P(str(c)) for c in r] for r in rows[1:]]
    tb = Table(data, colWidths=widths, hAlign="LEFT")
    tb.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, 0), 0.8, colors.black),
                            ("LINEBELOW", (0, 1), (-1, -1), 0.25, colors.lightgrey),
                            ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    return tb


def assumptions():
    s = [Paragraph("Assumptions and exclusions", h2), Paragraph("Scope", h2)]
    s.append(Paragraph(
        "Only new equipment is priced: the scanners, the rover and its dock, the mounts, the targets and their survey, and "
        "the network. The building itself (walls, catwalks, crane, power outlets) is treated as existing site infrastructure. "
        "Engineering time is not in the total. A rough budget for software integration, commissioning and operator training "
        "is 300 to 600 hours, which at $150 per hour is another $45,000 to $90,000.", body))
    s.append(Paragraph("Prices and ranges", h2))
    s.append(Paragraph(
        "The point estimate is the budget price; the range runs from the cheapest credible listing found to the "
        "highest. A line marked <i>estimate</i> or <i>quote required</i> could not be priced from one public listing, so its "
        "note shows how the number was reached. Custom brackets and hangers are priced as bought material plus shop fabrication. "
        "The FARO scanners are 82% of the total and FARO sells on quote, so a reseller quote is the first step; "
        "secondhand Focus units are the main way to reduce the total.", body))
    s.append(Paragraph("Technical assumptions", h2))
    s.append(Paragraph(
        "Confirm these points with the vendors and the site before ordering. First, the fine scans use a limited scan area (a window around "
        "the object). The Focus supports a horizontal and vertical scan area in its settings; confirm the step sizes used here "
        "with FARO. Second, the scan time uses 976,000 points per second, about half the datasheet maximum of 2 million, plus "
        "20 s per scan for start-up. Measure the real time per scan at the chosen quality setting. Third, the roof hangers and "
        "catwalk brackets are not designed yet; a structural engineer must check the loads and the attachment points. "
        "Fourth, the Husky run time (3 h nominal) is for the stock 480 Wh lead-acid battery with the Husky alone; the "
        "simulation adds the 39 W that the Ouster, SICK, Wi-Fi client and warning light draw from it, which gives 2.4 h "
        "driving. The idle run time (8 h) and the charge times of the Husky and the FARO are estimates, not datasheet values. Fifth, the rover lidar localization error "
        "of 3 cm is typical for scan matching against a known map, but it depends on how much of the hangar wall the lidar can "
        "see past the object.", body))
    s.append(Paragraph("Specifications in the simulation", h2))
    s.append(Paragraph(
        "The sensor configuration file is <font face='Courier'>config/hardware.json</font> in the repository. For each sensor "
        "it gives the field of view, range, resolution and noise, with a link to the datasheet, and it lists the values that "
        "are estimates. The FARO noise in the simulation is the dark-grey value of the datasheet plus 0.03 mm per metre, not "
        "the white-target value.", body))
    s.append(Paragraph("Excluded from the total", h2))
    for line in ["The hangar building, catwalks and overhead crane (part of the site)",
                 "Facility power outlets on the catwalks and the roof",
                 "Integration labour: software, commissioning and training",
                 "Shipping, customs and sales tax"]:
        s.append(Paragraph(line, ParagraphStyle("li", parent=body, spaceAfter=1, leftIndent=6)))
    return s


def writeup():
    s = [PageBreak(), Paragraph("System write-up", h1), Paragraph("Architecture", h2)]
    s.append(Paragraph(
        "The system scans the object from above and from the sides with fixed instruments, and from below with one mobile "
        "instrument, and puts every point in the hangar's own coordinate frame. The fixed part is 13 FARO Focus Premium terrestrial laser scanners: 3 hang upside down from "
        "the roof at 27.5 m (R1 to R3), 6 stand on brackets at the 12 m catwalks along the long walls (N1 to N3, S1 to S3) "
        "and 4 at the 6 m catwalks on the short walls (E1, E2, W1, W2). The rover system is a Clearpath Husky A200 that "
        "carries 1 Focus Premium at 0.90 m, an Ouster OS0-32 3-D lidar, and a SICK nanoScan3 safety scanner "
        "that stops it if a person comes too close or the rover comes too close to an object. 160 coded checkerboard targets on the "
        "walls, surveyed once with a total station, tie every scan to the hangar frame.", body))
    s.append(Paragraph(
        "The simulation is written in Python on Open3D. The code is split into two packages so the autonomy cannot use information that a real system would not have: a simulator package that models the real world, and an autonomy package that only gets what real instruments would "
        "report. Only the simulator (<font face='Courier'>hangarscan/truth</font>) opens the object STL. In the simulator, "
        "one module casts the sensor rays against the hangar and object meshes from the true poses and adds the "
        "instrument errors; a second module watches for collisions during the run and scores coverage afterwards. The autonomy "
        "(<font face='Courier'>hangarscan/pipeline</font>) detects the object, localizes each scanner, plans the rover's route and merges the point cloud, and it never sees the object STL or a true pose: only points and target centres in each "
        "sensor's own frame. A small executor module connects the two and passes nothing else across. The object stays "
        "exactly where the uploaded STL places it in the hangar.", body))
    s.append(Paragraph("Scan strategy", h2))
    s.append(Paragraph(
        "The fixed scanners start together. Each one measures the targets it can see, fits its pose, and makes a fast full-dome "
        "scan at 0.2 deg. Every return that does not match the published hangar map belongs to the object; the pipeline clusters these "
        "returns and keeps clusters of 8 voxels or more. A scanner that sees fewer than 4 targets is left out of the run. "
        "Each scanner then scans only the angular window around the object, with the step set for 8 mm point spacing on the "
        "object and at most 10 million points. The fixed scans of the 787 take about 1 min from the start.", body))
    s.append(Paragraph(
        "The rover starts when the object is detected. The planner lists floor cells under sensed surfaces, each with a view "
        "radius that grows with the height of the surface, and the outline of the footprint, each outline cell with its outward "
        "direction. An outline cell counts as seen only from a station on its outward side. Cells that already face two or more "
        "fixed scanners at a view angle of 45 deg or less start as seen. The rover selects the station with the most unseen "
        "cells for the time it takes to drive there and scan, drives there on an A* path with 1 m clearance from all sensed surfaces (each drive and turn uses the Husky's acceleration limits of 3 m/s<super>2</super> and 6 rad/s<super>2</super> from Clearpath's controller settings), scans "
        "a window from -35 to +90 deg elevation, and adds what it sees to its map. Before each drive the lidar checks the path ahead; if the path is blocked, the rover stops and plans again. The plan has a budget of 20 stations or 1 h of rover work. Before each "
        "station the rover checks that it can drive there, scan and return to the dock with a 20 % battery reserve for the Husky "
        "and the FARO; if not, it docks and charges first. In the 787 run the rover made 20 stations and did not need to charge.", body))
    s.append(Paragraph("Position estimation", h2))
    s.append(Paragraph(
        "Each FARO measures the centres of the targets it sees in its own frame. The simulation gives each centre an error of "
        "0.5 mm plus 0.03 mm per metre of range. A weighted rigid fit (Kabsch) to the surveyed coordinates gives the pose of the "
        "scanner; one pass removes targets with large residuals. The simulation installs each fixed scanner 5 cm and 1 deg away "
        "from its drawing, which the pipeline does not know, and gives the target survey an error of 0.7 mm. In the 787 run the "
        "estimated positions of the fixed scanners were 0.2 to 1.1 mm from the truth, and the rover stations at most 0.7 mm.", body))
    s.append(Paragraph(
        "While it drives, the rover knows its position from lidar scan matching against the hangar map, with an error of 3 cm "
        "in the simulation; the truth side moves the real robot off its planned path by this error and checks the real path. "
        "At each station the target fit replaces this estimate. If a station sees fewer than 4 targets, the pipeline places "
        "the scan at the lidar pose and corrects it with point-to-plane ICP against the fixed-scanner cloud. This did not "
        "occur in the 787 run.", body))
    s.append(Paragraph("Registration and merging", h2))
    s.append(Paragraph(
        "Each scan is placed in the hangar frame using its scanner's estimated pose. The pipeline then crops the scan to the "
        "hangar interior, removes each point within 2.5 cm of the published hangar structure or the floor, and keeps only the "
        "points within 0.4 m of the detected object. After the run it merges all scans on a 2 mm voxel grid; points in one voxel "
        "are averaged. All scans use the same surveyed targets, so the scans from the roof, the catwalks and the rover align "
        "without a joint adjustment. The result is a single binary PLY in hangar coordinates, and every point records which scanner captured it.", body))
    s.append(Paragraph("Commissioning on site", h2))
    s.append(Paragraph(
        "The system is brought up on site in 4 steps. (1) Site walk: confirm the mount points "
        "on the catwalk rails and the roof steel, the outlet locations, Wi-Fi coverage at floor level and a clear dock spot "
        "for the rover, and agree lift access and work rules with the facility. (2) Install and survey: mount the scanners, "
        "hang the targets, and have the survey crew measure every target centre; keep the survey file under version control. "
        "(3) Day-one checks: every scanner must localize from the targets and agree with the survey within 2 mm, and the 6 reference spheres, surveyed with the targets, are scanned and checked before any customer part. (4) Acceptance run on "
        "a customer part with the customer present, reviewing the coverage and the collision log together. Step 3 is repeated "
        "after any impact to a mount or any change to the walls.", body))
    s.append(Paragraph("Test results", h2))
    s.append(Paragraph(
        "On the Boeing 787-10 as placed in the STL, at standard density, the run took 24.4 min of simulated time and made "
        "100.1 million points. Within 3 mm, the coverage is 56.9 %; within 10 mm, 98.4 %; within 100 mm, 99.5 %. The RMS "
        "error of the points against the true surface is 1.46 mm. There were no collisions.", body))
    s.append(plain_table([["Test object (random position and heading, quick density)", "Within 3 mm", "Within 10 mm",
                           "Within 100 mm", "RMS", "Time"],
                          ["Wing panel on stands", "64.0 %", "98.8 %", "99.8 %", "2.10 mm", "7.4 min"],
                          ["Radome sphere", "68.9 %", "95.7 %", "96.8 %", "2.54 mm", "5.7 min"],
                          ["Small part, 0.8 m, tilted", "70.8 %", "79.1 %", "94.0 %", "2.20 mm", "4.1 min"],
                          ["Inlet ring, tilted", "48.3 %", "91.5 %", "94.6 %", "3.10 mm", "6.0 min"],
                          ["Fuselage section on cradles", "53.7 %", "89.7 %", "92.1 %", "1.38 mm", "12.4 min"],
                          ["Tail fin", "47.4 %", "86.0 %", "88.2 %", "1.89 mm", "5.9 min"],
                          ["Rotor blade", "36.3 %", "59.4 %", "72.4 %", "2.56 mm", "8.7 min"],
                          ["Ground vehicle", "53.8 %", "63.0 %", "70.9 %", "2.39 mm", "5.5 min"]],
                         [80 * mm, 22 * mm, 22 * mm, 24 * mm, 18 * mm, 18 * mm]))
    s.append(Spacer(1, 5))
    s.append(Paragraph(
        "All 8 test objects had no collisions. 6 edge cases were also run: a crate next to the rover dock (the rover "
        "drives out with no collision), a tower that overlaps catwalk scanner N2 (N2 is left out, the run completes, and the "
        "collision is recorded), a low part in the corner by the stairs (no collisions; before the lidar was added, the "
        "rover hit it 7 times), and a panel at 3 m with a box hanging under it at 0.6 to 1.1 m, a height a 2-D lidar "
        "at 0.28 m would not see (no collisions, 99 % within 100 mm). 2 more cases put ground equipment around the 787: "
        "a 1.8 m aluminium stepladder under the left wing (the rover kept at least 0.79 m away, no collisions), and a 25 mm "
        "hydraulic hose lying on the floor from a ground cart to the left main gear. Before the floor check was added, the "
        "rover drove over that hose 3 times; now the FARO scans and the Ouster mark low items on the floor as no-drive, the "
        "tyres stay at least 0.73 m from the hose, and the collision check follows each tyre's track, so rolling over "
        "anything on the floor would be logged.", body))
    s.append(Paragraph("Limits", h2))
    s.append(Paragraph(
        "A face that rests on the floor, or that faces down less than about 0.5 m above it, is not visible from any station. "
        "This limits low, flat objects: the rotor blade and the ground vehicle reach only about 70 % within 100 mm. The lower nose "
        "of the 787 around the nose gear has a gap of about 6 % of the nose area. Coverage within 3 mm depends mostly on "
        "point density; the quick setting gives smaller files but less coverage at 3 mm.", body))
    s.append(Paragraph("3-D simulation and collision detection", h2))
    s.append(Paragraph(
        "Every robot and sensor in the 3-D view comes from a URDF file in <font face='Courier'>viewer/models</font>. "
        "The Husky uses Clearpath's official meshes and turns its 4 wheel joints as it drives. The Ouster uses Clearpath's "
        "official OS1 meshes, which have the same housing as the OS0. The SICK nanoScan3 uses SICK's own STEP file. FARO "
        "does not publish CAD of the Focus Premium, so its model is built to FARO's published dimensions (230 x 183 x 103 "
        "mm) and moves on its two real joints, the head and the mirror. Each field of view shows while its sensor records, "
        "and each planned path shows as a dashed line before the rover drives it. The collision check tests the faces of "
        "the rover's body every 1.5 cm and its inside every 3 cm, along every drive and through every turn, against the "
        "object and the hangar structure; the tyre tracks are checked for anything on the floor. Each contact shows in "
        "the 3-D view and goes in the run log with its time and the parts that touch. The plan never puts any part of the "
        "system in contact with the object.", body))
    s.append(Paragraph("Where to find each item", h2))
    s.append(plain_table([["Item", "Where"],
                          ["Shareable link", f"{LINK}: upload an STL, live or background mode, download the PLY and the run report"],
                          ["Sensor configuration file", "config/hardware.json in the repository"],
                          ["Local run", "README.md: pip install -r requirements.txt, then python run.py --object &lt;object.stl&gt; --out out/run1"],
                          ["3-D simulation", "viewer/index.html, with URDF models in viewer/models: joints, planned and driven paths, fields of view, targets, collisions, battery"]],
                         [55 * mm, 195 * mm]))
    return s


def build():
    t = totals()
    doc = SimpleDocTemplate(str(OUT), pagesize=landscape(letter), leftMargin=14 * mm, rightMargin=14 * mm,
                            topMargin=13 * mm, bottomMargin=13 * mm,
                            title="Hangar Scan Challenge: bill of materials and system write-up", author="Mikiyas Tekie")
    story = [Paragraph("Hangar Scan Challenge: bill of materials", h1),
             Paragraph(
                 "By using 13 FARO Focus Premium laser scanners mounted high up, on the roof and the catwalks, and 1 that "
                 "rides on a Clearpath Husky A200 rover, the system scans the whole object. The rover uses an Ouster OS0-32 "
                 "lidar to find its way and a SICK nanoScan3 safety scanner to stop for objects and people. Printed targets "
                 "on the hangar walls let every scanner calculate its exact position. Prices are in US dollars from public listings, "
                 "not vendor quotes. The Notes column gives the justification for each main part, and the system is described after "
                 "the tables. "
                 f"Date: {date.today().isoformat()}.", body),
             summary(t), Spacer(1, 6), bom_table(), Spacer(1, 10)]
    story += assumptions() + writeup()
    doc.build(story, onFirstPage=deco, onLaterPages=deco)
    print(f"wrote {OUT}  total {money(t['pt'])}  range {money(t['lo'])}-{money(t['hi'])}  lines {t['n']}  "
          f"no public price {t['np_n']} lines {100 * t['np_v'] / t['pt']:.0f}%")


if __name__ == "__main__":
    build()
