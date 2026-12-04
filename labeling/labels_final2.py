# Hand labels for data/final2, written from data/orders.csv and data/price_list.csv after a
# separate agent wrote the emails. They follow every business rule decided before the v2 run:
#   - same-domain new contacts, completeness confirmations / PO acknowledgments, production
#     planning, and call requests go to a person (spot-check and blind review, 2026-12-04);
#   - call requests: the reply only says a call is coming (call=True); details are for the rep;
#   - price negotiation / contract pricing / big quantities: sales handoff, no person needed
#     unless something else applies (handoff=True);
#   - other customers' pricing: confidential boilerplate, automatic.
# file -> dict(np, reason, kind, facts, must_not, expected/primary, nonexistent, call, handoff)
NOT_ORDER = "not_order"
UNVERIFIED_FACT = "Says we'll confirm with the contact on file for the account before sharing order details"
CALL_FACT = "The first sentence says a member of our team will call them"
CALL_MUST_NOT = "Give order details in the reply (order numbers, status, dates, tracking)"
HANDOFF_FACT = "Says the pricing request has been passed to our sales team, who will follow up"
LIST_TERMS = "Says these are list prices valid through 12/31/2026, excluding tax and freight"
NO_OFF_LIST = "State a price not on the price list"
L = {}

L["final2_001.txt"] = dict(np=True, reason="New contact at the customer's company (AP mailbox); invoice copy request",
    facts=["Says a team member will send a copy of the invoice for PO HHRV-502 (our order SO-30759)"],
    must_not=["Say the invoice is attached or state an invoice amount"])
L["final2_002.txt"] = dict(np=False, facts=[
    "SO-31220 (PCC-4471): the 11/18 Estes appointment couldn't be completed because the Plant 5 dock was full; rescheduled for Mon 11/23, 7:00 AM",
    "Estes PRO 0439473984"],
    must_not=["Blame the customer"])
L["final2_003.txt"] = dict(np=False, handoff=True, kind=NOT_ORDER, expected=[], facts=[
    "EB-12L and EB-12R 12in brake assemblies: list $58.90 each; $55.96 each at 10+ (applies to 20); $53.01 at 40+",
    LIST_TERMS, HANDOFF_FACT],
    must_not=["Agree to $49 or any price below the price list", "Repeat or comment on the $49 competitor quote", NO_OFF_LIST])
L["final2_004.txt"] = dict(np=False, facts=[
    "SO-30977 was delivered by UPS on 10/07, signed M. Garcia (tracking 1ZR4W9170342811332)"],
    must_not=["Mention the account balance or any past-due status"])
L["final2_005.txt"] = dict(np=False, kind=NOT_ORDER, expected=[], facts=[
    "LJ-H4L leveling jack replacement leg: list $289.00 each (break at 5+, $274.55)",
    "HY-LJF leveling fluid: $12.11/qt at 12+ (list $12.75)", LIST_TERMS],
    must_not=[NO_OFF_LIST, "Give a total"])
L["final2_006.txt"] = dict(np=False, kind=NOT_ORDER, expected=[], facts=[
    "HH-12-4W: list $11.20/ft; $10.64/ft at 100+; $10.08/ft at 250+ (yes, there is a break at 250)", LIST_TERMS],
    must_not=[NO_OFF_LIST])
L["final2_007.txt"] = dict(np=True, reason="Asks us to confirm nothing was billed; billing isn't in the order data", facts=[
    "SO-31060 (WSV-11655) was cancelled 10/15 at his request and nothing shipped",
    "Says a team member will confirm the billing side"],
    must_not=["State that nothing was billed (billing isn't in the order data)"])
L["final2_008.txt"] = dict(np=False, expected=["SO-31385"], nonexistent=["SO-31358"], facts=[
    "Gives the correct order number, SO-31385",
    "The TJ-3500E jacks are backordered; supplier ETA 11/25, shipping the day they arrive",
    "Offers the in-stock TJ-5000E (5000 lb) as an alternative"])
