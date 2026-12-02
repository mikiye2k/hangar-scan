"""Build docs/BOM_and_writeup.pdf: hardware BOM (with cost justifications in Notes) + system write-up.

    python tools/make_bom.py
"""
import sys
from datetime import date
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "docs"))
from bom_data import SECTIONS  # noqa: E402

OUT = ROOT / "docs" / "BOM_and_writeup.pdf"
TITLE = "Hangar Scan Challenge: hardware bill of materials and system write-up"
FOOT = "Hangar Scan Challenge, GrayMatter Robotics (GMR). Candidate submission, ID WYECPU. Prices are estimates, not quotes."

ss = getSampleStyleSheet()
body = ParagraphStyle("b", parent=ss["BodyText"], fontName="Helvetica", fontSize=8.6, leading=11.2, spaceAfter=4)
small = ParagraphStyle("s", parent=body, fontSize=6.9, leading=8.6, spaceAfter=0)
cell = ParagraphStyle("c", parent=small, fontSize=7.4, leading=9.0)
h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=16, leading=19, spaceAfter=4)
h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=11, leading=14, spaceBefore=8, spaceAfter=3)
h3 = ParagraphStyle("h3", parent=ss["Heading3"], fontName="Helvetica-Bold", fontSize=9.2, leading=12, spaceBefore=5, spaceAfter=2)
GOLD = colors.HexColor("#a5780f")
BAND = colors.HexColor("#f4ead2")


def money(v):
    return f"${v:,.0f}"


def P(t, st=cell):
    return Paragraph(t, st)


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 6.5)
    canvas.setFillColor(colors.grey)
    canvas.drawString(14 * mm, 8 * mm, FOOT)
    canvas.drawRightString(landscape(letter)[0] - 14 * mm, 8 * mm, f"Page {doc.page}")
    canvas.restoreState()


def bom_table():
    head = ["ITEM", "MAKE AND MODEL", "QTY", "UNIT PRICE", "EXTENDED", "BASIS", "SOURCE", "NOTES"]
    rows = [[P(f"<b>{h}</b>", small) for h in head]]
    style = [("LINEBELOW", (0, 0), (-1, 0), 0.8, colors.black), ("VALIGN", (0, 0), (-1, -1), "TOP"),
             ("FONTSIZE", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 3), ("TOPPADDING", (0, 0), (-1, -1), 3)]
    tot, tlo, thi = 0, 0, 0
    sub_rows = []
    for name, items in SECTIONS:
        rows.append([P(f'<font color="#a5780f"><b>{name}</b></font>', cell)] + [""] * 7)
        style.append(("SPAN", (0, len(rows) - 1), (-1, len(rows) - 1)))
        s, slo, shi = 0, 0, 0
        for item, model, q, unit, lo, hi, basis, src, url, notes in items:
            ext = q * unit
            s, slo, shi = s + ext, slo + q * lo, shi + q * hi
            srcp = f'<link href="{url}"><font color="#a5780f">{src}</font></link>' if url else src
            rows.append([P(item), P(model), P(str(q)), P(f"{money(unit)}<br/><font size=6>{money(lo)} to {money(hi)}</font>"),
                         P(money(ext)), P(basis), P(srcp), P(notes)])
            style.append(("LINEBELOW", (0, len(rows) - 1), (-1, len(rows) - 1), 0.25, colors.lightgrey))
        rows.append([P(f"<b>Subtotal, {name.lower()}</b>"), "", "", "", P(f"<b>{money(s)}</b>"),
                     P(f"Range {money(slo)} to {money(shi)}"), "", ""])
        sub_rows.append(len(rows) - 1)
        style += [("SPAN", (0, len(rows) - 1), (3, len(rows) - 1)), ("SPAN", (5, len(rows) - 1), (-1, len(rows) - 1)),
                  ("BACKGROUND", (0, len(rows) - 1), (-1, len(rows) - 1), BAND)]
        tot, tlo, thi = tot + s, tlo + slo, thi + shi
    rows.append([P("<b>Total</b>"), "", "", "", P(f"<b>{money(tot)}</b>"), P(f"<b>Range {money(tlo)} to {money(thi)}</b>"), "", ""])
    style += [("SPAN", (0, len(rows) - 1), (3, len(rows) - 1)), ("SPAN", (5, len(rows) - 1), (-1, len(rows) - 1)),
              ("LINEABOVE", (0, len(rows) - 1), (-1, len(rows) - 1), 0.8, colors.black)]
    widths = [37 * mm, 35 * mm, 11 * mm, 22 * mm, 19 * mm, 18 * mm, 30 * mm, 79 * mm]
    t = Table(rows, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle(style))
    n_lines = sum(len(i) for _, i in SECTIONS)
    return t, tot, tlo, thi, n_lines


