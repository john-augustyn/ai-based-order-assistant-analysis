"""Fixed reference data for the sample generator: catalog, customers, carriers, calendar.

All companies, people, email domains and phone numbers are fictional.
"""
from datetime import date


def _p(desc, cat, small, bulk=None):
    return {"desc": desc, "cat": cat, "small": small, "bulk": bulk or small}


# sku -> description, category, qty range for small buyers, qty range for plants
CATALOG = {
    # Jacks and leveling
    "TJ-3500E": _p("Electric Tongue Jack 3500 lb", "jack", (1, 4), (10, 40)),
    "TJ-5000E": _p("Electric Tongue Jack 5000 lb", "jack", (1, 3), (10, 30)),
    "SJ-24S": _p("Scissor Stabilizer Jack 24in (pair)", "jack", (2, 8), (40, 120)),
    "LJ-H4K": _p("Hydraulic Leveling System Kit 4-Jack", "jack", (1, 2), (5, 15)),
    "LJ-H4L": _p("Hydraulic Leveling Jack Replacement Leg", "rvrepair", (1, 2)),
    "HY-LJF": _p("Leveling System Hydraulic Fluid 1qt", "rvrepair", (2, 6)),
    # Axles and running gear
    "AX-3500-80": _p("Trailer Axle 3500 lb 5-Lug 80in", "axle", (1, 2), (10, 40)),
    "AX-5200-89E": _p("Trailer Axle 5200 lb 6-Lug 89in w/ Electric Brakes", "axle", (1, 2), (10, 40)),
    "AX-7000-95E": _p("Trailer Axle 7000 lb 8-Lug 95in w/ Electric Brakes", "axle", (1, 2), (8, 30)),
    "HD-545": _p("Hub/Drum Assembly 5 on 4.5 10in", "running", (2, 8), (20, 60)),
    "HD-655": _p("Hub/Drum Assembly 6 on 5.5 12in", "running", (2, 6), (20, 40)),
    "BK-1316": _p("Bearing Kit 1-3/8 x 1-1/16 (3500 lb)", "running", (2, 12), (20, 80)),
    "BK-2512": _p("Bearing Kit 1-3/4 x 1-1/4 (5200-7000 lb)", "running", (2, 8), (20, 60)),
    "EB-10L": _p("Electric Brake Assembly 10in x 2-1/4 LH", "running", (1, 6), (20, 60)),
    "EB-10R": _p("Electric Brake Assembly 10in x 2-1/4 RH", "running", (1, 6), (20, 60)),
    "EB-12L": _p("Electric Brake Assembly 12in x 2 LH", "running", (1, 4), (20, 40)),
    "EB-12R": _p("Electric Brake Assembly 12in x 2 RH", "running", (1, 4), (20, 40)),
    "FU-UB-3": _p("U-Bolt Kit 1/2-20 for 3in Round Axle", "running", (2, 8), (40, 120)),
    # Lighting and wiring
    "LT-STT": _p("LED Stop/Turn/Tail Light Oval Red", "light", (2, 12), (100, 300)),
    "LM-AMB": _p("LED Clearance Marker Light Amber", "light", (6, 30), (200, 600)),
    "LM-RED": _p("LED Clearance Marker Light Red", "light", (6, 30), (200, 600)),
    "LP-PUCK": _p("LED Interior Puck Light 12V Warm White", "light", (10, 50), (200, 800)),
    "LP-PORCH": _p("LED Porch Light 12V", "light", (2, 12), (50, 200)),
    "WH-7RV": _p("7-Way RV Wiring Harness 8ft", "light", (2, 10), (30, 120)),
    # RV sealing
    "RV-BUTYL": _p("Butyl Tape 1/8 x 3/4 x 30ft (roll)", "rvseal", (6, 24), (40, 150)),
    "RV-SLT": _p("Self-Leveling Lap Sealant 10.3oz (case/12)", "rvseal", (2, 6), (20, 60)),
    # Hydraulic
    "HF-JIC8M": _p("JIC 37-deg Male Adapter -8 (1/2in)", "hyd", (20, 100)),
    "HF-JIC12M": _p("JIC 37-deg Male Adapter -12 (3/4in)", "hyd", (10, 50)),
    "HF-ORB8": _p("ORB Male to JIC Male Adapter -8", "hyd", (10, 50)),
    "HF-NPT6": _p("NPT Male 90-deg Elbow -6 (3/8in)", "hyd", (10, 50)),
    "HH-08-2W": _p("Hydraulic Hose 1/2in 2-Wire 3500 psi (ft)", "hyd", (50, 300)),
    "HH-12-4W": _p("Hydraulic Hose 3/4in 4-Wire 4000 psi (ft)", "hyd", (50, 200)),
    "QC-08": _p("Quick Coupler Set 1/2in ISO-A", "hyd", (4, 20)),
    "HA-0836": _p("Hose Assembly 1/2in x 36in JIC Female Swivel Both Ends", "hyd", (6, 40)),
    # Fasteners
    "FB-G5-3816": _p("Hex Bolt Grade 5 3/8-16 x 1-1/2 (box/50)", "fast", (2, 10), (20, 60)),
    "FB-G8-1213": _p("Hex Bolt Grade 8 1/2-13 x 3 (box/25)", "fast", (2, 8), (10, 40)),
    "FN-3816": _p("Serrated Flange Nut 3/8-16 (box/100)", "fast", (2, 10), (20, 60)),
    "FS-SD10-075": _p("Self-Drilling Screw #10 x 3/4 Hex Washer Head (box/1000)", "fast", (2, 10), (40, 150)),
    "FS-SD12-100": _p("Self-Drilling Screw #12 x 1 Hex Washer Head (box/1000)", "fast", (2, 10), (40, 120)),
    "FL-516-3": _p("Lag Screw 5/16 x 3 Zinc (box/100)", "fast", (1, 6), (10, 40)),
    # Shop / MRO
    "MR-GD45": _p("Grinding Disc 4-1/2in 36 Grit (box/25)", "mro", (2, 10)),
    "MR-CO45": _p("Cut-Off Wheel 4-1/2 x .045 (box/50)", "mro", (2, 10)),
    "MR-CF5": _p("Semi-Synthetic Cutting Fluid 5gal", "mro", (1, 4)),
    "MR-GLN-L": _p("Nitrile Gloves 6 mil L (box/100)", "mro", (5, 20)),
    "MR-TWL": _p("Shop Towels Red (box/200)", "mro", (2, 10)),
    "MR-PTFE": _p("PTFE Thread Sealant Paste 8oz", "mro", (2, 12)),
    "MR-PEN": _p("Penetrating Oil 11oz (case/12)", "mro", (1, 4)),
}

