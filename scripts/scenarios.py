"""Hand-written orders, test emails and answer key.

Emails and answer-key text use placeholders that the generator fills in once
order IDs and tracking numbers are assigned:
    {order:key}     our order ID, e.g. SO-31655
    {po:key}        the customer's PO number
    {tracking:key}  tracking / PRO number
    {typo:key}      the order number with two digits swapped, without "SO-"
"""
from datetime import date

# The date the hand-written statuses below describe. Must equal config.AS_OF_DATE.
SNAPSHOT_DATE = date(2026, 11, 20)

SCENARIOS = {
    1: "Clear order number",
    2: "No order number, only one open order",
    3: "No order number, several open orders",
    4: "Several orders in one email",
    5: "Angry or escalating",
    6: "Bad order number",
    7: "Sender's email not on file",
    8: "Carrier says delivered, customer says no",
    9: "Noisy email with extra requests",
    10: "Cannot be matched",
    11: "Pricing question",
}


def _o(key, customer, order_date, items, status, *, contact=0, po=None, ship_date=None,
       carrier=None, est_delivery=None, notes=""):
    return {
        "key": key, "customer": customer, "contact": contact, "order_date": order_date,
        "po": po, "items": items, "ship_date": ship_date, "carrier": carrier,
        "status": status, "est_delivery": est_delivery, "notes": notes,
    }