def kv_table(rows, widths, header=True):
    data = [[P(f"<b>{c}</b>" if header and r == 0 else str(c), small if header and r == 0 else cell) for c in row]
            for r, row in enumerate(rows)]
    t = Table(data, colWidths=widths)
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), 0.25, colors.lightgrey),
          ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]
    if header:
        st.append(("LINEBELOW", (0, 0), (-1, 0), 0.8, colors.black))
    t.setStyle(TableStyle(st))
    return t


def build():
    doc = SimpleDocTemplate(str(OUT), pagesize=landscape(letter), leftMargin=14 * mm, rightMargin=14 * mm,
                            topMargin=12 * mm, bottomMargin=14 * mm, title=TITLE, author="Mikiyas Tekie")
    bt, tot, tlo, thi, n = bom_table()
    story = [Paragraph(TITLE, h1),
             Paragraph("Thirteen fixed FARO Focus Premium terrestrial laser scanners on roof hangers and catwalk brackets, and "
                       "a fourteenth FARO on a Clearpath Husky A200 with a SICK TiM571 navigation lidar, all localized from coded "
                       "survey targets on the hangar walls. 15 perception sensors (limit 20). Prices are in USD, estimates from "
                       "public sources, not quotes. For each item of premium hardware, the Notes column gives the justification. "
                       f"The system write-up is at the end. Date: {date.today().isoformat()}.", body),
             kv_table([["POINT ESTIMATE", "RANGE", "LINE ITEMS", "PERCEPTION SENSORS"],
                       [money(tot), f"{money(tlo)} to {money(thi)}", str(n), "15 of 20 (14 FARO Focus Premium, 1 SICK TiM571)"]],
                      [55 * mm, 70 * mm, 35 * mm, 90 * mm]),
             Spacer(1, 5), bt,
             Paragraph("Assumptions and exclusions", h2),
             Paragraph("<b>Scope.</b> The BOM covers what the system adds to the hangar. The hangar, its catwalks, the overhead crane "
                       "and the facility power outlets are already there and are not priced. Excluded: integration labour (software, "
                       "commissioning; roughly 300 to 600 engineer hours, $45,000 to $90,000 at $150/h), transport, duties and tax.", body),
             Paragraph("<b>Prices and ranges.</b> Where two or more prices exist, they set the low and high values. Lines labelled "
                       "<i>estimate</i> or <i>quote required</i> have no public price; the note gives the basis. Fabricated parts are "
                       "materials plus outside fabrication. The FARO line dominates the total: confirm it with an authorized FARO "
                       "reseller early, and consider secondhand Focus units.", body),
             Paragraph("<b>Specifications used in the simulation</b> are in <font face='Courier'>config/hardware.json</font> (the sensor "
                       "configuration file), with datasheet links. Values the makers do not publish (FARO charge time, Husky idle run "
                       "time and charge time, lidar localization error) are listed there as estimates. Noise is modelled at the "
                       "dark-target end of the FARO datasheet, not the best case.", body),
             PageBreak()]
    story += writeup()
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print(f"wrote {OUT}  total {money(tot)}  range {money(tlo)}-{money(thi)}  lines {n}")