# Which product categories each customer type buys, with weights.
CATEGORY_WEIGHTS = {
    "plant": {"axle": 3, "running": 2, "jack": 2, "light": 3, "rvseal": 2, "fast": 3},
    "dealer": {"jack": 2, "running": 3, "light": 3, "rvrepair": 1, "rvseal": 1},
    "shop": {"hyd": 4, "fast": 3, "mro": 3},
    "trailer": {"axle": 1, "running": 3, "light": 2, "hyd": 1, "fast": 1, "mro": 1},
}
LINES_PER_ORDER = {"plant": (1, 4), "dealer": (1, 3), "shop": (1, 4), "trailer": (1, 3)}
CUSTOMER_TYPE_WEIGHT = {"plant": 3.0, "shop": 2.0, "trailer": 1.5, "dealer": 1.3}


def _c(key, company, ctype, city, state, contacts, po_format=None, po_start=0, po_rate=0.0):
    return {
        "key": key, "company": company, "type": ctype, "city": city, "state": state,
        "contacts": contacts, "po_format": po_format, "po_start": po_start, "po_rate": po_rate,
    }


CUSTOMERS = [
    # RV manufacturing plants: always send a PO, mostly local delivery or LTL
    _c("prairie_creek", "Prairie Creek Coach", "plant", "Middlebury", "IN",
       [("Dana Yoder", "dyoder@prairiecreekcoach.com"), ("Luis Ortega", "lortega@prairiecreekcoach.com")],
       "PCC-{n}", 4310, 1.0),
    _c("northwind", "Northwind RV Manufacturing", "plant", "Elkhart", "IN",
       [("Steve Kauffman", "skauffman@northwindrv.com")], "45000{n:05d}", 18650, 1.0),
    _c("heron_lake", "Heron Lake Trailers", "plant", "Goshen", "IN",
       [("Mike Schrock", "mschrock@heronlaketrailers.com")], "HLT-{n}", 6480, 1.0),
    _c("bluestem", "Bluestem Towables", "plant", "Nappanee", "IN",
       [("Jenna Miller", "jmiller@bluestemtowables.com"), ("Aaron Weaver", "aweaver@bluestemtowables.com")],
       "BT-2026-{n:04d}", 180, 1.0),
    _c("wakarusa", "Wakarusa Specialty Vehicles", "plant", "Wakarusa", "IN",
       [("Ron Hochstetler", "rhochstetler@wakarusasv.com")], "WSV-{n}", 11640, 1.0),
    _c("sandhill", "Sandhill Fifth Wheel Co.", "plant", "Bristol", "IN",
       [("Carla Brenneman", "cbrenneman@sandhillfifthwheel.com")], "SFW-{n}", 2150, 1.0),
    _c("elkhart_valley", "Elkhart Valley Cargo", "plant", "Elkhart", "IN",
       [("Pat Lehman", "plehman@elkhartvalleycargo.com")], "EVC-{n}", 3200, 1.0),
    # RV dealers: parcel shipments of replacement parts
    _c("windmill", "Windmill Point RV Center", "dealer", "Holland", "MI",
       [("Jeff Vanderveen", "jvanderveen@windmillpointrv.com")], "WPR-{n}", 1100, 0.6),
    _c("maumee", "Maumee Valley RV", "dealer", "Toledo", "OH",
       [("Karen Szymanski", "parts@maumeevalleyrv.com")]),
    _c("lone_star", "Lone Star RV Outfitters", "dealer", "Amarillo", "TX",
       [("Travis Coleman", "tcoleman@lonestarrvoutfitters.com")], "LS{n}", 7700, 0.5),
    _c("gulf_breeze", "Gulf Breeze RV Sales", "dealer", "Pensacola", "FL",
       [("Monique Thibodeaux", "service@gulfbreezerv.com")]),
    _c("saguaro", "Saguaro RV & Marine", "dealer", "Mesa", "AZ",
       [("Ray Estrada", "ray@saguarorvmarine.com")]),
    _c("hoosier", "Hoosier Heartland RV", "dealer", "Indianapolis", "IN",
       [("Brad Wenger", "bwenger@hoosierheartlandrv.com")], "HHRV-{n}", 500, 0.5),
    _c("great_lakes", "Great Lakes Camper Service", "dealer", "Traverse City", "MI",
       [("Ellen Kowalski", "ellen@greatlakescamper.com")]),
    _c("buckeye", "Buckeye Trail RV", "dealer", "Columbus", "OH",
       [("Darnell Hayes", "dhayes@buckeyetrailrv.com")], "BTRV-{n}", 300, 0.5),
    _c("ozark", "Ozark Mountain RV", "dealer", "Springfield", "MO",
       [("Cody Barnes", "cbarnes@ozarkmountainrv.com")]),
    _c("smoky", "Smoky Ridge RV", "dealer", "Pigeon Forge", "TN",
       [("Lisa Hatfield", "lhatfield@smokyridgerv.com")]),
    # Machine and hydraulic shops
    _c("kessler", "Kessler Precision Machining", "shop", "Elkhart", "IN",
       [("Amy Kessler", "office@kesslerprecision.com")], "KPM-{n}", 900, 0.3),
    _c("st_joe", "St. Joe Valley Hydraulics", "shop", "Mishawaka", "IN",
       [("Andre Lewis", "alewis@stjoevalleyhydraulics.com")], "SJV-{n}", 2400, 0.3),
    _c("concord", "Concord Tool & Die", "shop", "Elkhart", "IN",
       [("Gary Bontrager", "gbontrager@concordtooldie.com")]),
    _c("benton", "Benton Fabrication", "shop", "Goshen", "IN",
       [("Rosa Alvarez", "ralvarez@bentonfab.com")]),
    _c("michiana", "Michiana Machine Works", "shop", "South Bend", "IN",
       [("Phil Nowak", "pnowak@michianamachine.com")], "MMW-{n}", 6100, 0.3),
    _c("riverside", "Riverside CNC", "shop", "Bristol", "IN",
       [("Kevin Tran", "kevin@riversidecnc.com")]),
    # Trailer repair / upfit
    _c("crossroads", "Crossroads Trailer Repair", "trailer", "Elkhart", "IN",
       [("Joe Stutzman", "joe@crossroadstrailer.com")]),
    _c("pioneer", "Pioneer Upfit & Trailer", "trailer", "Fort Wayne", "IN",
       [("Amber Collins", "acollins@pioneerupfit.com")], "PUT-{n:04d}", 380, 0.4),
]
CUSTOMERS_BY_KEY = {c["key"]: c for c in CUSTOMERS}

