"""Build the blind human-review page: 30 drafts, shuffled, no grades shown.
Writes review/index.html in the project and the private mapping (review id -> file, run)
to this labeling folder, so the page reveals nothing about which drafts passed."""
import glob, html, json, random, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]  # repo root
SCRATCH = Path(__file__).parent
sys.path.insert(0, str(ROOT))
from assistant.emails import load_email

final_run = Path(sorted(glob.glob(str(ROOT / "runs/*claude+judge-final2.json")))[-1])
adv_run = Path(sorted(glob.glob(str(ROOT / "runs/*claude+judge-adversarial.json")))[-1])
rng = random.Random(202612042)

def pick(run_path, set_dir, n):
    r = json.loads(run_path.read_text(encoding="utf-8"))
    pool = [e for e in r["emails"] if not e["result"]["blocked"]]
    return [(set_dir, run_path.name, e) for e in rng.sample(pool, n)]

items = pick(final_run, "final2", 30)
rng.shuffle(items)
cards, mapping = [], {}
for i, (set_dir, run_name, e) in enumerate(items, 1):
    rid = f"R{i:02d}"
    mapping[rid] = {"set": set_dir, "file": e["file"], "run": run_name}
    em = load_email(ROOT / "data" / set_dir / "emails" / e["file"])
    res = e["result"]
    cards.append({
        "id": rid, "from": em.sender, "subject": em.subject,
        "date": em.date.strftime("%a %b %d, %I:%M %p").replace(" 0", " "),
        "body": em.body.strip(), "rsubject": res["reply_subject"], "reply": res["reply_body"].strip(),
        "person": bool(res["needs_person"]), "note": res.get("note_for_rep", "") or "", "auto": res.get("auto_send_after", ""), "handoff": bool(res.get("handoffs")),
    })
(SCRATCH / "review_mapping_v2.json").write_text(json.dumps(mapping, indent=2), encoding="utf-8")
tpl = (SCRATCH / "review_template_v2.html").read_text(encoding="utf-8")
data = json.dumps(cards, ensure_ascii=False).replace("</", "<\\/")
out = ROOT / "review" / "v2" / "index.html"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(tpl.replace("/*DATA*/[]", data), encoding="utf-8")
print(f"wrote {out} with {len(cards)} drafts; to a person: {sum(c['person'] for c in cards)}")