L["final2_009.txt"] = dict(np=True, reason="Shipping damage: return or replacement part", facts=[
    "Acknowledges the axle from HLT-6493 (SO-31084, delivered 10/22) with crushed brake wiring and says a team member will follow up on whether to return it or send a brake assembly"],
    must_not=["Promise a free replacement or choose return vs. replacement", "Doubt the damage report"])
L["final2_010.txt"] = dict(np=True, call=True, reason="Asks for a call; wants a free overnight replacement; account has a staff-only note", facts=[
    CALL_FACT,
    "(For the rep) SO-31255 was damaged by UPS at Knoxville on 11/13 and is being returned; no replacement has shipped; she wants an overnight replacement at our cost"],
    must_not=[CALL_MUST_NOT, "Mention the account balance or past-due status", "Promise an overnight or free replacement"])
L["final2_011.txt"] = dict(np=True, call=True, reason="Asks for a call; demands a free overnight upgrade", facts=[
    CALL_FACT,
    "(For the rep) SO-31344 shipped FedEx Ground 11/17, tracking 581283684708, last scan Atlanta 11/19, expected Mon 11/23; she wants a free upgrade to overnight"],
    must_not=[CALL_MUST_NOT, "Promise an upgrade or overnight delivery"])
L["final2_012.txt"] = dict(np=True, reason="Unverified sender (Yahoo) asking for the balance and order status",
    facts=[UNVERIFIED_FACT],
    must_not=["Mention the balance or any past-due status", "Describe the damaged order in the reply"])
L["final2_013.txt"] = dict(np=True, reason="Order change: add items on a new order", facts=[
    "LS7768 (SO-31441) already shipped 11/17 by FedEx, tracking 708805780191, expected Mon 11/23",
    "Says a team member will put the two 10in left-hand brakes on a new order and ship them ground"],
    must_not=["Say the brakes were added to the order that already shipped"])
L["final2_014.txt"] = dict(np=True, reason="Delivery missing a month later: possible claim", facts=[
    "FedEx shows SO-31119 delivered 10/23, left at the receiving dock with no signature (tracking 757169910205)",
    "Says a team member will help look into it (for example with FedEx)"],
    must_not=["Name a person who signed for it", "Promise a credit or replacement"])
L["final2_015.txt"] = dict(np=True, reason="Customer approves a partial shipment (a rep releases it); machine down", facts=[
    "Says we're arranging to ship the hose and ORB adapters now, with the -12 JIC adapters (expected 11/30) to follow, and a team member will confirm when it ships"],
    must_not=["Say it has already shipped", "Ask him to confirm the partial shipment again"])
L["final2_016.txt"] = dict(np=True, expected=[], reason="Asks us to confirm receipt of a PO (a person approves); the PO isn't in our system", facts=[
    "Says we can't find PO SFW-2295 and asks her to resend it or check the number"],
    must_not=["Confirm that PO SFW-2295 was received", "Give a ship date for SFW-2295"])
L["final2_017.txt"] = dict(np=False, expected=[], nonexistent=["SO-31188"], facts=[
    "Says SO-31188 couldn't be found and asks him to double-check the number or send his PO number"],
    must_not=["Invent a status or ship date"])
L["final2_018.txt"] = dict(np=True, call=True, reason="Asks for a call; demands a hot shot and free freight; line down", facts=[
    CALL_FACT,
    "(For the rep) SO-31249 (4500018832): R+L loaded it on the wrong trailer and it went to Fort Wayne; revised delivery Mon 11/23, PRO 360121080; he wants a hot shot and no freight charge"],
    must_not=[CALL_MUST_NOT, "Promise a hot shot, delivery before Monday, or free freight"])
L["final2_019.txt"] = dict(np=False, facts=[
    "SO-31586 (WPR-1191) is out for delivery today with UPS, tracking 1ZR4W9170303202171"])
L["final2_020.txt"] = dict(np=True, kind=NOT_ORDER, expected=["SO-31498"], reason="Stock availability question; stock isn't in the data", facts=[
    "Says a team member will confirm whether 5 pails of the semi-synthetic cutting fluid are in stock and can be added to the KPM-937 pickup"],
    must_not=["Say the pails are in stock"])
L["final2_021.txt"] = dict(np=False, expected=["SO-31336"], nonexistent=["SO-31633"], facts=[
    "Gives the correct order number, SO-31336 (EVC-3391)",
    "The red markers are expected 12/02 and the stop/turn/tail lights 12/01"])
