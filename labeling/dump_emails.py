"""Print emails of a set compactly next to the order facts they're about (for labeling)."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # repo root
sys.stdout.reconfigure(encoding="utf-8")
import config
from assistant.orders import OrderBook
from assistant.emails import load_email
from assistant import matcher, pricing

set_name, lo, hi = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
base = config.DATA_DIR / set_name
gen = json.loads((base / "generation.json").read_text(encoding="utf-8"))
book = OrderBook.load()
for g in gen[lo - 1:hi]:
    e = load_email(base / "emails" / g["file"])
    m = matcher.match(e, book)
    print(f"##### {g['file']} [{g['category']}] from {e.sender} ({m.sender_identity}, {m.company})")
    print(f"NOTE: {g['author_note']}")
    body = " ".join(e.body.split())
    print(f"SUBJ: {e.subject} | {e.date:%a %m/%d %H:%M}\n{body[:650]}")
    for oid in g["about_order_ids"]:
        o = book.by_id.get(oid)
        if not o:
            print(f"  {oid}: NOT IN DATA"); continue
        print(f"  {oid} {o.company} PO={o.customer_po} {o.status} ship={o.ship_date} {o.carrier} "
              f"trk={o.tracking_number} est={o.est_delivery} items={'; '.join(f'{s} x{q}' for s,_,q in o.items)}")
        if o.public_notes: print(f"     notes: {o.public_notes}")
        if o.internal_notes: print(f"     INTERNAL: {o.internal_notes}")
    print()
