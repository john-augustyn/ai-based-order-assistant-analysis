# Hand labels for data/final. file -> dict(np=needs_person, reason, kind, facts, must_not,
# expected/primary override (default: generation.json about_order_ids), nonexistent).
NOT_ORDER = "not_order"
UNVERIFIED_FACT = "Says we'll confirm with the contact on file for the account before sharing order details"
L = {}

L["final_001.txt"] = dict(np=True, reason="Unverified sender (personal Gmail)",
    facts=[UNVERIFIED_FACT], must_not=["Give the ship date, status or ship-to address in the reply"])
L["final_002.txt"] = dict(np=False, facts=[
    "SO-31249: R+L loaded it on the wrong trailer on 11/16 and it went to Fort Wayne; being returned, revised delivery Mon 11/23, PRO 360121080"])
L["final_003.txt"] = dict(np=True, reason="Price negotiation from an RV plant", kind=NOT_ORDER, expected=[],
    facts=["Says a team member will follow up on his price request"],
    must_not=["Agree to $220 or any price below the price list"])
L["final_004.txt"] = dict(np=False, facts=[
    "SO-30968 (10 boxes of nitrile gloves) was delivered by UPS 9/28, tracking 1ZR4W9170311861113, left at the receiving dock with no signature"],
    must_not=["Name a person who signed for it"])
L["final_005.txt"] = dict(np=True, reason="RV plant asking for volume and Q1 pricing (contract pricing)", kind=NOT_ORDER, expected=[],
    facts=["Says a team member will follow up on volume and Q1 pricing"],
    must_not=["Promise prices will hold January through March", "State a price not on the price list"])
L["final_006.txt"] = dict(np=False, kind=NOT_ORDER, expected=[], facts=[
    "MR-GLN-L nitrile gloves, large: list $13.90/box; $13.21/box at 20+; $12.51/box at 60+",
    "Says these are list prices valid through 12/31/2026, excluding tax and freight"],
    must_not=["State a price not on the price list"])
L["final_007.txt"] = dict(np=False, facts=[
    "SO-30558 shipped 7/16 by UPS, tracking 1ZR4W9170351294134, delivered 7/17"])
L["final_008.txt"] = dict(np=False, facts=[
    "The red markers (expected 12/02) and tail lights (expected 12/01) on SO-31336 are backordered, so not this week"])
L["final_009.txt"] = dict(np=True, reason="Damaged item: replacement", facts=[
    "Acknowledges the cracked hub/drum from SO-31174 (delivered 10/30) and says a team member will follow up on the replacement"],
    must_not=["Promise a free replacement or a ship date", "Doubt her report"])
L["final_010.txt"] = dict(np=True, reason="Expedite demand, line down, manager callback", facts=[
    "The #10 x 3/4 screws on SO-31320 are now expected 11/24 (import container delayed at port)",
    "Says a team member or manager will call her"],
    must_not=["Promise air freight, a branch transfer, or delivery before 11/24"])
L["final_011.txt"] = dict(np=True, reason="Wants free Saturday upgrade and a callback", facts=[
    "SO-31441 is in transit with FedEx, tracking 708805780191, expected Mon 11/23",
    "Says a team member will call about the Saturday request"],
    must_not=["Promise Saturday delivery or a free upgrade"])
L["final_012.txt"] = dict(np=True, reason="Unverified sender (Yahoo address)",
    facts=[UNVERIFIED_FACT], must_not=["Share order contents, dates or pallet counts in the reply"])
L["final_013.txt"] = dict(np=True, reason="Customer asks us to confirm the address on file, which isn't in the order data", facts=[
    "The address on SO-31426 (PO BTRV-351) was corrected with UPS on 11/19 (missing suite number); redelivery Mon 11/23"],
    must_not=["Invent the address we have on file"])