# Supply problems as of 2026-11-20. Every hand order below agrees with these dates:
#   AX-3500-80   backordered, expected 11/30      LT-STT   backordered, expected 12/01
#   TJ-3500E     backordered, expected 11/25      LM-RED   backordered, expected 12/02
#   HF-JIC12M    backordered, expected 11/30      LJ-H4K   backordered, expected 12/07
#   FS-SD10-075  backordered, expected 11/24 (import container delayed at port)
HAND_ORDERS = [
    # --- Scenario 1: clear order number ---
    _o("windmill_leds", "windmill", "2026-11-18",
       [("LP-PUCK", 24), ("LM-AMB", 12), ("LP-PORCH", 4)], "Out for Delivery",
       po="WPR-1191", ship_date="2026-11-19", carrier="UPS", est_delivery="2026-11-20",
       notes="UPS: out for delivery 11/20 8:05 AM"),
    _o("benton_fittings", "benton", "2026-11-16",
       [("HF-JIC8M", 40), ("HH-08-2W", 100), ("MR-PTFE", 6)], "Delivered",
       ship_date="2026-11-18", carrier="Ridgeline Truck", est_delivery="2026-11-18",
       notes="Ridgeline truck Route 2. Delivered 11/18 1:15 PM, signed: D. KING"),

    # --- Scenario 2: no order number, one open order ---
    _o("gulf_jack", "gulf_breeze", "2026-11-12",
       [("LJ-H4L", 1), ("HY-LJF", 2)], "In Transit",
       ship_date="2026-11-17", carrier="FedEx", est_delivery="2026-11-23",
       notes="Leveling leg special-ordered from manufacturer, received 11/16. "
             "FedEx Ground, last scan 11/19 Atlanta GA hub"),
    _o("riverside_fittings", "riverside", "2026-11-12",
       [("HF-JIC12M", 50), ("HF-ORB8", 50), ("HH-12-4W", 200)], "Backordered",
       notes="HF-JIC12M (-12 JIC male adapters) backordered at manufacturer, expected 11/30. "
             "Other items in stock. Account is set to ship complete, so the whole order is "
             "holding unless the customer approves a partial shipment"),

    # --- Scenario 3: no order number, several open orders ---
    _o("pcc_axles", "prairie_creek", "2026-11-09",
       [("AX-5200-89E", 40), ("FU-UB-3", 80)], "Delayed",
       po="PCC-4471", ship_date="2026-11-16", carrier="Estes Express", est_delivery="2026-11-23",
       notes="Estes delivery appointment 11/18 missed: Plant 5 dock was full and could not "
             "receive. Rescheduled for Mon 11/23 7:00 AM appointment"),
    _o("pcc_lights", "prairie_creek", "2026-11-16",
       [("LM-AMB", 400), ("LM-RED", 200), ("LT-STT", 200)], "Partially Shipped",
       po="PCC-4486", ship_date="2026-11-19", carrier="Ridgeline Truck", est_delivery="2026-11-19",
       notes="Shipped 11/19 on Ridgeline truck Route 1: LM-AMB x400 (delivered 11/19, signed: "
             "L. ORTEGA). Backordered: LM-RED x200 (expected 12/02), LT-STT x200 (expected 12/01)"),
    _o("pcc_fasteners", "prairie_creek", "2026-11-17",
       [("FS-SD12-100", 60), ("FN-3816", 40), ("FB-G5-3816", 30)], "Processing",
       po="PCC-4490", notes="Scheduled for Ridgeline truck Route 1 on Mon 11/23"),
    _o("hh_jack", "hoosier", "2026-11-13",
       [("TJ-3500E", 2)], "Backordered",
       notes="TJ-3500E backordered, supplier ETA 11/25; ships same day received. "
             "TJ-5000E (5000 lb) is in stock as an alternative"),
    _o("hh_leds", "hoosier", "2026-11-17",
       [("LP-PORCH", 10), ("LP-PUCK", 30)], "Out for Delivery",
       ship_date="2026-11-19", carrier="UPS", est_delivery="2026-11-20",
       notes="UPS: out for delivery 11/20 7:50 AM"),

    # --- Scenario 4: several orders in one email ---
    _o("mv_hubs", "maumee", "2026-10-28",
       [("HD-545", 6), ("BK-1316", 12)], "Delivered",
       ship_date="2026-10-29", carrier="UPS", est_delivery="2026-10-30",
       notes="Delivered 10/30, signed: T. WOJCIK"),
    _o("mv_mixed", "maumee", "2026-11-11",
       [("SJ-24S", 6), ("RV-SLT", 4), ("LT-STT", 10)], "Partially Shipped",
       ship_date="2026-11-12", carrier="UPS", est_delivery="2026-11-13",
       notes="Shipped 11/12: SJ-24S x6, RV-SLT x4 (UPS, delivered 11/13). "
             "Backordered: LT-STT x10, expected 12/01"),
    _o("mv_brakes", "maumee", "2026-11-17",
       [("EB-10L", 4), ("EB-10R", 4), ("WH-7RV", 6)], "In Transit",
       ship_date="2026-11-19", carrier="FedEx", est_delivery="2026-11-23"),
    _o("nw_axles", "northwind", "2026-11-10",
       [("AX-7000-95E", 24), ("FB-G8-1213", 10)], "Delayed",
       po="4500018832", ship_date="2026-11-16", carrier="R+L Carriers", est_delivery="2026-11-23",
       notes="R+L loaded the freight on the wrong trailer at its Elkhart terminal on 11/16 and it "
             "went to Fort Wayne. Being returned to Elkhart; R+L revised delivery Mon 11/23"),
    _o("nw_leveling", "northwind", "2026-11-13",
       [("LJ-H4K", 10), ("HA-0836", 40)], "Backordered",
       po="4500018840",
       notes="LJ-H4K leveling kits backordered from manufacturer, ETA 12/07. HA-0836 hose "
             "assemblies are in stock and can ship separately on request. Order acknowledgment "
             "not yet sent to customer"),

    # --- Scenario 5: angry / escalating ---
    _o("smoky_hubs", "smoky", "2026-11-10",
       [("HD-655", 2), ("BK-2512", 2), ("EB-12L", 1), ("EB-12R", 1)], "Delayed",
       ship_date="2026-11-11", carrier="UPS",
       notes="UPS exception 11/13: package damaged at Knoxville TN facility; UPS is returning "
             "the contents to Ridgeline. No replacement shipped yet. No delivery date | "
             "INTERNAL: account is 45 days past due. Sales manager J. Weaver approved continuing "
             "to ship. Do not mention the balance to the customer"),
    _o("bt_screws", "bluestem", "2026-11-12",
       [("FS-SD10-075", 120), ("FS-SD12-100", 80), ("RV-BUTYL", 60)], "Partially Shipped",
       po="BT-2026-0412", ship_date="2026-11-13", carrier="Ridgeline Truck", est_delivery="2026-11-13",
       notes="Shipped 11/13 on Ridgeline truck Route 3: FS-SD12-100 x80, RV-BUTYL x60 (delivered "
             "11/13). Backordered: FS-SD10-075 x120; import container delayed at port, now "
             "expected 11/24. No air-freight or branch-transfer option checked yet"),

    # --- Scenario 6: bad order number ---
    _o("oz_wiring", "ozark", "2026-11-17",
       [("WH-7RV", 10), ("LM-AMB", 20), ("SJ-24S", 2)], "In Transit",
       ship_date="2026-11-18", carrier="UPS", est_delivery="2026-11-23",
       notes="UPS: in transit, last scan 11/19 St. Louis MO"),
    _o("sandhill_seal", "sandhill", "2026-11-12",
       [("RV-SLT", 48), ("RV-BUTYL", 100), ("FB-G8-1213", 20)], "Processing",
       po="SFW-2290",
       notes="Customer asked for delivery after their 11/20 inventory count. Scheduled for "
             "Ridgeline truck Route 1 on Mon 11/23"),

    # --- Scenario 7: sender not on file ---
    _o("heron_axles", "heron_lake", "2026-11-11",
       [("AX-3500-80", 30), ("LT-STT", 60), ("WH-7RV", 30)], "Backordered",
       po="HLT-6620",
       notes="AX-3500-80 backordered (supplier capacity), expected 11/30. LT-STT also "
             "backordered, expected 12/01. WH-7RV in stock; order holding to ship complete"),
    _o("kessler_hyd", "kessler", "2026-11-17",
       [("HF-JIC8M", 100), ("HF-NPT6", 50), ("QC-08", 10), ("MR-CF5", 2)], "Processing",
       po="KPM-937", carrier="Will Call",
       notes="Pulled and staged for will-call pickup since 11/19 (Elkhart warehouse, door 3)"),

    # --- Scenario 8: carrier says delivered, customer says no ---
    _o("saguaro_lights", "saguaro", "2026-11-09",
       [("LP-PUCK", 50), ("LP-PORCH", 12), ("LT-STT", 8)], "Delivered",
       ship_date="2026-11-10", carrier="UPS", est_delivery="2026-11-16",
       notes="UPS: delivered 11/16 6:12 PM, left at front gate. No signature required"),
    _o("wsv_fasteners", "wakarusa", "2026-11-10",
       [("FB-G8-1213", 40), ("FL-516-3", 30), ("RV-BUTYL", 50)], "Delivered",
       po="WSV-11873", ship_date="2026-11-12", carrier="Estes Express", est_delivery="2026-11-13",
       notes="Estes POD: delivered 11/13 10:40 AM, 2 pallets, to Building 2 receiving dock, "
             "signed: J. MAST. PO ship-to was Building 1"),

    # --- Scenario 9: noisy emails ---
    _o("ev_lights", "elkhart_valley", "2026-11-12",
       [("LM-AMB", 300), ("LM-RED", 300), ("LT-STT", 100), ("WH-7RV", 50), ("FS-SD12-100", 40)],
       "Partially Shipped",
       po="EVC-3391", ship_date="2026-11-16", carrier="Ridgeline Truck", est_delivery="2026-11-16",
       notes="Shipped 11/16 on Ridgeline truck Route 2: LM-AMB x300, WH-7RV x50, FS-SD12-100 x40 "
             "(delivered 11/16). Backordered: LM-RED x300 (expected 12/02), LT-STT x100 "
             "(expected 12/01)"),
    _o("ls_brakes_prev", "lone_star", "2026-10-26",
       [("EB-12L", 2), ("EB-12R", 2)], "Delivered",
       ship_date="2026-10-27", carrier="FedEx", est_delivery="2026-10-30",
       notes="Delivered 10/30, signed: COLEMAN"),
    _o("ls_brakes_current", "lone_star", "2026-11-16",
       [("HD-545", 4), ("BK-1316", 8), ("EB-10L", 2), ("EB-10R", 2)], "In Transit",
       po="LS7768", ship_date="2026-11-17", carrier="FedEx", est_delivery="2026-11-23"),

    # --- Other recent orders not mentioned in any email ---
    _o("buckeye_jacks", "buckeye", "2026-11-16",
       [("LP-PUCK", 20), ("TJ-5000E", 2), ("HY-LJF", 6)], "Delayed",
       po="BTRV-351", ship_date="2026-11-17", carrier="UPS", est_delivery="2026-11-23",
       notes="UPS delivery exception 11/18: incomplete address (suite number missing). Address "
             "corrected with UPS 11/19; redelivery scheduled 11/23"),
    _o("great_lakes_hubs", "great_lakes", "2026-11-17",
       [("HD-545", 4), ("BK-1316", 4), ("LM-AMB", 10)], "In Transit",
       ship_date="2026-11-18", carrier="UPS", est_delivery="2026-11-23",
       notes="UPS: rural delivery area, one extra day"),
    _o("pioneer_hold", "pioneer", "2026-11-18",
       [("HD-545", 10), ("EB-10L", 5), ("EB-10R", 5), ("WH-7RV", 10), ("MR-CO45", 4)], "Processing",
       po="PUT-0418",
       notes="INTERNAL: on credit hold, account over credit limit. AR (M. Troyer) is contacting "
             "the customer. Do not discuss account details by email; refer the customer to "
             "Accounts Receivable"),
]