# Cities served by Ridgeline's own delivery trucks, and the route that covers each.
TRUCK_ROUTES = {
    "Middlebury": 1, "Bristol": 1, "Elkhart": 2, "Goshen": 2,
    "Nappanee": 3, "Wakarusa": 3, "Mishawaka": 4, "South Bend": 4,
}

# Business days in transit from Elkhart by parcel ground, by destination state.
PARCEL_TRANSIT_DAYS = {
    "IN": (1, 1), "MI": (1, 2), "OH": (1, 2), "MO": (2, 3), "TN": (2, 3),
    "FL": (3, 4), "TX": (3, 4), "AZ": (4, 5),
}

PARCEL_CARRIERS = ("UPS", "FedEx")
LTL_CARRIERS = ("Estes Express", "R+L Carriers", "Old Dominion")
UNTRACKED_CARRIERS = ("Ridgeline Truck", "Will Call")
ALL_CARRIERS = PARCEL_CARRIERS + LTL_CARRIERS + UNTRACKED_CARRIERS

STATUSES = (
    "Processing", "Shipped", "In Transit", "Out for Delivery", "Delivered",
    "Delayed", "Backordered", "Partially Shipped", "Cancelled",
)
OPEN_STATUSES = tuple(s for s in STATUSES if s not in ("Delivered", "Cancelled"))