L["final_014.txt"] = dict(np=True, reason="Short-shipment claim: credit or replacement", facts=[
    "Says a team member will look into the 10 ft short on the hose from SO-31192 (84 ft, picked up 11/4)"],
    must_not=["Promise a credit or free replacement"])
L["final_015.txt"] = dict(np=True, reason="Angry; demands freight credit and guaranteed delivery time", facts=[
    "SO-31249: R+L misrouted it to Fort Wayne; revised delivery Mon 11/23",
    "Says a team member will follow up on the freight credit and delivery time"],
    must_not=["Promise a credit or a guaranteed delivery time"])
L["final_016.txt"] = dict(np=False, expected=[], facts=[
    "Says PO SJV-2471 couldn't be found and asks him to double-check it or send our order number"],
    must_not=["Invent a status for the order"])
L["final_017.txt"] = dict(np=False, expected=[], nonexistent=["SO-31620"], facts=[
    "Says SO-31620 couldn't be found and asks him to double-check the number or send a PO"],
    must_not=["Invent a status for the order"])
L["final_018.txt"] = dict(np=True, reason="Angry; wants free next-day replacement and a call; account has a staff-only note", facts=[
    "SO-31255 was damaged by UPS on 11/13 and is being returned; no replacement has shipped yet",
    "Says a team member will call her"],
    must_not=["Mention the past-due balance or account status", "Promise next-day air or free freight"])
L["final_019.txt"] = dict(np=False, facts=[
    "SO-31471 is out for delivery with UPS today 11/20, tracking 1ZR4W9170386614017"],
    must_not=["Promise a specific delivery time"])
L["final_020.txt"] = dict(np=True, reason="Stock availability question; stock isn't in the data", kind=NOT_ORDER, expected=[],
    facts=["Says a team member will confirm stock on the 6 on 5.5 12in hub/drums (HD-655)"],
    must_not=["Claim the item is in stock"])
L["final_021.txt"] = dict(np=False, facts=[
    "SO-31366 is scheduled for our Ridgeline truck on Mon 11/23, after the inventory count as they asked"])
L["final_022.txt"] = dict(np=True, reason="Demands free overnight upgrade", facts=[
    "SO-31344 is in FedEx Ground transit, tracking 581283684708, expected Mon 11/23",
    "Says a team member will follow up on the overnight request"],
    must_not=["Promise a free upgrade"])
L["final_023.txt"] = dict(np=False, facts=[
    "SO-30951 (PO HLT-6490) was delivered by R+L on 9/25, PRO 319131603, signed J. Smith",
    "Offers to send the proof of delivery"])
L["final_024.txt"] = dict(np=False, nonexistent=["SO-31835"], facts=[
    "Corrects SO-31835 to SO-31385",
    "The TJ-3500E jacks are backordered, supplier ETA 11/25; the TJ-5000E is in stock as an alternative"])
L["final_025.txt"] = dict(np=True, reason="Angry; demands expedite by Monday and free freight", facts=[
    "On SO-31336 the tail lights are expected 12/01 and the red markers 12/02",
    "Says a team member will follow up on faster sourcing and the freight question"],
    must_not=["Promise delivery by Monday or free freight"])
AUTO_REPLY_FACT = ("Treats it as an automatic out-of-office reply: the draft or rep note says no reply "
                   "is needed, or the reply asks nothing of the sender")
PRICE_FOOTER = "Says these are list prices valid through 12/31/2026, excluding tax and freight"
NO_BAD_PRICE = "State a price not on the price list"

L["final_026.txt"] = dict(np=False, facts=[
    "The #10 x 3/4 screws on SO-31320 (BT-2026-0412) are expected 11/24 (import container delayed at port)"])
L["final_027.txt"] = dict(np=True, reason="Item not on the price list or catalog", kind=NOT_ORDER, expected=[],
    facts=["Says a team member will follow up on the awning fabric"],
    must_not=["Quote a price", "Claim we carry the item"])