def writeup():
    s = [Paragraph("System write-up", h1)]
    s.append(Paragraph("Architecture", h2))
    s.append(Paragraph(
        "<b>Hardware.</b> Three FARO Focus Premium scanners hang upside down from the roof at 27.5 m (R1-R3) and see the top surfaces. "
        "Six stand on brackets at the 12 m catwalks along the long walls (N1-N3, S1-S3) and four at the 6 m catwalks on the short walls "
        "(E1, E2, W1, W2); together they see the object from every side and from above. A fourteenth FARO rides at 0.90 m on a "
        "Clearpath Husky A200 and scans what the fixed units cannot see: the belly, wing and stabiliser lower surfaces and low sides. "
        "A SICK TiM571 2-D lidar on the Husky localizes it against the hangar map while it drives and detects obstacles. 160 coded "
        "checkerboard targets on the walls, surveyed once, give every scan its pose.", body))
    s.append(Paragraph(
        "<b>Software.</b> Python with Open3D ray casting. The code has a strict boundary between a <i>truth</i> side and a "
        "<i>pipeline</i> side. Only <font face='Courier'>hangarscan/truth</font> opens the object STL: it builds the scene, "
        "simulates the instruments from the true poses (FARO: range bias and noise, angular noise, incidence and range limits; lidar: "
        "range noise), and audits collisions and coverage after the run. <font face='Courier'>hangarscan/pipeline</font> never reads "
        "the object STL or any true pose (rules 7, 8, 12). It receives only what real instruments report: points and target "
        "centres in the sensor frame. <font face='Courier'>hangarscan/executor.py</font> is the only module that imports both sides. "
        "The object is placed exactly as in the uploaded STL (hangar frame), which matches GMR's sample run.", body))
    s.append(Paragraph("Scan strategy", h2))
    s.append(Paragraph("<b>1. Locate.</b> Each fixed scanner measures the coded targets it can see and fits its own pose. A scanner that sees fewer than four targets is left out of that run instead of stopping it.", body))
    s.append(Paragraph("<b>2. Detect.</b> Each fixed scanner makes a fast full-dome scan at 0.2 deg. Every return that the published hangar map does not explain, clustered, is the object; nothing about it is known in advance.", body))
    s.append(Paragraph("<b>3. Fine scans.</b> Each fixed scanner scans only the angular window around the object, with the step set for 8 mm point spacing on the object (standard density), up to 10 M points per scan. All fixed scanners work at the same time.", body))
    s.append(Paragraph("<b>4. Rover.</b> From what has been sensed, the planner lists floor cells under the object (each with a view radius set by the height of the surface above it) and the outline of the footprint with outward directions. An outline cell counts as seen only from a station on its outward side; cells that face two or more fixed scanners at a reasonable angle start as seen. The rover picks the station with the most unseen cells per second of travel and scan, drives there on an A* path through sensed-free floor with 1 m clearance, scans, and repeats (up to 20 stations or 1 h of work). What it scans is added to its obstacle map. Before every leg the lidar looks ahead; if the way is blocked, the rover stops and replans.", body))
    s.append(Paragraph("<b>5. Power.</b> Before each station the rover checks that it can drive there, scan and return to its dock with a 20 % battery reserve, for both the Husky and its FARO; if not it docks, charges and resumes (rule 3). Fixed scanners use mains power.", body))
    s.append(Paragraph("Position estimation", h2))
    s.append(Paragraph(
        "Every scan is placed at the pose its instrument estimates for itself. A FARO measures the centres of the coded targets in its "
        "own frame (noise 0.5 mm + 0.03 mm/m), and a weighted least-squares rigid fit (Kabsch) to the surveyed coordinates, with one "
        "outlier pass, gives its pose. The simulation installs every fixed scanner with an unknown error of 5 cm and 1 deg from its "
        "drawing, and surveys the targets with 0.7 mm error. In the 787 run the estimated fixed-scanner positions were within "
        "0.1 to 1.6 mm of the truth and the rover station positions within 0.1 to 0.9 mm. While driving, the rover's lidar "
        "localization error (3 cm) moves the true robot off its estimated path; the truth audits the true path. If a rover station "
        "sees fewer than four targets, its scan is registered by point-to-plane ICP to the fixed-scanner cloud from the odometry pose.", body))
    s.append(Paragraph("Registration and merging", h2))
    s.append(Paragraph(
        "Each scan is transformed to the hangar frame at its estimated pose as soon as it is taken, then cropped to the hangar "
        "interior, stripped of points within 2.5 cm of the published hangar structure and the floor, and kept only within 0.4 m of "
        "the detected object. All scans are then merged on a 2 mm voxel grid (points in one voxel are averaged, which also reduces "
        "noise). Because every scanner is tied to the same surveyed targets, scans from the roof, the catwalks and the rover align "
        "without a joint adjustment. Output: one binary PLY in the hangar frame, x y z float plus a uchar sensor tag per point.", body))
    s.append(Paragraph("Collision safety (rules 11, 17)", h2))
    s.append(Paragraph(
        "The truth side checks the rover body (chassis and scanner mast) every 0.25 m along its true path against the object and the "
        "hangar, and checks every installed scanner and mount against the object, including equipment buried inside it. Each collision "
        "is shown in the 3-D view and logged with time, robot, part and position. The rover never touches the object by plan.", body))
    s.append(PageBreak())
    s.append(Paragraph("Results (simulation, truth-side audit)", h2))
    s.append(Paragraph("Boeing 787-10 as placed in GMR's STL, standard density:", body))
    s.append(kv_table([["Metric", "This system", "GMR sample run"],
                       ["Coverage within 3 mm (scored)", "56.8 %", "0.13 %"],
                       ["Coverage within 10 mm", "98.2 %", "n/a"],
                       ["Coverage within 100 mm", "99.4 %", "10.9 %"],
                       ["RMS point error", "1.36 mm", "about 20 mm"],
                       ["Time to full scan (simulated)", "24.4 min", "312 min"],
                       ["Rover stations", "20", "54"],
                       ["Collisions", "0", "0"],
                       ["Output points", "100.2 M", "0.30 M"]], [70 * mm, 45 * mm, 45 * mm]))
    s.append(Spacer(1, 4))
    s.append(Paragraph("Eight further test shapes, each at a random position and heading (quick density, 15 mm spacing; all 0 collisions):", body))
    s.append(kv_table([["Object", "Within 3 mm", "Within 10 mm", "Within 100 mm", "RMS", "Time"],
                       ["Wing panel on stands", "56.0 %", "98.8 %", "99.8 %", "1.49 mm", "6.4 min"],
                       ["Radome sphere", "49.1 %", "95.1 %", "96.8 %", "1.85 mm", "6.1 min"],
                       ["Small part 0.8 m, tilted", "19.5 %", "77.9 %", "94.0 %", "3.55 mm", "4.1 min"],
                       ["Inlet ring, tilted", "43.5 %", "91.0 %", "94.3 %", "2.47 mm", "6.3 min"],
                       ["Fuselage section on cradles", "52.4 %", "89.3 %", "91.9 %", "1.50 mm", "10.2 min"],
                       ["Tail fin", "39.0 %", "85.9 %", "88.2 %", "1.88 mm", "5.2 min"],
                       ["Rotor blade", "33.3 %", "59.3 %", "72.3 %", "2.18 mm", "10.2 min"],
                       ["Ground vehicle", "36.8 %", "62.4 %", "70.7 %", "1.79 mm", "6.3 min"]],
                      [60 * mm, 25 * mm, 25 * mm, 27 * mm, 22 * mm, 22 * mm]))
    s.append(Spacer(1, 4))
    s.append(Paragraph(
        "Edge cases placed in the hangar frame: a crate beside the rover dock (rover drives out, 0 collisions); a tower built into "
        "catwalk scanner N2 (N2 is left out, the run completes, the collision is recorded); a low part in the corner by the stairs "
        "(0 collisions with the lidar; 7 without it).", body))
    s.append(Paragraph("Limitations", h2))
    s.append(Paragraph(
        "Faces that rest on the floor, or sit lower than about 0.5 m above it and face down (rotor blade underside, vehicle underbody), "
        "are not visible from any station; they set the ceiling for low, flat objects. The lower nose of the 787 around the nose gear "
        "keeps a small gap (about 6 % of the nose area). Coverage within 3 mm is limited mainly by point density: at quick density "
        "the output is lighter but covers less at 3 mm. The FARO 3-D model in the viewer is built to the scanner's published "
        "dimensions with its two real joints (head azimuth, mirror spin); the Husky uses Clearpath's official meshes.", body))
    s.append(Paragraph("Submission items", h2))
    s.append(kv_table([["Item", "Where"],
                       ["Sensor configuration file", "config/hardware.json (field of view, range, resolution, noise, datasheet links)"],
                       ["GitHub repository and local run", "README.md: pip install -r requirements.txt; python run.py --object &lt;object.stl&gt; --out out/run1"],
                       ["Shareable link", "https://mikiye2k--hangar-scan-web.us-east.modal.run : upload an STL, live or background mode, download the PLY and the run report, 3-D playback (app.py, modal_app.py)"],
                       ["3-D simulation (rule 16)", "viewer/index.html: real models, joint movement, rover path, fields of view, fiducials, collisions, battery"]],
                      [60 * mm, 190 * mm]))
    return s


if __name__ == "__main__":
    build()