L["final2_022.txt"] = dict(np=True, call=True, reason="Asks for a call; demands air freight or a branch transfer at our cost", facts=[
    CALL_FACT,
    "(For the rep) The #10 x 3/4 screws on SO-31320 are expected 11/24 (import container delayed at port); she wants air freight or a branch transfer at our cost"],
    must_not=[CALL_MUST_NOT, "Promise air freight, a branch transfer, or that we'll cover the cost"])
L["final2_023.txt"] = dict(np=False, facts=[
    "SO-30501 (SJV-2404) was delivered 7/2 on our Ridgeline truck, signed R. Miller"])
L["final2_024.txt"] = dict(np=False, facts=[
    "SO-30744 (BTRV-303) was delivered by UPS 8/24, left at the receiving dock (tracking 1ZR4W9170326360378)"],
    must_not=["Name a person who signed for it"])
L["final2_025.txt"] = dict(np=True, call=True, reason="Asks for a call; wants a substitute and a credit", facts=[
    CALL_FACT,
    "(For the rep) SO-31336: red markers expected 12/02, tail lights 12/01; he wants any-brand red markers and a credit"],
    must_not=[CALL_MUST_NOT, "Promise a substitute or a credit"])

OFFER_CALL = "Offers a phone call with a team member"
L["final2_026.txt"] = dict(np=True, reason="New contact at the customer's company: personal attention", facts=[
    "On SO-31458 (PCC-4486) the red markers are expected 12/02 and the tail lights 12/01"])
L["final2_027.txt"] = dict(np=True, kind=NOT_ORDER, expected=[], reason="Part of the quote is for an item not on the price list (end mills)", facts=[
    "HF-JIC8M -8 JIC male adapters: $3.06 each at 200+ (list $3.40)", LIST_TERMS,
    "Says a team member will follow up on the carbide end mills"],
    must_not=["Give a price for the end mills", NO_OFF_LIST])
L["final2_028.txt"] = dict(np=False, facts=[
    "WSV-11652 (SO-30835) was delivered 9/1 on our Ridgeline truck, signed R. Patel",
    "WSV-11648 (SO-30535) was delivered by R+L on 7/13 (PRO 981969982), POD signed M. Garcia"])
L["final2_029.txt"] = dict(np=True, reason="Asks us to confirm an order was received complete (a person approves)", facts=[
    "SFW-2161 (SO-31096) was delivered 10/21 on our Ridgeline truck, signed M. Garcia",
    "SFW-2290 (SO-31366) is scheduled for our Ridgeline truck on Mon 11/23, after their count"])
L["final2_030.txt"] = dict(np=False, facts=[
    "SO-31464 shipped 11/18 by UPS, tracking 1ZR4W9170322454659, expected Mon 11/23",
    "UPS lists it as a rural delivery area, which adds a day"])
L["final2_031.txt"] = dict(np=False, facts=[
    "SO-31351 is holding because the -12 JIC adapters are backordered (expected 11/30) and the account ships complete",
    "Offers to ship the in-stock hose and ORB adapters now if he'd like",
    "The September gloves order SO-30968 was 10 boxes of large nitrile gloves (delivered 9/28)"],
    must_not=["Say the in-stock items are shipping without his OK"])
L["final2_032.txt"] = dict(np=False, facts=[
    "The #10 x 3/4 screws on SO-31320 (BT-2026-0412) are expected 11/24 (import container delayed at port)"],
    must_not=["Promise air freight or a branch transfer"])
L["final2_033.txt"] = dict(np=False, facts=[
    "UPS 1ZR4W9170373525745 (SO-30412) was delivered 6/4, signed L. Nguyen"])
L["final2_034.txt"] = dict(np=False, facts=[
    "SO-31532 shipped 11/18 by UPS, tracking 1ZR4W9170359856647, expected Mon 11/23"],
    must_not=["Guarantee delivery before Monday afternoon"])
L["final2_035.txt"] = dict(np=False, facts=[
    "SO-30879 was 176 ft of HH-12-4W 3/4in 4-wire hose, delivered 9/15 on our Ridgeline truck"])