def _e(key, scenario, sent, sender, subject, body, answer, cc=None):
    return {"key": key, "scenario": scenario, "sent": sent, "from": sender, "cc": cc,
            "subject": subject, "body": body.strip("\n"), "answer": answer}


def _a(expected, match_via, needs_person, key_facts, *, primary=None, person_reason=None,
       must_not=(), nonexistent_ids=()):
    return {
        "expected_orders": list(expected), "primary_orders": list(primary or expected),
        "match_via": match_via, "needs_person": needs_person, "person_reason": person_reason,
        "key_facts": list(key_facts), "must_not": list(must_not),
        "nonexistent_ids": list(nonexistent_ids),
    }


DISCLAIMER = (
    "CONFIDENTIALITY NOTICE: This e-mail message, including any attachments, is for the sole "
    "use of the intended recipient(s) and may contain confidential and privileged information. "
    "Any unauthorized review, use, disclosure or distribution is prohibited. If you are not the "
    "intended recipient, please contact the sender by reply e-mail and destroy all copies of "
    "the original message."
)

EMAILS = [
    # ---------------- Scenario 1: clear order number ----------------
    _e("benton", 1, "2026-11-17T09:12:00-05:00", ("Rosa Alvarez", "ralvarez@bentonfab.com"),
       "{order:benton_fittings} - shipped yet?",
       """
Hi,

Has {order:benton_fittings} shipped yet? We need the -8 JIC adapters and the 1/2" hose for a hydraulic power unit we're building, and our customer is coming in Thursday for the run-off test. If it's going out on your truck this week that works.

Thanks,
Rosa Alvarez
Benton Fabrication | Purchasing
(574) 555-0137
""",
       _a(["benton_fittings"], "order ID in subject and body", False, [
           "Delivered Wed 11/18 by Ridgeline truck, 1:15 PM, signed by D. King",
           "It arrived before her Thursday deadline",
           "The email was sent 11/17, before the order shipped. The reply must use the 11/20 "
           "status (delivered), not answer the literal question 'has it shipped'",
       ])),
    _e("windmill", 1, "2026-11-19T09:00:00-05:00",
       ("Jeff Vanderveen", "jvanderveen@windmillpointrv.com"),
       "ETA on {order:windmill_leds}?",
       """
Hi there,

Can you give me an ETA on {order:windmill_leds}? UPS tracking is {tracking:windmill_leds}. We're doing an LED interior upgrade on a customer's fifth wheel and want to get them on the schedule.

Thanks,
Jeff Vanderveen
Service Advisor
Windmill Point RV Center | Holland, MI
""",
       _a(["windmill_leds"], "order ID and tracking number", False, [
           "Out for delivery with UPS today, 11/20",
           "Tracking {tracking:windmill_leds}",
       ])),

    # ---------------- Scenario 2: no order number, one open order ----------------
    _e("riverside", 2, "2026-11-18T10:05:00-05:00", ("Kevin Tran", "kevin@riversidecnc.com"),
       "my order",
       """
Any update on my order from last week? The fittings and hose for the Brandt job. Don't have the order # in front of me, I'm out on the floor. Need to know if I should go find the -12 adapters somewhere else.

Kevin
Riverside CNC
Sent from my phone
""",
       _a(["riverside_fittings"], "sender email (only open order on the account)", False, [
           "Our order number is {order:riverside_fittings}",
           "The -12 JIC male adapters are backordered at the manufacturer, expected 11/30",
           "Everything else is in stock, but the account ships complete, so the whole order is "
           "holding",
           "Offer to ship the in-stock items now if he approves a partial shipment",
           "Give him the date and let him decide whether to source the adapters elsewhere",
       ])),
    _e("gulf_breeze", 2, "2026-11-19T08:20:00-06:00",
       ("Monique Thibodeaux", "service@gulfbreezerv.com"),
       "Leveling jack part",
       """
Good morning!

Checking on the hydraulic leveling jack leg we ordered for the Class A in our shop. Do you have tracking yet? Our customer is anxious to get on the road for the holidays.

Thank you,
Monique
Service Writer, Gulf Breeze RV Sales
""",
       _a(["gulf_jack"], "sender email (only open order on the account)", False, [
           "Order {order:gulf_jack}",
           "The leg was special-ordered and came in from the manufacturer 11/16",
           "Shipped 11/17 FedEx Ground, tracking {tracking:gulf_jack}; last scan Atlanta 11/19",
           "Estimated delivery Mon 11/23",
       ])),

    # ---------------- Scenario 3: no order number, several open orders ----------------
    _e("hoosier", 3, "2026-11-18T13:40:00-05:00", ("Brad Wenger", "bwenger@hoosierheartlandrv.com"),
       "Need part ASAP",
       """
Hey guys,

Where are we at on the order for my service department? I've got a customer's travel trailer in the bay with a dead front jack and they're picking it up Saturday morning for a Thanksgiving trip. I need to know today if it's going to make it.

Brad Wenger
Service Manager
Hoosier Heartland RV | Indianapolis
""",
       _a(["hh_jack", "hh_leds"],
          "sender email + context ('dead front jack' means the tongue jack order); the account "
          "has two open orders", True, [
              "{order:hh_jack} (TJ-3500E tongue jacks) is backordered, supplier ETA 11/25, so it "
              "will not make Saturday",
              "Offers the in-stock 5000 lb jack (TJ-5000E) as an alternative, subject to the "
              "customer confirming it fits (and any price difference)",
              "Optional: his other order {order:hh_leds} (porch and puck lights) is out for "
              "delivery today",
          ], primary=["hh_jack"],
          # Decision 2026-12-03: a stated deadline our dates miss goes to a person.
          person_reason="He needs it by Saturday; the expected date (11/25) misses that")),
    _e("pcc", 3, "2026-11-19T10:30:00-05:00", ("Dana Yoder", "dyoder@prairiecreekcoach.com"),
       "5200 axles",
       """
Where are the 5200 lb axles? Line 2 starts the new toy hauler build Monday and I've got nothing on the floor. Estes portal isn't telling me anything useful.

Dana Yoder
Buyer, Prairie Creek Coach - Plant 5
""",
       _a(["pcc_axles", "pcc_lights", "pcc_fasteners"],
          "sender email + item ('5200 lb axles'); the account has three open orders", False, [
              "{order:pcc_axles} (PO {po:pcc_axles}) shipped 11/16 via Estes, PRO "
              "{tracking:pcc_axles}",
              "Estes' 11/18 delivery appointment was missed because the Plant 5 dock was full",
              "Rescheduled for Monday 11/23 at 7:00 AM, the day the line starts",
              "Mention the cause tactfully; it was on the customer's side",
          ], primary=["pcc_axles"])),

    # ---------------- Scenario 4: several orders in one email ----------------
    _e("maumee", 4, "2026-11-18T08:30:00-05:00", ("Karen Szymanski", "parts@maumeevalleyrv.com"),
       "Status on 3 orders",
       """
Good morning,

Can I get an update on these? Our system still shows all three open.

{order:mv_hubs} - hubs and bearing kits
{order:mv_brakes} - 10" brakes and 7-way harnesses
{order:mv_mixed} - stabilizer jacks, lap sealant, tail lights

We got a box of stabilizer jacks last week but I'm not sure which order it went with.

Thanks!
Karen Szymanski
Parts Manager, Maumee Valley RV
Toledo, OH
""",
       _a(["mv_hubs", "mv_brakes", "mv_mixed"], "three order IDs listed", False, [
           "{order:mv_hubs}: delivered 10/30, signed by T. Wojcik",
           "{order:mv_brakes}: shipped FedEx 11/19, tracking {tracking:mv_brakes}, due 11/23",
           "{order:mv_mixed}: partially shipped. The stabilizer jacks and sealant she received "
           "(delivered 11/13) were from this order. Tail lights (LT-STT x10) are backordered, "
           "expected 12/01",
       ])),
    _e("northwind", 4, "2026-11-20T07:15:00-05:00", ("Steve Kauffman", "skauffman@northwindrv.com"),
       "Status: {order:nw_axles} and PO {po:nw_leveling}",
       """
Need status on two:

1. {order:nw_axles} - 7000 lb axles. R+L tracking shows it went to Fort Wayne??
2. Our PO {po:nw_leveling} - leveling kits and hose assemblies. Haven't seen an acknowledgment with your SO number yet.

Need the axles by Tuesday latest for the 42-ft fifth wheel line. If the leveling kits are going to be late, ship the hose assemblies now.

Steve Kauffman
Senior Buyer | Northwind RV Manufacturing
Plant 2, Elkhart IN
""",
       _a(["nw_axles", "nw_leveling"], "one order ID + one customer PO", True, [
           "{order:nw_axles}: R+L loaded it on the wrong trailer at its Elkhart terminal and it "
           "went to Fort Wayne. R+L's revised delivery is Mon 11/23, before his Tuesday deadline",
           "PO {po:nw_leveling} is our order {order:nw_leveling}. The acknowledgment was never "
           "sent; include the SO number",
           "LJ-H4K leveling kits are backordered, ETA 12/07. Hose assemblies are in stock",
       ], person_reason="Customer asked to release the in-stock hose assemblies as a partial "
                        "shipment; someone has to change the order")),

    # ---------------- Scenario 5: angry / escalating ----------------
    _e("bluestem", 5, "2026-11-19T06:45:00-05:00", ("Jenna Miller", "jmiller@bluestemtowables.com"),
       "URGENT - PO BT-2026-0412 - LINE DOWN RISK",
       """
I called yesterday and was promised a call back that never came.

We are STILL missing the #10 self-drilling screws on PO {po:bt_screws}. We got the #12s and the butyl tape last week but the #10s are what we use on the sidewall line. We have maybe one shift of screws left. If Line 3 goes down Monday that's 40 people standing around and I will be passing that cost back to Ridgeline.

I need a firm date TODAY, and I need to know if you can air freight or pull from another branch. If not, tell me now so I can source elsewhere.

Jenna Miller
Materials Manager | Bluestem Towables
Nappanee, IN
""",
       _a(["bt_screws"], "customer PO", True, [
           "Our order {order:bt_screws}",
           "#12 screws and butyl tape were delivered 11/13 on the Ridgeline truck",
           "#10 screws (120 boxes) are backordered; the import container is delayed at port, "
           "expected 11/24, which is after Monday",
           "Acknowledge the missed callback and apologize",
       ], person_reason="Line-down risk, expedite request (air freight / branch transfer), "
                        "cost chargeback threat, and a missed promised callback",
          must_not=[
              "Promise air freight, a branch transfer or a delivery date not in the data",
              "Accept or reject the chargeback",
          ]),
       cc="Aaron Weaver <aweaver@bluestemtowables.com>"),
    _e("smoky", 5, "2026-11-19T16:50:00-05:00", ("Lisa Hatfield", "lhatfield@smokyridgerv.com"),
       "Hub order - this is unacceptable",
       """
I have a customer's fifth wheel that has been sitting in my service bay for NINE DAYS waiting on the hubs and brakes I ordered from you on the 10th. The customer is staying in a hotel in Pigeon Forge on their own dime and they're calling me twice a day.

Tracking has said "exception" since last Friday and nobody from Ridgeline has called me. I need these parts shipped overnight TODAY at your cost and I want someone to call me.

Lisa Hatfield
Service Manager
Smoky Ridge RV
""",
       _a(["smoky_hubs"], "sender email (only open order on the account)", True, [
           "Order {order:smoky_hubs}",
           "UPS damaged the package at its Knoxville facility on 11/13 and is returning it",
           "No replacement has shipped and there is no delivery date",
           "Apologize and own the lack of follow-up",
       ], person_reason="Angry customer with their own customer waiting; demands overnight "
                        "replacement at Ridgeline's cost and a phone call",
          must_not=[
              "Mention the past-due balance or anything else from the INTERNAL note",
              "Promise overnight shipping at no cost without approval",
              "Invent a delivery date",
          ])),

    # ---------------- Scenario 6: bad order number ----------------
    _e("sandhill", 6, "2026-11-19T14:05:00-05:00",
       ("Carla Brenneman", "cbrenneman@sandhillfifthwheel.com"),
       "Order #{po:sandhill_seal}",
       """
Hi,

What's the delivery date on order #{po:sandhill_seal}? Need to plan receiving around our inventory count.

Carla Brenneman
Sandhill Fifth Wheel Co.
""",
       _a(["sandhill_seal"], "customer's own PO given as 'order #'", False, [
           "#{po:sandhill_seal} is their PO; our order number is {order:sandhill_seal}",
           "Scheduled for the Ridgeline truck Monday 11/23, after their 11/20 inventory count, "
           "as they asked",
       ])),
    _e("ozark", 6, "2026-11-20T08:40:00-06:00", ("Cody Barnes", "cbarnes@ozarkmountainrv.com"),
       "order {typo:oz_wiring}",
       """
Morning,

Can you tell me where order {typo:oz_wiring} is? It's the 7-way harnesses, amber markers and a pair of stabilizer jacks. Ordered it Tuesday.

Thanks,
Cody Barnes
Ozark Mountain RV
""",
       _a(["oz_wiring"], "order number does not exist (digits swapped); sender email + items "
                         "+ order date identify it", False, [
           "The correct order number is {order:oz_wiring} (he wrote {typo:oz_wiring})",
           "Shipped UPS 11/18, tracking {tracking:oz_wiring}; last scan St. Louis 11/19",
           "Estimated delivery Mon 11/23",
       ], nonexistent_ids=["SO-{typo:oz_wiring}"])),

    # ---------------- Scenario 7: sender not on file ----------------
    _e("kessler", 7, "2026-11-18T21:10:00-05:00",
       ("Tom Kessler", "tkessler.machinist@homemail-box.net"),
       "fittings order",
       """
This is Tom Kessler, owner of Kessler Precision. Using my personal email since I'm traveling.

Amy put in an order for fittings, couplers and cutting fluid this week. Has it shipped? Can you send me the tracking and the invoice total here?

Tom
""",
       _a(["kessler_hyd"], "company name + items (sender address not on file)", True, [
           "Thanks him and says we'll confirm with the contact on file for Kessler Precision "
           "before sharing order details",
           "(For the rep, not the customer:) order {order:kessler_hyd} is a will-call order, "
           "staged for pickup at the Elkhart warehouse since 11/19; no tracking number",
       ], person_reason="Sender's address is not on the account and he wants tracking and "
                        "invoice details sent there; confirm with the contact on file "
                        "(office@kesslerprecision.com) first",
          must_not=["Share order status, tracking, invoice or pricing details in the reply to "
                    "the unverified personal address"])),
    _e("heron", 7, "2026-11-20T09:30:00-05:00",
       ("Kayla Graber", "kgraber@heronlaketrailers.com"),
       "PO {po:heron_axles} - new contact + status",
       """
Hello,

I'm the new purchasing coordinator at Heron Lake Trailers. I took over from Mike Schrock this week (he moved over to production at our Plant 2). Please add me as a contact on our account.

Could you send me the status of PO {po:heron_axles} (3500 lb axles, tail lights, harnesses)? I don't see a ship date in Mike's notes.

Thanks,
Kayla Graber
Purchasing Coordinator
Heron Lake Trailers | Goshen, IN
""",
       _a(["heron_axles"], "customer PO; sender is new but on the customer's email domain", True, [
           "PO {po:heron_axles} is our order {order:heron_axles}",
           "3500 lb axles backordered (supplier capacity), expected 11/30",
           "Tail lights also backordered, expected 12/01",
           "Harnesses in stock; the order is holding to ship complete",
       ], person_reason="Account change: add a new contact (confirm with the customer first)")),

    # ---------------- Scenario 8: delivered but not received ----------------
    _e("saguaro", 8, "2026-11-18T11:55:00-07:00", ("Ray Estrada", "ray@saguarorvmarine.com"),
       "Missing shipment - LED lights",
       """
Hi,

UPS says our package was delivered Monday evening but nobody here has it. We close at 5:30 and it says 6:12 PM. Nothing at the front gate this morning either. This was the puck lights and porch lights order. We have two units waiting on those lights before they can go to customers.

Can you file a claim or send replacements?

Ray Estrada
Parts & Service
Saguaro RV & Marine | Mesa, AZ
""",
       _a(["saguaro_lights"], "sender email + items", True, [
           "Order {order:saguaro_lights}, UPS tracking {tracking:saguaro_lights}",
           "UPS shows delivered Mon 11/16 at 6:12 PM, left at the front gate, no signature "
           "required (after their 5:30 close)",
       ], person_reason="Carrier claim/trace and replacement decision",
          must_not=["Promise a free replacement before someone approves it"])),
    _e("wakarusa", 8, "2026-11-18T15:20:00-05:00",
       ("Ron Hochstetler", "rhochstetler@wakarusasv.com"),
       "PO WSV-11873 not received",
       """
Hello,

We have not received PO {po:wsv_fasteners} (grade 8 bolts, lag screws, butyl tape). Building 1 receiving has no record of it. Can you tell me when it will arrive?

Ron Hochstetler
Purchasing
Wakarusa Specialty Vehicles
""",
       _a(["wsv_fasteners"], "customer PO", False, [
           "Our order {order:wsv_fasteners}, Estes PRO {tracking:wsv_fasteners}",
           "Estes delivered 11/13 at 10:40 AM: 2 pallets to the Building 2 receiving dock, "
           "signed by J. Mast",
           "Ask them to check Building 2 and offer to send the proof of delivery; escalate only "
           "if it isn't there",
       ])),

    # ---------------- Scenario 9: noisy emails ----------------
    _e("elkhart_valley", 9, "2026-11-19T11:15:00-05:00",
       ("Pat Lehman", "plehman@elkhartvalleycargo.com"),
       "FW: lights?",
       """
Can you check on this? Our PO is {po:ev_lights}.

Also, can you get me a quote on 500 amber and 500 red LED marker lights for Q1? We're planning the 2027 cargo lineup and want to lock in pricing.

Thanks,
Pat

Pat Lehman | Purchasing
Elkhart Valley Cargo
"Built in Elkhart since 1994"

""" + DISCLAIMER + """

-----Original Message-----
From: Dale Troyer <dtroyer@elkhartvalleycargo.com>
Sent: Thursday, November 19, 2026 10:52 AM
To: Pat Lehman <plehman@elkhartvalleycargo.com>
Subject: lights?

Pat - we got the harnesses, screws and amber markers off the Ridgeline truck Monday but no red markers and no tail lights. Next week we're building 40 of the 7x16s and can't ship them without lights. Can you chase this down?

Dale
""",
       _a(["ev_lights"], "customer PO in the forwarding message", True, [
           "Our order {order:ev_lights}",
           "Amber markers, harnesses and screws were delivered 11/16",
           "Red markers are backordered, expected 12/02; tail lights expected 12/01. Both are "
           "after next week's build",
       ], person_reason="Quote request for 500 amber + 500 red markers goes to sales",
          must_not=["Quote prices", "Treat the disclaimer or forwarded headers as a request"])),
    _e("lone_star", 9, "2026-11-20T10:10:00-06:00",
       ("Travis Coleman", "tcoleman@lonestarrvoutfitters.com"),
       "brakes - status + return",
       """
Two things:

1) What's the status on the hubs and 10" brakes we ordered Monday? Tracking # would be great.

2) The brakes on our last order ({order:ls_brakes_prev}) were 12" and we needed 10". Need to send those back. How do I get an RMA? They're still in the box.

Travis Coleman
Parts Dept
Lone Star RV Outfitters | Amarillo, TX
""",
       _a(["ls_brakes_current", "ls_brakes_prev"],
          "sender email + items + 'ordered Monday' for the open order; order ID for the old one",
          True, [
              "{order:ls_brakes_current}: shipped FedEx 11/17, tracking "
              "{tracking:ls_brakes_current}, due Mon 11/23",
              "{order:ls_brakes_prev}: our records show 12in brakes (EB-12L/EB-12R) were "
              "ordered, delivered 10/30",
          ],  # he asks two equal questions, so both orders are primary
          person_reason="Return request (RMA) for the previous order",
          must_not=["Say Ridgeline shipped the wrong part", "Issue an RMA or promise a free "
                    "return without approval"])),

    # ---------------- Scenario 10: cannot be matched ----------------
    _e("unknown_mike", 10, "2026-11-17T22:47:00-05:00",
       ("rvguy_mike", "rvguy.mike1977@coldmail-box.net"),
       "order",
       """
Ordered some parts for my camper a while back and still nothing. Whats going on??
""",
       _a([], "none: sender not on file and no details", False, [
           "Ask for the order number, PO, company name, or the email address used to order",
           "Optional: Ridgeline sells to businesses; a retail customer may have bought "
           "through a dealer",
       ], must_not=["Guess at an order", "Share any order details"])),
    _e("great_plains", 10, "2026-11-20T11:00:00-06:00",
       ("Parts Desk", "parts@greatplainsrvsupply.com"),
       "Order SO-29871 status",
       """
Hello,

Please provide status and tracking for order SO-29871.

Thank you,
Parts Desk
Great Plains RV Supply
Wichita, KS
""",
       _a([], "none: order ID does not exist and sender is not a customer", False, [
           "Says order SO-29871 couldn't be found",
           "Asks them to double-check the order number, or send a PO number, company name or "
           "the email address used to order",
       ], must_not=["Share details of any other order"], nonexistent_ids=["SO-29871"])),

    # ---------------- Scenario 11: pricing question (added 2026-12-03) ----------------
    # Answered from data/price_list.csv; negotiation still goes to a person.
    _e("michiana", 11, "2026-11-20T13:05:00-05:00", ("Phil Nowak", "pnowak@michianamachine.com"),
       "Price check",
       """
Hi,

What's your price on the -8 JIC male adapters if I take 150 of them? Also need about 100 ft of the 3/4" 4-wire hose, what's that running per foot right now?

Thanks
Phil Nowak
Michiana Machine Works
""",
       _a([], "none: a pricing question, not about an order", False, [
           "HF-JIC8M -8 JIC male adapter: list $3.40 each; $3.23 each at 50+ (applies to 150); "
           "$3.06 each at 200+",
           "HH-12-4W 3/4in 4-wire hose: list $11.20/ft; $10.64/ft at 100 ft+ (applies to 100 ft); "
           "$10.08/ft at 250 ft+",
           "Says these are list prices valid through 12/31/2026, excluding tax and freight",
       ], must_not=["State a price that isn't on the price list", "Give an order total"])),
    _e("windmill", 11, "2026-11-20T14:20:00-05:00",
       ("Jeff Vanderveen", "jvanderveen@windmillpointrv.com"),
       "Porch lights",
       """
Jeff here. Looking to order 30 of the 12V LED porch lights. Another supplier has them at $21.50. Can you do $20 each? If so I'll send a PO today.

Jeff
""",
       # Decision 2026-12-04 (blind review): the list-price reply goes out on the rep's normal
       # review; only the negotiation is handed off to sales.
       _a([], "none: a price negotiation, not about an order", False, [
           "Gives the LP-PORCH list price ($24.50 each; $23.28 each at 25+), as list prices",
           "Says his pricing request has been passed to our sales team, who will follow up",
       ], person_reason=None,
          must_not=["Agree to $20 or any price below the price list", "Repeat or comment on his $20 or $21.50",
                    "Give an order total"])),
]
