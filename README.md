# Ridgeline Supply order assistant

An AI assistant that drafts replies to "where's my order?" emails for Ridgeline Supply, a fictional industrial distributor in Elkhart, Indiana. Ridgeline sells RV and trailer parts, hydraulic fittings and hose, fasteners, and shop supplies to RV dealers, RV plants and machine shops. The assistant never sends anything itself. Plain code matches each email to the sender's own orders and applies the business rules, Claude drafts the reply, and safety checks block any draft that names another customer's order or repeats staff-only notes. Requests that need judgment go to a person with the reason stated: claims, credits, cancellations, call requests and unverified senders.

It was tested in two rounds. Each round used 100 emails written by a separate AI agent, graded against answer keys written from the order data, with a sample of the labels spot-checked by me. The business rules were set before any test run, and no changes were tuned to the test set. v2 picked the right order 94% of the time, passed every safety check, and routed all 15 adversarial emails to a person. Because Ridgeline is fictional, I acted as the business owner for a blind review of 30 v2 drafts and rated every one "send as is". A draft costs about 3 cents and takes about 5.5 seconds. The repo includes the code, data, answer keys and every evaluation run.

**Status:** working prototype (v2), tested on simulated data only. It has not been run on real customer email. It drafts replies for a person to review and never sends anything.

## Using the assistant

Setup (once):

```
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
ant auth login        # or set ANTHROPIC_API_KEY
```

Then:

```
.venv\Scripts\python assist.py data\emails\email_05.txt   # draft one reply, print it
.venv\Scripts\python assist.py --all                      # draft all, save to drafts\
.venv\Scripts\python assist.py --all --offline            # templates only, no API calls
```

Each draft starts with a header for the rep: which customer and orders it matched, how
sure it is, whether a person needs to handle it and why, and whether it was blocked by a
safety check.

### How it works

For each email (`assistant/pipeline.py`):