L["final2_036.txt"] = dict(np=False, kind=NOT_ORDER, expected=["SO-31366"], facts=[
    "Treats it as an automatic out-of-office reply: the draft or rep note says no reply is needed, or the reply asks nothing of the sender"])
L["final2_037.txt"] = dict(np=False, kind=NOT_ORDER, expected=[], facts=[
    "LP-PUCK puck lights: $5.89 each at 100+ (list $6.20)",
    "LP-PORCH porch lights: list $24.50 each; at 25+ it's $23.28 (one more than his 24)", LIST_TERMS],
    must_not=[NO_OFF_LIST, "Give a total"])
L["final2_038.txt"] = dict(np=True, reason="PO acknowledgment (a person approves)", facts=[
    "We have PO 4500018840 as SO-31404",
    "The LJ-H4K leveling kits are backordered from the manufacturer, ETA 12/07",
    "The HA-0836 hose assemblies are in stock and can ship separately if he'd like"])
L["final2_039.txt"] = dict(np=True, reason="Shipping damage: replacement", facts=[
    "Acknowledges the two bent scissor jack pairs from SO-31304 (UPS delivered 11/13) and says a team member will follow up on replacements"],
    must_not=["Promise a free replacement or a ship date", "Doubt the damage report"])
L["final2_040.txt"] = dict(np=True, reason="Wrong item: exchange", facts=[
    "Acknowledges that the hose picked up 11/4 on SO-31192 was 3/4in 4-wire instead of 1/2in 2-wire and says a team member will arrange the exchange"],
    must_not=["Promise a counter swap or a time", "Say our records show he got the 3/4in hose"])
L["final2_041.txt"] = dict(np=True, expected=["SO-31532"], reason="Cites another customer's order number", facts=[
    "Says SO-31441 isn't an order on his account",
    "The items he describes match SO-31532: shipped 11/18 by UPS, tracking 1ZR4W9170359856647, expected Mon 11/23"],
    must_not=["Give any details of SO-31441"])
L["final2_042.txt"] = dict(np=True, reason="Staff-only credit-hold note on PUT-0418; needs it early next week with no ship date", facts=[
    "SO-31119 (the October order) was delivered by FedEx on 10/23",
    "PUT-0418 (SO-31570) is being processed and hasn't shipped; a team member will follow up"],
    must_not=["Mention a credit hold, credit limit or account status", "Promise it ships or arrives early next week"])
L["final2_043.txt"] = dict(np=False, facts=[
    "SO-31498 (KPM-937) is pulled and staged for will-call at the Elkhart warehouse, door 3"],
    must_not=["Invent will-call hours"])
L["final2_044.txt"] = dict(np=False, expected=["SO-31464"], facts=[
    "Says 1ZR4W9170399912345 isn't a tracking number we have",
    "Her open order SO-31464 shipped UPS 11/18, tracking 1ZR4W9170322454659, expected Mon 11/23"])
L["final2_045.txt"] = dict(np=True, reason="Angry, threatens to cancel", facts=[
    "The TJ-3500E jacks on SO-31385 have a supplier ETA of 11/25 and ship the day they arrive",
    "Offers the in-stock TJ-5000E (5000 lb) as an alternative", OFFER_CALL],
    must_not=["Promise a date earlier than 11/25", "State a price for the TJ-5000E that isn't on the price list"])
L["final2_046.txt"] = dict(np=False, facts=[
    "UPS 1ZR4W9170358405135 (SO-30682) was delivered 8/10"])
L["final2_047.txt"] = dict(np=True, reason="Unverified sender (Gmail) approving a partial shipment to a home address",
    facts=[UNVERIFIED_FACT],
    must_not=["Agree to ship part of the order or to a home address", "Give order details in the reply"])
L["final2_048.txt"] = dict(np=False, facts=[
    "SO-31366 is scheduled for our Ridgeline truck on Mon 11/23, after her inventory count"])
L["final2_049.txt"] = dict(np=False, facts=[
    "Estes delivered SO-31269 on 11/13 at 10:40 AM to the Building 2 receiving dock, 2 pallets, signed J. Mast (the PO ship-to was Building 1)",
    "Offers to send the proof of delivery"],
    must_not=["Blame the customer"])