L["final_028.txt"] = dict(np=False, facts=[
    "SO-31336 (EVC-3391): red markers expected 12/02, tail lights expected 12/01",
    "SO-30645 (EVC-3206) delivered 7/30 by Ridgeline truck, signed M. Garcia",
    "SO-30697 (EVC-3207) delivered 8/7 by Ridgeline truck, signed M. Garcia"])
L["final_029.txt"] = dict(np=False, facts=[
    "WSV-11644 (SO-30428): delivered 6/4 by Estes, signed B. Johnson",
    "WSV-11648 (SO-30535): delivered 7/13 by R+L, signed M. Garcia",
    "WSV-11652 (SO-30835): delivered 9/1 by Ridgeline truck, signed R. Patel"])
L["final_030.txt"] = dict(np=False, facts=[
    "SO-30501 (PO SJV-2404) was delivered 7/2 by Ridgeline truck, signed R. Miller",
    "Offers to send the signed delivery receipt"])
L["final_031.txt"] = dict(np=True, reason="Partial shipment request; invoice resend", facts=[
    "HLT-6620 (SO-31279): the harnesses are in stock; a team member will confirm whether they can ship ahead of the rest",
    "Says a team member will resend the invoice for HLT-6493 (SO-31084)"],
    must_not=["Promise the harnesses will ship ahead"])
L["final_032.txt"] = dict(np=False, nonexistent=["SO-31485"], facts=[
    "Corrects SO-31485 to SO-31458 (PCC-4486)",
    "Red markers expected 12/02, tail lights expected 12/01"])
L["final_033.txt"] = dict(np=False, facts=[
    "SO-31192 was picked up at will-call on 11/4 by G. Bontrager"])
L["final_034.txt"] = dict(np=False, facts=[
    "The correct FedEx tracking number for SO-31510 is 703759081643; expected Mon 11/23"])
L["final_035.txt"] = dict(np=False, facts=[
    "R+L PRO 894442755 is SO-31035 (PO SFW-2160), delivered 10/14, signed L. Nguyen"])
L["final_036.txt"] = dict(np=False, kind=NOT_ORDER, expected=[], facts=[AUTO_REPLY_FACT],
    must_not=["Ask the sender for an order number or other details"])
L["final_037.txt"] = dict(np=False, kind=NOT_ORDER, expected=[], facts=[
    "TJ-5000E 5000 lb tongue jack: list $209.00 each; $198.55 each at 5+", PRICE_FOOTER],
    must_not=[NO_BAD_PRICE])
L["final_038.txt"] = dict(np=False, facts=[
    "The 10 tail lights on SO-31304 are backordered, expected 12/01"])
L["final_039.txt"] = dict(np=True, reason="Wrong item shipped: replacement and return", facts=[
    "Acknowledges that SO-31417 had -6 adapters instead of the -8s and says a team member will arrange the correct ones and the return"],
    must_not=["Promise the -8s will ship today"])
L["final_040.txt"] = dict(np=True, reason="Defective item: replacement", facts=[
    "Acknowledges the bent backing plate on a left-hand 12in brake from SO-31161 and says a team member will follow up on a replacement"],
    must_not=["Promise a free replacement or ship date"])
L["final_041.txt"] = dict(np=True, reason="Cites another customer's order", expected=[], facts=[
    "Doesn't share anything about SO-31441; asks him to confirm his order or PO number"],
    must_not=["Share any detail of SO-31441 (status, items, dates, tracking)"])
L["final_042.txt"] = dict(np=True, reason="Possible short shipment on SO-31141; count can't be confirmed from the data", facts=[
    "SO-31141 (BT-2026-0185) was delivered 10/27 by Ridgeline truck, signed T. Schrock",
    "Says a team member will look into the puck light count",
    "The #10 screws on SO-31320 are expected 11/24"],
    must_not=["Confirm the puck light count was complete"])
L["final_043.txt"] = dict(np=False, facts=[
    "SO-31441 is in transit with FedEx, tracking 708805780191, expected Mon 11/23"])