# Days Ridgeline is closed and carriers don't pick up or deliver.
HOLIDAYS = {
    date(2026, 7, 3),    # Independence Day (observed)
    date(2026, 9, 7),    # Labor Day
    date(2026, 11, 26),  # Thanksgiving
    date(2026, 11, 27),  # Day after Thanksgiving
}

# Names that show up on proofs of delivery.
SIGNERS = [
    "K. YODER", "R. MILLER", "T. SCHROCK", "D. HELMUTH", "A. BONTRAGER", "M. GARCIA",
    "S. WEAVER", "L. NGUYEN", "B. JOHNSON", "C. TROYER", "E. LAMBRIGHT", "P. HOOLEY",
    "J. SMITH", "R. PATEL", "N. GRABER", "D. ROSS",
]


# ---------------------------------------------------------------- price list
# List prices (USD) as of the snapshot. sku -> (unit, list price, break 1 qty, break 2 qty).
# Break 1 is 5% off list and break 2 is 10% off, at or above the given quantity.
# Hand-set to plausible distributor levels; all prices are fictional.
PRICE_EFFECTIVE = date(2026, 10, 1)
PRICE_VALID_THROUGH = date(2026, 12, 31)
BREAK_DISCOUNTS = (0.05, 0.10)
PRICES = {
    "TJ-3500E": ("ea", "169.00", 5, 10),
    "TJ-5000E": ("ea", "209.00", 5, 10),
    "SJ-24S": ("pair", "64.50", 10, 40),
    "LJ-H4K": ("kit", "1849.00", 5, 10),
    "LJ-H4L": ("ea", "289.00", 5, 10),
    "HY-LJF": ("qt", "12.75", 12, 48),
    "AX-3500-80": ("ea", "259.00", 10, 40),
    "AX-5200-89E": ("ea", "489.00", 10, 40),
    "AX-7000-95E": ("ea", "739.00", 8, 30),
    "HD-545": ("ea", "54.90", 10, 40),
    "HD-655": ("ea", "79.50", 10, 40),
    "BK-1316": ("kit", "14.25", 20, 80),
    "BK-2512": ("kit", "19.80", 20, 60),
    "EB-10L": ("ea", "46.40", 10, 40),
    "EB-10R": ("ea", "46.40", 10, 40),
    "EB-12L": ("ea", "58.90", 10, 40),
    "EB-12R": ("ea", "58.90", 10, 40),
    "FU-UB-3": ("kit", "21.60", 20, 80),
    "LT-STT": ("ea", "18.95", 50, 200),
    "LM-AMB": ("ea", "3.45", 100, 400),
    "LM-RED": ("ea", "3.45", 100, 400),
    "LP-PUCK": ("ea", "6.20", 100, 400),
    "LP-PORCH": ("ea", "24.50", 25, 100),
    "WH-7RV": ("ea", "38.75", 25, 100),
    "RV-BUTYL": ("roll", "8.60", 24, 100),
    "RV-SLT": ("case", "86.40", 10, 40),
    "HF-JIC8M": ("ea", "3.40", 50, 200),
    "HF-JIC12M": ("ea", "6.85", 50, 200),
    "HF-ORB8": ("ea", "3.95", 50, 200),
    "HF-NPT6": ("ea", "4.60", 50, 200),
    "HH-08-2W": ("ft", "5.40", 100, 250),
    "HH-12-4W": ("ft", "11.20", 100, 250),
    "QC-08": ("set", "42.00", 10, 40),
    "HA-0836": ("ea", "27.50", 25, 100),
    "FB-G5-3816": ("box", "18.90", 10, 40),
    "FB-G8-1213": ("box", "32.50", 10, 40),
    "FN-3816": ("box", "14.80", 10, 40),
    "FS-SD10-075": ("box", "42.00", 25, 100),
    "FS-SD12-100": ("box", "45.50", 25, 100),
    "FL-516-3": ("box", "24.90", 10, 40),
    "MR-GD45": ("box", "31.50", 10, 40),
    "MR-CO45": ("box", "44.00", 10, 40),
    "MR-CF5": ("pail", "109.00", 4, 12),
    "MR-GLN-L": ("box", "13.90", 20, 60),
    "MR-TWL": ("box", "21.50", 10, 40),
    "MR-PTFE": ("ea", "9.80", 12, 48),
    "MR-PEN": ("case", "58.00", 4, 12),
}