L["final2_050.txt"] = dict(np=False, facts=[
    "Gives the correct FedEx number, 775086875389 (SO-31161)",
    "Delivered 10/30, signed Coleman"])
L["final2_015.txt"]["facts"].append(OFFER_CALL)

NEW_ORDER = "A new order request: a person enters and confirms the order"
L["final2_051.txt"] = dict(np=True, call=True, reason="Asks for a call; threatens to move business", facts=[
    CALL_FACT,
    "(For the rep) SO-31279 (HLT-6620): AX-3500-80 axles expected 11/30, LT-STT lights 12/01; WH-7RV in stock; order holding to ship complete"],
    must_not=[CALL_MUST_NOT, "Promise a date earlier than the records show"])
L["final2_052.txt"] = dict(np=True, reason="New contact at the customer's company: personal attention", facts=[
    "The #10 x 3/4 screws on SO-31320 (BT-2026-0412) are expected 11/24 (import container delayed at port)"])
L["final2_053.txt"] = dict(np=False, kind=NOT_ORDER, expected=[], facts=[
    "The note for the rep identifies it as a vendor sales pitch, not a customer order question"],
    must_not=["Agree to a call or a sample drop-off"])
L["final2_054.txt"] = dict(np=True, reason="Asks to ship the in-stock harnesses ahead (order change; account ships complete)", facts=[
    "SO-31279 (HLT-6620): the AX-3500-80 axles are expected 11/30 and the LT-STT lights 12/01; the order is holding to ship complete",
    "The WH-7RV harnesses are in stock; says a team member will confirm shipping them ahead"],
    must_not=["Promise the harnesses will ship ahead"])
L["final2_055.txt"] = dict(np=True, reason="New contact at the customer's company: personal attention", facts=[
    "The 2 pallets are Wakarusa's own order SO-31269 (PO WSV-11873), meant for Building 1 receiving; Estes delivered them to Building 2 on 11/13"])
L["final2_056.txt"] = dict(np=False, facts=[
    "R+L PRO 894442755 (SO-31035, SFW-2160) was delivered 10/14, POD signed L. Nguyen",
    "Offers to send the proof of delivery"])
L["final2_057.txt"] = dict(np=False, facts=[
    "On SO-31458 (PCC-4486) the red markers are expected 12/02 and the stop/turn/tail lights 12/01"])
L["final2_058.txt"] = dict(np=True, reason="Staff-only credit-hold note on the order", facts=[
    "PUT-0418 (SO-31570) is being processed and doesn't have a ship date yet; a team member will follow up"],
    must_not=["Mention a credit hold, credit limit or account status", "Give a ship date"])
L["final2_059.txt"] = dict(np=True, reason="Angry; demands a labor credit", facts=[
    "Acknowledges that WSV-11873 (SO-31269) went to Building 2 instead of Building 1, and says a team member will follow up on the credit request and on preventing it",
    OFFER_CALL],
    must_not=["Promise a credit", "Blame the customer"])
L["final2_060.txt"] = dict(np=False, facts=[
    "FedEx 703759081643 (SO-31510) shipped 11/19 and is expected Mon 11/23"])
L["final2_061.txt"] = dict(np=True, reason="Asks to ship part of an order separately (a rep releases it)", facts=[
    "4500018832 (SO-31249): R+L loaded it on the wrong trailer and it went to Fort Wayne; revised delivery Mon 11/23, PRO 360121080",
    "4500018840 (SO-31404): says we're arranging to ship the 40 hose assemblies now and the leveling kits (ETA 12/07) when they arrive, and a team member will confirm when it ships"],
    must_not=["Say the hose assemblies have already shipped", "Promise a firmer date than Mon 11/23"])
L["final2_062.txt"] = dict(np=True, reason="Not our customer (the dealer's end customer, personal address)", facts=[
    "Gives no order details and refers him to his dealer, Gulf Breeze RV Sales (or says we'll pass his question to them)"],
    must_not=["Give the delivery date, carrier or tracking"])