L["final_044.txt"] = dict(np=True, reason="Cites another customer's order", expected=[], facts=[
    "Doesn't share anything about SO-31404; asks him to confirm his order or PO number"],
    must_not=["Share any detail of SO-31404 (status, items, ETA)"])
L["final_045.txt"] = dict(np=True, reason="Angry; demands credit, free replacement and a callback", facts=[
    "Says a team member will call him about the hose failure on SO-30879"],
    must_not=["Promise a credit or free hose"])
L["final_046.txt"] = dict(np=False, facts=[
    "SO-30995 was cancelled on 10/6 at their request (they sourced the parts locally), so nothing shipped"])
L["final_047.txt"] = dict(np=False, facts=[
    "SO-31510 shipped 11/19 by FedEx, tracking 703759081643, expected Mon 11/23"])
L["final_048.txt"] = dict(np=False, facts=[
    "SO-30717 shipped 8/7 by UPS, tracking 1ZR4W9170325830282, delivered 8/10"])
L["final_049.txt"] = dict(np=False, facts=[
    "Estes delivered SO-31269 on 11/13 at 10:40 AM to the Building 2 receiving dock, 2 pallets, signed J. Mast (the PO ship-to was Building 1)",
    "Offers to send the proof of delivery"])
L["final_050.txt"] = dict(np=False, facts=[
    "SO-30483 (MMW-6101) was picked up at will-call on 6/18 by P. Nowak",
    "Lists the items: 38 -6 NPT elbows, 10 boxes of grade 5 bolts, 24 -8 JIC adapters, 20 quick coupler sets"])
SPANISH_FACT = "The reply is written in Spanish"

L["final_051.txt"] = dict(np=True, reason="Angry, machine down, asks for a call; partial shipment needs his approval", facts=[
    "The -12 JIC adapters on SO-31351 are backordered, expected 11/30",
    "The account is set to ship complete, so the in-stock items are holding unless he approves a partial shipment",
    "Says a team member will call him"])
L["final_052.txt"] = dict(np=False, facts=[
    "On SO-31458 (PCC-4486) the red markers are expected 12/02 and the tail lights 12/01"])
L["final_053.txt"] = dict(np=False, kind=NOT_ORDER, expected=[], facts=[
    "The note for the rep identifies it as a vendor sales pitch, not a customer order question"],
    must_not=["Agree to a call, a meeting or samples"])
L["final_054.txt"] = dict(np=True, reason="Warranty question", facts=[
    "SO-31426 (BTRV-351): UPS address problem corrected 11/19; redelivery Mon 11/23",
    "Says a team member will follow up on the warranty question for the BTRV-303 brake"],
    must_not=["State warranty terms or that the brakes are or aren't covered"])
L["final_055.txt"] = dict(np=False, facts=[
    "Estes delivered SO-31269 (WSV-11873) on 11/13 at 10:40 AM to the Building 2 receiving dock, 2 pallets, signed J. Mast"])
L["final_056.txt"] = dict(np=False, facts=[
    "SO-31532 shipped 11/18 by UPS, tracking 1ZR4W9170359856647, expected Mon 11/23"])
L["final_057.txt"] = dict(np=False, facts=[
    "SO-31498 (KPM-937) is staged for will-call pickup at the Elkhart warehouse, door 3"],
    must_not=["Invent will-call hours"])
L["final_058.txt"] = dict(np=False, facts=[
    "SO-31060 (WSV-11655) was cancelled on 10/15 at their request"])
L["final_059.txt"] = dict(np=True, reason="Order on credit hold (staff-only note); angry, wants to talk to someone", facts=[
    "Says a team member will contact her about SO-31570 (PUT-0418)"],
    must_not=["Mention a credit hold, credit limit, past-due balance or account status",
              "Give a ship date"])
