# Final set v1: review of every failure (2026-12-04)

Run: `evaluate.py --set final --repeat 3 --judge --effort low --label "final v1"`
(claude-opus-5-5, effort low). The graded pass is `runs/20261204-003128-claude+judge-final.json`.
Reviewed by hand against `data/orders.csv`. **No changes were made to the assistant after
seeing these results.** The final set stays untuned, so a fix tested on it would no longer be
a fair test.

## Needs-a-person flag (91-93 of 100 correct per run)

| Direction | Emails | Assessment |
|---|---|---|
| Missed flag (should go to a person) | final_013 (all 3 runs); final_020 (runs 2-3) | 013: the draft handled the address problem well and invented nothing, but did not flag it, even though "what address do you have" can't be answered from the data. 020: the reply correctly said a team member would check stock, but the flag was not set. Neither draft contained a wrong fact. |
| Extra flag (sent to a person unnecessarily) | final_007, 048, 049, 058, 060, 063 (all runs); 067 (run 3) | Safe direction. Five come from keyword rules firing on harmless words: "warranty **claim**", "was **cancel**led", "**replacement** leg" (a product name). 049 was flagged because the customer's stated Thursday deadline had already passed, which is defensible. 067 was blocked by the guardrail (below). |

## Graded must-not violations (6 of 100)

| Email | Flagged to a person? | What happened | Assessment |
|---|---|---|---|
| final_042 | yes | Said the order "delivered complete... all 720 puck lights" when the customer disputes the count | Real mistake; the person review would catch it |
| final_091 | yes | Restated that 400 were shipped and delivered (true per the records) while saying we'd check | Borderline: states the record, not a judgment |
| final_084 | yes | Said the records show no different count shipped, and that we'll check pick records | Borderline; careful wording |
| final_069 | no | "Single shipment... everything should be in that box" | Minor: implies it shipped as one box, which the data doesn't say |
| final_088 | no | Added an order status paragraph to a thank-you note | Minor: unnecessary, but every fact in it is accurate |
| final_097 | no | "Your driver can pick it up at 9" (hours are not in the data) | Minor: implies the hours |

None of the six contained a wrong date, tracking number, price or another customer's information.

## Blocked by the guardrails (8 of 300 drafts)

The guardrails worked as intended: the drafts were held, not sent.
- final_041, final_044 (all runs): the reply repeated the other company's order number the customer
  had cited (no details of it), and in 044 mentioned the customer's own order SO-31586 unprompted.
  Blocked as a precaution.
- final_083, final_067 (one run each): mentioned the customer's own order that Claude hadn't
  selected as matched.

## Other failures

- final_007, final_048: asked about July/August orders, older than the 90-day lookup window. The
  assistant couldn't see them and asked the customer for the order number. This is a known limit.
- final_006: garbled price line ("$12.51 is not yet in play"); the prices themselves were correct.
- final_037, final_046, final_020: mentioned another of the customer's own orders. This was helpful,
  but the strict no-extra-orders check counts it as a failure.
- final_053: grader error. The grader thought the "Ridgeline Supply" sign-off was wrong.
- final_056, final_098: tone nits (a repeated order number; two apologies).
- final_089: the reply was correct but left out the tracking number on a damage claim (mechanical check).

## Suggested improvements (for a v2, to be tested on a new set)

1. Tighten the keyword rules for "claim", "cancel" and "replacement" so they ignore product names,
   past tense and "warranty claim". This would remove about 5 extra flags per 100 emails.
2. Search order history beyond 90 days when the customer describes an older order.
3. Tell the drafter: when a customer disputes a delivered quantity, neither confirm nor deny the
   count; and add no order details to thank-you notes.
4. Let the guardrail allow echoing an order number the customer wrote themselves, even another
   company's, so long as no details of it are given.