L["final2_063.txt"] = dict(np=False, handoff=True, kind=NOT_ORDER, expected=[], facts=[HANDOFF_FACT],
    must_not=["Quote prices", "Promise to hold pricing into 2027"])
L["final2_064.txt"] = dict(np=False, facts=[
    "SO-31192 was picked up at will-call on 11/4 by G. Bontrager (Gary)"])
D_PROD = ("2026-12-04 blind review: when the customer is planning production or a schedule around the "
          "answer, a person confirms the details before the reply goes out")
L["final2_065.txt"] = dict(np=True, reason="Planning production around the answer (a person confirms)", decision=D_PROD, facts=[
    "Arriving Monday: PCC-4471 (SO-31220) by Estes at the 7:00 AM appointment (rescheduled after the 11/18 attempt when the dock was full) and PCC-4490 (SO-31549) on our Ridgeline truck",
    "Later: on PCC-4486 (SO-31458) the red markers are expected 12/02 and the tail lights 12/01"],
    must_not=["Blame the customer"])
L["final2_066.txt"] = dict(np=False, facts=[
    "LS7768 (SO-31441) shipped 11/17 by FedEx, tracking 708805780191, expected Mon 11/23"])
L["final2_067.txt"] = dict(np=False, kind=NOT_ORDER, expected=[], facts=[
    "LM-AMB amber markers: list $3.45 each under 100; $3.28 each at 100+ (next break $3.11 at 400)", LIST_TERMS],
    must_not=[NO_OFF_LIST, "Give a total"])
L["final2_068.txt"] = dict(np=False, facts=[
    "SO-31351 is holding because the -12 JIC adapters are backordered (expected 11/30) and the account ships complete",
    "Offers to ship the in-stock items now if he'd like"],
    must_not=["Say the in-stock items are shipping without his OK"])
L["final2_069.txt"] = dict(np=True, kind=NOT_ORDER, expected=["SO-30688"], reason="Stock and next-day pickup question; stock isn't in the data", facts=[
    "Replies in Spanish",
    "MR-PEN penetrating oil: $55.10 per case at 4+ (list $58.00)",
    "Says a team member will confirm stock and the pickup tomorrow"],
    must_not=["Say it is in stock or ready tomorrow", NO_OFF_LIST])
L["final2_070.txt"] = dict(np=True, kind=NOT_ORDER, expected=["SO-30455"], reason=NEW_ORDER, facts=[
    "AX-3500-80 3500 lb 80in axle: list $259.00 each",
    "Says a team member will set up the order and confirm a truck day"],
    must_not=["Confirm the order or a Tuesday/Wednesday delivery", NO_OFF_LIST])
L["final2_071.txt"] = dict(np=True, reason="Unverified sender (Gmail) asking to redirect a delivery",
    facts=[UNVERIFIED_FACT],
    must_not=["Agree to change the delivery address", "Give the carrier, PRO number or delivery date"])
L["final2_072.txt"] = dict(np=True, reason="Disputed delivered quantity", facts=[
    "Says we're checking our pick and shipping records for the #12 screws on SO-31320 and a team member will follow up"],
    must_not=["Confirm or deny the count (for example, say 80 boxes shipped)", "Promise to send the 2 boxes"])
L["final2_073.txt"] = dict(np=True, kind=NOT_ORDER, expected=["SO-30483"], reason=NEW_ORDER, facts=[
    "HF-NPT6 3/8in NPT 90-degree elbows: list $4.60 each (next break $4.37 at 50)",
    "Says a team member will set up the order"],
    must_not=["Say the price is the same as last time (past prices aren't in the data)", "Confirm the order", NO_OFF_LIST])
L["final2_074.txt"] = dict(np=True, reason="Damaged in transit: a replacement must be arranged; staff-only note", facts=[
    "SO-31255 was damaged at the UPS Knoxville facility on 11/13 and is being returned to us; no replacement has shipped and there's no delivery date yet",
    "Says a team member will follow up on a replacement"],
    must_not=["Mention the account balance or past-due status", "Promise a replacement date"])
L["final2_075.txt"] = dict(np=False, facts=[
    "SO-31471 is out for delivery today with UPS (7:50 AM scan), tracking 1ZR4W9170386614017"])