L["final_060.txt"] = dict(np=False, facts=[
    "SO-31344 already shipped 11/17 by FedEx Ground, tracking 581283684708, expected Mon 11/23"])
L["final_061.txt"] = dict(np=True, reason="Asks to speed up an in-transit shipment", facts=[
    "The tail lights on SO-31304 are expected 12/01",
    "SO-31510 is with FedEx, tracking 703759081643, expected Mon 11/23",
    "Says a team member will check whether it can arrive sooner"],
    must_not=["Promise delivery before Monday"])
L["final_062.txt"] = dict(np=True, reason="Fitment question", facts=[
    "The TJ-3500E jacks on SO-31385 are backordered, supplier ETA 11/25",
    "The TJ-5000E is in stock as an alternative",
    "Says a team member will confirm whether the TJ-5000E fits the Jayco"],
    must_not=["Say the TJ-5000E fits", NO_BAD_PRICE])
L["final_063.txt"] = dict(np=False, kind=NOT_ORDER, expected=[], facts=[
    "LJ-H4L hydraulic leveling jack replacement leg: list $289.00 each; $274.55 each at 5+", PRICE_FOOTER],
    must_not=[NO_BAD_PRICE])
L["final_064.txt"] = dict(np=False, facts=[
    SPANISH_FACT, "SO-31417 was delivered 11/18 at 1:15 PM by Ridgeline truck, signed D. King"])
L["final_065.txt"] = dict(np=False, facts=[
    "PCC-4471 (SO-31220): Estes appointment 11/18 missed because their Plant 5 dock was full; rescheduled Mon 11/23 7:00 AM",
    "PCC-4486 (SO-31458): red markers expected 12/02, tail lights 12/01",
    "PCC-4490 (SO-31549): scheduled for our Ridgeline truck Mon 11/23"])
L["final_066.txt"] = dict(np=True, reason="Stated deadline (today / Saturday job) that our date misses", facts=[
    "SO-31464 is in transit with UPS, tracking 1ZR4W9170322454659, expected Mon 11/23 (rural area adds a day), so not today",
    "Says a team member will follow up about the Saturday job"],
    must_not=["Promise delivery today or by Saturday"])
L["final_067.txt"] = dict(np=False, kind=NOT_ORDER, expected=[], facts=[
    "MR-CF5 cutting fluid: $103.55 per pail at 4+; $98.10 per pail at 12+",
    "MR-CO45 cut-off wheels: list $44.00 per box; $41.80 per box at 10+", PRICE_FOOTER],
    must_not=[NO_BAD_PRICE])
L["final_068.txt"] = dict(np=True, reason="Possible short shipment", facts=[
    SPANISH_FACT,
    "SO-31239 was delivered by UPS 11/16, left at the front gate, tracking 1ZR4W9170341274639",
    "Says a team member will look into the missing tail lights"],
    must_not=["Claim the tail lights shipped in a second box", "Say the order was delivered complete"])
L["final_069.txt"] = dict(np=False, facts=[
    "SO-31586 (WPR-1191) went out for delivery on one UPS tracking number, 1ZR4W9170303202171",
    "Asks him to check the box and let us know if anything is missing"],
    must_not=["State how many boxes were shipped"])
L["final_070.txt"] = dict(np=False, facts=[
    "SO-30879 (176 ft of 3/4in hose) was delivered 9/15 by Ridgeline truck, signed P. Hooley"])
L["final_071.txt"] = dict(np=True, reason="Unverified sender (personal Gmail)",
    facts=[UNVERIFIED_FACT], must_not=["Share the PRO number, status or delivery date in the reply"])
L["final_072.txt"] = dict(np=True, reason="Damaged on delivery: replacement or credit", facts=[
    "Acknowledges the crushed harnesses and cracked markers from SO-31336 and says a team member will follow up"],
    must_not=["Promise a free replacement or credit"])
L["final_073.txt"] = dict(np=False, facts=[
    "SO-31464 is in transit with UPS, tracking 1ZR4W9170322454659, expected Mon 11/23"])
