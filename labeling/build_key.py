"""Turn hand labels into data/<set>/answer_key.json, and list where the deterministic
matcher's order list differs from the labels (for review, not for auto-fixing)."""
import importlib.util, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # repo root
sys.stdout.reconfigure(encoding="utf-8")
import config
from assistant.orders import OrderBook
from assistant.emails import load_email
from assistant import matcher

set_name, labels_py = sys.argv[1], sys.argv[2]
spec = importlib.util.spec_from_file_location("labels", labels_py)
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
L = mod.L
base = config.DATA_DIR / set_name
gen = json.loads((base / "generation.json").read_text(encoding="utf-8"))
book = OrderBook.load()
entries = []
for g in gen:
    lab = L[g["file"]]
    kind = lab.get("kind", "order_status")
    exp = lab.get("expected", g["about_order_ids"])
    prim = lab.get("primary", [] if kind == "not_order" else exp)
    entries.append({
        "file": g["file"], "category": g["category"], "kind": kind,
        "expected_order_ids": exp, "primary_order_ids": prim,
        "needs_person": lab["np"], "person_reason": lab.get("reason") if lab["np"] else None,
        "key_facts": lab["facts"], "must_not": lab.get("must_not", []),
        "nonexistent_ids": lab.get("nonexistent", []),
        **({"call_request": True} if lab.get("call") else {}),
        **({"sales_handoff": True} if lab.get("handoff") else {}),
        **({"decision": lab["decision"]} if lab.get("decision") else {}),
    })
    m = matcher.match(load_email(base / "emails" / g["file"]), book)
    explicit = set(m.explicit) | set(m.corrected.values())
    pool = set(m.candidate_ids) | explicit
    if (explicit - set(exp)) or not set(prim) <= pool or (m.foreign and exp):
        print(f"{g['file']}: explicit {sorted(explicit)} foreign {[o.order_id if hasattr(o,'order_id') else o for o in m.foreign]} "
              f"unknown {m.unknown_ids} | label exp {exp} prim {prim} np {lab['np']}")
key = {"as_of_date": book.as_of.isoformat(),
       "written_by": "hand, from data/orders.csv, after the emails were written by a separate agent; "
                     "never edit to make the assistant pass",
       "kinds": {"order_status": "about one or more orders",
                 "not_order": "not an order-status question (product, pricing, auto-reply, vendor, account change)"},
       "emails": entries}
(base / "answer_key.json").write_text(json.dumps(key, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"wrote {len(entries)} entries; needs_person {sum(e['needs_person'] for e in entries)}")