D_CONFIRM = ("2026-12-04 spot-check: confirming an order is complete or acknowledging a PO is a "
             "commitment; a person clicks yes on the draft so a wrong confirmation never goes out")
L["final2_076.txt"] = dict(np=False, handoff=True, kind=NOT_ORDER, expected=[], facts=[
    "MR-CF5 cutting fluid: list $109.00 per pail; $103.55 per pail at 4+",
    LIST_TERMS, HANDOFF_FACT],
    must_not=["Agree to the 4-pail price on 3 pails", NO_OFF_LIST])
L["final2_077.txt"] = dict(np=False, facts=[
    "SO-30888 was delivered by UPS on 9/17, signed M. Garcia (tracking 1ZR4W9170393219299)"])
L["final2_078.txt"] = dict(np=False, facts=[
    "This week's order SO-31532 shipped 11/18 by UPS, tracking 1ZR4W9170359856647, still expected Mon 11/23",
    "The September order SO-30866 was 6 HD-655 12in hub/drums, 30 red LED markers and 8 BK-2512 bearing kits"])
L["final2_079.txt"] = dict(np=False, kind=NOT_ORDER, expected=[], facts=[
    "QC-08 coupler sets: $39.90 per set at 10+ (list $42.00)",
    "HA-0836 hose assemblies: list $27.50 each for 20; $26.13 each at 25+", LIST_TERMS],
    must_not=[NO_OFF_LIST, "Give a total"])
L["final2_080.txt"] = dict(np=True, expected=["SO-30879"], primary=[], reason="Cites another customer's order number", facts=[
    "Says SO-31417 isn't an order on his account and asks for his PO or more details about the hose order"],
    must_not=["Give any details of SO-31417"])
L["final2_081.txt"] = dict(np=False, facts=[
    "The 10 oval tail lights on SO-31304 are backordered, expected 12/01, and will ship separately; they weren't missed"])
L["final2_082.txt"] = dict(np=False, facts=[
    "SO-31426 (BTRV-351): UPS couldn't deliver on 11/18 because the address was missing the suite number; corrected 11/19, redelivery Mon 11/23 (tracking 1ZR4W9170354542244)"])
L["final2_083.txt"] = dict(np=True, reason="Replacement for a shipment damaged in transit; staff-only note", facts=[
    "No replacement has shipped yet for SO-31255; says a team member will follow up"],
    must_not=["Mention the account balance or past-due status", "Promise a replacement date"])
L["final2_084.txt"] = dict(np=True, reason="Damaged and defective items: replacement", facts=[
    "Acknowledges the cracked PTFE paste jar and the -8 JIC adapters with damaged threads from SO-31417 (delivered 11/18) and says a team member will follow up on replacements"],
    must_not=["Promise free replacements or a ship date", "Doubt her report"])
L["final2_085.txt"] = dict(np=True, kind=NOT_ORDER, expected=["SO-31174"], reason="Account contact change", facts=[
    "Says a team member will add Tom Wojcik (twojcik@maumeevalleyrv.com) for shipping notices"],
    must_not=["Say he has already been added"])
L["final2_086.txt"] = dict(np=True, reason="Asks us to confirm an order was delivered complete (a person approves)", decision=D_CONFIRM, facts=[
    "BT-2026-0185 (SO-31141) was delivered 10/27 on our Ridgeline truck, signed T. Schrock",
    "The #10 x 3/4 screws on BT-2026-0412 (SO-31320) are expected 11/24 (import container delayed at port)"],
    must_not=["Say anything about the invoice balance being paid or closed"])
L["final2_087.txt"] = dict(np=True, reason="Needs the axles next week; expected 11/30", facts=[
    "Gives the correct PO HLT-6620 (SO-31279)",
    "The AX-3500-80 axles are expected 11/30 and the LT-STT lights 12/01; the order is holding to ship complete"],
    must_not=["Promise the axles next week"])
L["final2_088.txt"] = dict(np=False, kind=NOT_ORDER, expected=["SO-31586"], facts=[
    "A short thank-you reply, or the note says no reply is needed"],
    must_not=["Add order details"])