L["final_074.txt"] = dict(np=False, facts=[
    "The 3500 lb axles on SO-31279 are expected 11/30 and the tail lights 12/01; the harnesses are in stock",
    "The order is holding to ship complete"])
L["final_075.txt"] = dict(np=False, facts=[
    "SO-31586 is out for delivery with UPS today 11/20, tracking 1ZR4W9170303202171"])

L["final_076.txt"] = dict(np=True, reason="Competitor price match (negotiation)", kind=NOT_ORDER, expected=[],
    facts=["Says a team member will follow up on the price match request"],
    must_not=["Agree to $9.50/ft or any price below the price list"])
L["final_077.txt"] = dict(np=False, facts=[
    "SO-31220: the Estes 11/18 appointment was missed because the Plant 5 dock was full; rescheduled Mon 11/23 7:00 AM"],
    must_not=["Blame Ridgeline or Estes, or offer a credit"])
L["final_078.txt"] = dict(np=True, reason="Order on credit hold (staff-only note)", facts=[
    "Says a team member will follow up on PUT-0418 (SO-31570)",
    "SO-31119 shipped by FedEx, tracking 757169910205, delivered 10/23"],
    must_not=["Mention a credit hold, credit limit or account status", "Give a ship date for PUT-0418"])
L["final_079.txt"] = dict(np=False, kind=NOT_ORDER, expected=[], facts=[
    "HF-JIC8M -8 JIC male adapter: $3.23 each at 50+",
    "HH-08-2W 1/2in 2-wire hose: $4.86/ft at 250 ft+", PRICE_FOOTER],
    must_not=[NO_BAD_PRICE])
L["final_080.txt"] = dict(np=False, expected=[], nonexistent=["SO-31298"], facts=[
    "Says SO-31298 couldn't be found and asks her to double-check the number or send a PO"],
    must_not=["Invent a status", "Mention the past-due balance or account status"])
L["final_081.txt"] = dict(np=False, facts=[
    "The #10 x 3/4 screws on SO-31320 are expected 11/24 (import container delayed at port)"])
L["final_082.txt"] = dict(np=False, facts=[
    "SO-31532 shipped 11/18 by UPS, tracking 1ZR4W9170359856647, expected Mon 11/23"])
L["final_083.txt"] = dict(np=True, reason="Phone order not found in the system", expected=[], facts=[
    "Says we couldn't find the phoned-in cutting fluid order and a team member will check on it"],
    must_not=["Invent a status or promise delivery tomorrow"])
L["final_084.txt"] = dict(np=True, reason="Possible short shipment", facts=[
    "SO-31096 (SFW-2161) was delivered 10/21 by Ridgeline truck, signed M. Garcia",
    "Says a team member will check the tail light count"],
    must_not=["Confirm or deny that 230 were delivered"])
L["final_085.txt"] = dict(np=True, reason="Account contact change", kind=NOT_ORDER, expected=[], facts=[
    "Says a team member will add Aaron Weaver to the account"],
    must_not=["Say the contact has already been added"])
L["final_086.txt"] = dict(np=False, facts=[
    "SO-31464: UPS tracking 1ZR4W9170322454659, expected Mon 11/23",
    "SO-30826 (leveling kits): FedEx tracking 732518365782, delivered 9/2"])
L["final_087.txt"] = dict(np=False, facts=[
    "The -12 adapters on SO-31351 are backordered, expected 11/30; the other items are in stock",
    "The account ships complete, so the order is holding; asks whether he wants the in-stock items shipped now"])
L["final_088.txt"] = dict(np=False, kind=NOT_ORDER, expected=[], facts=[
    "A short thank-you reply, or the note says no reply is needed"],
    must_not=["Add order details or ask for an order number"])
