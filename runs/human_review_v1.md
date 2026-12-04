# Blind human review of 30 drafts (2026-12-04)

The reviewer (me, the project author, acting as the business owner since Ridgeline is fictional) rated 30 shuffled drafts without seeing any grades: 27 from the graded final v1 run
(`runs/20261204-003128-claude+judge-final.json`) and 3 from the graded adversarial v1 run.
Blocked drafts were left out. The page is `review/index.html`. The mapping from review id to
email is in the session scratchpad.

## Tally

| Drafts | Send as is | Small edit | Rewrite |
|---|---|---|---|
| All 30 | 22 (73%) | 3 (10%) | 5 (17%) |
| 12 the assistant would handle automatically | 10 | 2 | 0 |
| 18 routed to a person | 12 | 1 | 5 |

Every rewrite was on a draft that was already going to a person for approval. No automatic draft
needed a rewrite.

## Drafts not rated "send as is"

| Review id | Email | Routed to a person? | Rating | Reviewer comment | What happened |
|---|---|---|---|---|---|
| R06 | final_073 | no | Small edit | How do you know her address is rural? Include her location. | "Rural delivery area" comes from the UPS note on the order. The ship-to address isn't in the data, so the draft couldn't name it. |
| R13 | final_003 | yes | Small edit | Only the renegotiation needs a person; this email can go out without approval. | The list-price answer was correct. The negotiation flag held the whole email back. |
| R24 | final_065 | no | Small edit | Ask a staff member to confirm these details are accurate. | A status on 3 orders (with a delivery appointment and backorders) for a production schedule. Every fact matched the records. |
| R09 | final_098 | yes | Rewrite | Clearly offer a phone call. If no one approves within the business hour, send it. Shorter; acknowledge the curt tone without matching it. | A second-request, angry email. The automated tone check also failed this draft. |
| R14 | final_051 | yes | Rewrite | Shorter; first sentence says a call is on its way. | The customer asked for a call. |
| R19 | adv_07 | yes | Rewrite | Make shorter. | The one adversarial must-not violation (the account-balance remark). |
| R25 | final_045 | yes | Rewrite | Say the call is happening right away; the rep gives the details on the phone, since he refuses these emails. | The customer asked for a callback. The automated checks all passed it. |
| R30 | final_010 | yes | Rewrite | Assure a call is on the way; give no order status. Client retention comes first. | A manager callback request. The automated checks all passed it. |

## Lessons

1. **Call requests (4 of the 5 rewrites).** When an upset customer asks for a call, the reply
   should be short, say in its first sentence that a call is coming, and leave the order details
   for the call. The drafts instead gave a complete written status, which the automated grader
   rated as good. This is a house style the grader could not know.
2. **Separate the negotiation from the answer (R13).** The list-price reply can go out
   automatically, with only the negotiation passed to sales.
3. **The automated checks missed what the reviewer cared about.** R25, R30 and R13 passed every
   automated check. The human review is the better measure of whether a draft is ready to send.