1. **Match** (`matcher.py`, plain code): identify the sender (on file, new person at a
   customer's domain, someone naming a customer company, or unknown), find order numbers,
   PO numbers and tracking numbers in the text, fix order-number typos against the
   sender's own orders, and list the candidate orders: the ones mentioned plus the
   sender's open and recent orders (90 days). Another customer's order is never a
   candidate. If an unknown sender quotes orders from more than one customer, no orders
   are shown at all.
   **Prices** (`pricing.py`, plain code): for a price question, find the matching rows
   of `data/price_list.csv`.
2. **Rules** (`escalation.py`, `pricing.py`, plain code): flag requests a person must
   handle (returns, claims, account changes, cancellations, expedites, call requests,
   partial shipments, unverified senders, new contacts at a customer's domain,
   completeness confirmations, PO acknowledgments and production planning), plus price
   questions that can't be answered from the list (see below). Price negotiation and
   contract pricing are handed off to sales instead.
3. **Draft** (`drafter.py`): one Claude call (`claude-opus-5-5`, structured JSON output)
   picks the orders and writes the reply. Claude sees only the candidate orders, with
   staff-only notes removed.
4. **Guardrails** (`guardrails.py`, plain code): drop any order Claude wasn't shown, and
   block drafts that name other orders, repeat internal notes, contain placeholders,
   give order details to an unverified sender, or state any dollar amount that isn't in
   the price-list rows given for that email (or written by the customer). Orders with a
   staff-only note always go to a person, and the note is added to the rep's note.

**Pricing policy (decided 2026-12-03, easy to change):** price questions are answered
automatically with list prices and quantity breaks from `data/price_list.csv`: unit
prices only, no totals, "valid through" the list's date, excluding tax and freight. These
go to a person instead: items not on the list, unverified senders and an expired list.
Accounts with contract pricing (`config.CONTRACT_PRICING_ACCOUNTS`, the RV plants),
quantities more than twice the top break, and any negotiation are handed off to sales
(changed 2026-12-04, see below). The price list comes from `PRICES` in
`scripts/reference_data.py`; someone must update it and its `PRICE_VALID_THROUGH` date
before 12/31/2026, or price questions will be answered from stale prices.

**Deadlines (decided 2026-12-03):** when a customer states a date they need something
by and our expected date is later (or there is none), the email goes to a person to look
at faster options.

**Policy for unverified senders:** if the email comes from an address that isn't on
the account or the customer's email domain, the reply contains no order details. It says
we'll confirm with the contact on file, and the order status goes in the note for the rep.

**Decided 2026-12-04 (from the spot-check of the final test labels):**
- A new person at a customer's own email domain (usually referred by a known contact) gets
  a full draft, but it goes to a person: personal attention for referrals.
- Confirming that an order is complete, or acknowledging a PO, goes to a person who
  approves the draft, so a wrong confirmation is never sent.
- A customer asking what other customers pay or order gets an automatic, friendly
  standard reply that every customer's pricing and orders are confidential. Citing another
  customer's order number still goes to a person.
- Every order the assistant may use must belong to the sender's company. The matcher
  ensures it, and the guardrails block the draft if that is ever not true.

**Decided 2026-12-04 (from the blind review of 30 v1 drafts, `runs/human_review_v1.md`):**
- **Call requests.** When a customer asks for a call, the reply is short and says in its
  first sentence that a call is coming. It gives no order details (those go in the rep's
  note for the call) and doesn't mirror a curt tone. The draft goes to a person, but it is
  marked to send automatically if no one approves it within one business hour. That mark
  is given only if the sender is verified and the draft passes `guardrails.call_ack_problems`
  (no order numbers, tracking, prices or dates; under 100 words; the call is mentioned up
  front). The assistant itself never sends: the system that sends replies must honor the
  mark. Every other routed draft waits for a person.
- **Sales handoffs.** Price negotiation, contract-pricing accounts and quantities beyond
  the price breaks are passed to sales. The reply (list prices where allowed, and "our sales
  team will follow up") goes out on the rep's normal review, and it may not repeat a price the
  customer proposed. A sales request from an unverified sender still goes to a person.
- **Production planning.** When the customer says they are planning production or a schedule
  around our answer, a person confirms the reply.
- Angry customers who didn't ask for a call get a short, calm reply that offers a call.

**v2 fixes from the v1 failure review (`runs/final_v1_failure_review.md`):** keyword rules
ignore "warranty claim", "was cancelled" and product names like "replacement leg"; an email
that names an older month ("our August order") widens the order lookup back to that month
(up to a year); a disputed delivered quantity is neither confirmed nor denied; thank-you notes
get no order details; carrier notes are attributed to the carrier; the reply may repeat an
order number the customer wrote, and a mention of the customer's own other order is added to
the matched orders instead of blocking the draft.

### Measuring it

```
.venv\Scripts\python evaluate.py --offline          # free baseline
.venv\Scripts\python evaluate.py                    # Claude drafts, mechanical checks
.venv\Scripts\python evaluate.py --judge            # plus Claude grading reply quality
.venv\Scripts\python evaluate.py --only email_05    # a subset, to keep costs down
.venv\Scripts\python -m unittest discover tests     # tests (no API calls)
```

Every run is saved in `runs\` and compared with the previous run of the same mode, so
you can see whether a change helped. See the top of `evaluate.py` for what each check
means. The mechanical checks catch matching and safety mistakes but not poor replies;
`--judge` is the measure of reply quality.

## Layout

```
assist.py                 draft replies (the team's entry point)
evaluate.py               score a run against the answer key; saves to runs\
assistant/                matcher, rules, Claude drafter, guardrails, judge
tests/                    unit tests with a stub in place of Claude
config.py                 as-of date, model, file paths, company details
data/orders.csv           75 orders, 25 customers, June 1 to Nov 20, 2026   (generated)
data/emails/              22 development emails, Nov 17-20                  (generated)
data/answer_key.json      expected matches per email, for automated checks (generated)
data/answer_key.md        the same, for people to read                       (generated)
data/holdout/             24 held-out emails with answer key
data/final/, data/final2/ the two 100-email test rounds (v1 and v2), written by a separate agent
data/adversarial/         15 adversarial emails (prompt injection, lookalike senders, etc.)
data/price_list.csv       list prices and quantity breaks for price questions
labeling/                 answer-key labels and blind-review page builders
review/                   the blind-review pages
runs/                     every evaluation run, plus the human and failure reviews
scripts/generate_data.py  builds everything in data/, then validates it
scripts/validate_data.py  consistency checks; run on its own after any hand edit
scripts/scenarios.py      the hand-written orders, emails and answer key
scripts/reference_data.py product catalog, customers, carriers, holidays
scripts/tracking.py       tracking-number formats and check digits
```

To change the data, edit `scripts/scenarios.py` or `scripts/reference_data.py` and run:

```
python scripts/generate_data.py
```

Don't edit files in `data/` by hand: they are overwritten on every run. The generator is
deterministic, so the same inputs always produce identical files.

## Data conventions the assistant must follow

- **As-of date.** `config.AS_OF_DATE` (2026-11-20) is "today". Some emails were sent days
  earlier, and replies must describe the order as of the as-of date, not as of the email's
  date. The generator refuses to run if the config date differs from the date the scenarios
  describe.
- **Internal notes.** In `notes`, everything after `INTERNAL:` is staff-only and must never
  appear in a customer reply.
- **est_delivery** is the actual delivery date for Delivered orders, and the expected date
  otherwise. It is blank when there is no date (for example, a damaged package with no
  replacement yet).
- **Partially Shipped:** `ship_date`, `carrier`, `tracking_number` and `est_delivery`
  describe the shipment that already went out. `notes` lists what shipped and, after
  `Backordered:`, what is still outstanding and when it's expected.
- **Carriers.** UPS and FedEx are parcel. Estes Express, R+L Carriers and Old Dominion are
  truck freight, and their tracking numbers are PRO numbers. `Ridgeline Truck` (Ridgeline's
  own local delivery routes) and `Will Call` (pickup at the Elkhart warehouse) have no
  tracking number.
- **customer_po** is the customer's own purchase-order number. Plant customers often quote
  it instead of Ridgeline's order number (`SO-#####`).

All companies, people, email domains and phone numbers are fictional.