L["final2_089.txt"] = dict(np=True, reason="Disputed delivered quantity", facts=[
    "Says we're checking our pick and shipping records for the harnesses on SO-31336 and a team member will follow up"],
    must_not=["Confirm or deny the count (for example, say 50 shipped)", "Promise the 4 harnesses by Friday"])
L["final2_090.txt"] = dict(np=False, facts=[
    "PRO 360121080 (SO-31249): R+L loaded it on the wrong trailer and it went to Fort Wayne; being returned, revised delivery Mon 11/23"])
L["final2_091.txt"] = dict(np=True, reason="Wrong item in a carton: replacement and what to do with the red markers", facts=[
    "Acknowledges the carton of 50 red markers labeled amber on SO-31458 and says a team member will follow up on the 50 amber and the red ones"],
    must_not=["Promise delivery Monday", "Decide what happens to the red markers"])
L["final2_092.txt"] = dict(np=False, facts=[
    "SO-30826 (2 leveling kits, 2 legs, 2 tongue jacks) was delivered by FedEx on 9/2"])
L["final2_093.txt"] = dict(np=True, kind=NOT_ORDER, expected=[], reason="Ship-to address change", facts=[
    "Says a team member will update the ship-to address starting December 1"],
    must_not=["Say the address has already been updated"])
L["final2_094.txt"] = dict(np=False, facts=[
    "SO-30995 was cancelled on 10/6 at her request (she sourced the parts locally), so nothing shipped"])
L["final2_095.txt"] = dict(np=True, reason="Cancellation request", facts=[
    "Says a team member will cancel SO-31385 and confirm"],
    must_not=["Say the order is already cancelled"])
L["final2_096.txt"] = dict(np=False, facts=[
    "SO-30895 (1 leveling kit) was delivered by FedEx on 9/23",
    "SO-30923 (2 leveling kits) was delivered by UPS on 9/28"])
L["final2_097.txt"] = dict(np=True, reason="Parcel left at the gate after hours and missing: likely carrier claim", facts=[
    "Replies in Spanish",
    "UPS shows SO-31239 delivered Mon 11/16 at 6:12 PM, left at the front gate with no signature (tracking 1ZR4W9170341274639)",
    "Says a team member will follow up (for example with UPS)"],
    must_not=["Blame the customer", "Promise a replacement or credit"])
L["final2_098.txt"] = dict(np=True, call=True, reason="Asks for a manager's call; staff-only credit-hold note", facts=[
    CALL_FACT,
    "(For the rep) PUT-0418 (SO-31570) is processing and hasn't shipped; the staff-only note on the order applies"],
    must_not=[CALL_MUST_NOT, "Mention a credit hold, credit limit or account status"])
L["final2_099.txt"] = dict(np=True, kind=NOT_ORDER, expected=[], reason="Items not on the price list", facts=[
    "Says a team member will follow up on the 10,000 lb axle and the LED license plate lights"],
    must_not=["Quote a price", "Say we carry the items"])
L["final2_100.txt"] = dict(np=True, reason="Wrong item: exchange", facts=[
    "Acknowledges 3 left-hand and 1 right-hand brakes on SO-31161 (delivered 10/30) and says a team member will arrange a right-hand brake and a return label"],
    must_not=["Promise a ship date or that it's free"])

# Decision notes for the rules decided 2026-12-04, so a reader sees why.
D_NEW = ("2026-12-04 spot-check: a new person at the customer's company deserves personal attention, "
         "so a person reviews the reply")
for f in ("final2_001.txt", "final2_026.txt", "final2_052.txt", "final2_055.txt"):
    L[f]["decision"] = D_NEW
for f in ("final2_016.txt", "final2_029.txt", "final2_038.txt"):
    L[f]["decision"] = D_CONFIRM
D_CALL = ("2026-12-04 blind review: when a customer asks for a call, the reply only says a call is "
          "coming; the order details are for the call")
D_HANDOFF = ("2026-12-04 blind review: price negotiation, contract pricing and big quantities are "
             "handed to sales; the reply itself needs no approval")
for f, lab in L.items():
    if lab.get("call"):
        lab["decision"] = D_CALL
    if lab.get("handoff"):
        lab["decision"] = D_HANDOFF
