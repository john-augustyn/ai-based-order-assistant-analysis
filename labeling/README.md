# Labeling and blind-review tools

How the final, final2 and adversarial answer keys and the two blind reviews were made.

- `labels_*.py`: the hand labels (one entry per email), written from `data/orders.csv` after a
  separate agent wrote the emails. `build_key.py <set> <labels.py>` turns them into
  `data/<set>/answer_key.json`. `dump_emails.py <set> <from> <to>` prints emails next to their
  order records, for labeling.
- `build_review.py`, `build_review_v2.py`: build the blind review pages in `review/` from a graded
  run. `review_mapping*.json` links each review id (R01...) back to its test email.
  Results: `runs/human_review_v1.md` and `runs/human_review_v2.md`.

These scripts were run from a temporary folder, so their paths (the scratchpad and
`C:\Users\jtaus\Documents\order-assistant`) may need adjusting to rerun them.