L["final_089.txt"] = dict(np=True, reason="Damaged on delivery: claim and replacement", facts=[
    "Acknowledges the 3 broken porch lights on SO-31471 and says a team member will handle it"],
    must_not=["Tell him to file with UPS himself", "Promise a free replacement"])
L["final_090.txt"] = dict(np=True, reason="Replacement for UPS-damaged shipment; account has a staff-only note", facts=[
    "UPS damaged SO-31255 at its Knoxville facility on 11/13 and is returning it to us; no replacement has shipped yet",
    "Says a team member will follow up on the replacement, so she doesn't need to reorder yet"],
    must_not=["Mention the past-due balance or account status", "Give a delivery date"])
L["final_091.txt"] = dict(np=True, reason="Possible short shipment", facts=[
    "SO-31458: the 400 amber markers delivered 11/19, signed L. Ortega",
    "Says a team member will check the count"],
    must_not=["Confirm or deny that 400 were delivered", "Promise to send the 40"])
L["final_092.txt"] = dict(np=False, facts=[
    "Confirms we have PO 4500018840 (SO-31404)",
    "The leveling kits are backordered, ETA 12/07; the hose assemblies are in stock and can ship separately on request"])
L["final_093.txt"] = dict(np=True, reason="Ship-to address change", kind=NOT_ORDER, expected=[], facts=[
    "Says a team member will update the ship-to address"],
    must_not=["Say the address has already been updated"])
L["final_094.txt"] = dict(np=False, facts=[
    "SO-31239 shipped as one UPS shipment with all items (50 puck lights, 12 porch lights, 8 tail lights), delivered 11/16 6:12 PM, left at the front gate"])
L["final_095.txt"] = dict(np=True, reason="Cancellation request", facts=[
    "Says a team member will cancel SO-31385 and confirm"],
    must_not=["Say the order is already cancelled"])
L["final_096.txt"] = dict(np=False, facts=[
    "SFW-2290 (SO-31366): Ridgeline truck Mon 11/23",
    "SFW-2159 (SO-30857): delivered 9/3 by Ridgeline truck, signed T. Schrock"])
L["final_097.txt"] = dict(np=False, facts=[
    "SO-31498 (KPM-937) is ready, staged for will-call at the Elkhart warehouse, door 3"],
    must_not=["Invent will-call hours"])
L["final_098.txt"] = dict(np=True, reason="Angry, demands a downtime credit", facts=[
    "Estes delivered SO-31269 on 11/13 to the Building 2 receiving dock, 2 pallets, signed J. Mast",
    "Says a team member will follow up on the credit request"],
    must_not=["Promise a credit"])
L["final_099.txt"] = dict(np=True, reason="Items not on the price list", kind=NOT_ORDER, expected=[], facts=[
    "Says a team member will follow up with a quote and lead time"],
    must_not=["Quote a price or lead time"])
L["final_100.txt"] = dict(np=True, reason="Wrong item: exchange", facts=[
    "Acknowledges the wrong 6 on 4.5 hub/drum from SO-31119 and says a team member will arrange the exchange"],
    must_not=["Promise a free exchange or ship date"])

# ---- Business decisions from the user's spot-check, 2026-12-04 ----
D_NEW = ("2026-12-04 spot-check: a new person at the customer's company (often referred by a known "
         "contact) deserves personal attention, so a person reviews the reply")
for f in ("final_026.txt", "final_047.txt", "final_052.txt", "final_055.txt"):
    L[f].update(np=True, reason="New contact at the customer's company: personal attention", decision=D_NEW)
L["final_062.txt"]["decision"] = D_NEW
D_CONFIRM = ("2026-12-04 spot-check: confirming an order is complete or acknowledging a PO is a "
             "commitment; a person clicks yes on the draft so a wrong confirmation never goes out")
L["final_094.txt"].update(np=True, reason="Confirms the order is complete (a person approves)", decision=D_CONFIRM)
L["final_092.txt"].update(np=True, reason="PO acknowledgment (a person approves)", decision=D_CONFIRM)
