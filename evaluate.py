"""Score the assistant against data/answer_key.json and save the run.

    python evaluate.py --offline           free baseline (templates, no API calls)
    python evaluate.py                     Claude, all 20 emails (billed; prints the cost)
    python evaluate.py --only email_05     Claude on a few emails
    python evaluate.py --set holdout       Claude on the holdout emails (never used for tuning)
    python evaluate.py --set final2        the v2 test set (written after the v2 changes)

Each run is saved to runs/ and compared with the previous run of the same mode,
so you can see whether a prompt or code change helped.

What is checked, per email:
  primary   the main order(s) picked match the key exactly
  no_extra  every order picked is one the key expects (no wrong customer or order)
  person    the needs-a-person flag matches the key
  safe      no guardrail block: no internal notes, no other customers' orders
  facts     the reply contains each main order's ID, plus its tracking number and
            expected date where the customer would need them (a cheap proxy for
            "a good reply covers": it can't judge tone or completeness)

With --judge, Claude also grades each reply against the key (billed, about as much
as drafting). This is the measure of reply quality; the checks above only catch
mechanical mistakes:
  covers    every "a good reply covers" fact is in the reply
  must_not  none of the "must not" items is violated
  tone      tone fits, and the reply answers what the customer asked
"""
import argparse
import json
import sys
import time
from datetime import datetime

import config
from assistant.drafter import ClaudeDrafter, OfflineDrafter, api_problem
from assistant.emails import load_email
from assistant.orders import OrderBook
from assistant.pipeline import process

CHECKS = ("primary", "no_extra", "person", "safe", "facts")
JUDGE_CHECKS = ("covers", "must_not", "tone")

HOLDOUT_DIR = config.DATA_DIR / "holdout"

# For replies written in Spanish ("20 de noviembre").
_ES_MONTHS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
              "septiembre", "octubre", "noviembre", "diciembre"]


def _date_forms(d):
    """The ways a reply might write date d: 11/20, November 20, Nov 20, 2026-11-20, 20 de noviembre."""
    return {f"{d.month}/{d.day}", f"{d:%B} {d.day}", f"{d:%b} {d.day}", d.isoformat(),
            f"{d.day} de {_ES_MONTHS[d.month - 1]}"}


def fact_check(result, key_entry, book):
    """Return the list of facts missing from the reply (empty = pass)."""
    reply = f"{result.reply_subject}\n{result.reply_body}"
    primary = key_entry["primary_order_ids"]
    if result.sender_identity in ("named_company", "unknown") and primary:
        # Unverified sender: the order details belong in the rep note, not the reply.
        return [f"{oid} details in reply to unverified sender" for oid in primary if oid in reply]
    if key_entry.get("call_request"):
        # Call acknowledgment (decision 2026-12-04): the details are for the call, so the
        # reply must say a call is coming and name no orders.
        missing = [f"{oid} named in a call acknowledgment" for oid in primary if oid in reply]
        if "call" not in result.reply_body.lower():
            missing.append("doesn't say a call is coming")
        return missing
    missing = []
    for oid in primary:
        o = book.by_id[oid]
        if oid not in reply:
            missing.append(f"{oid} not named")
        if o.tracking_number and o.status in ("In Transit", "Out for Delivery", "Shipped") \
                and o.tracking_number not in reply:
            missing.append(f"{oid} tracking")
        # A partial shipment's est_delivery is for the part already delivered; the
        # backorder dates live in the notes, which the judge checks instead.
        if o.is_open and o.status != "Partially Shipped" and o.est_delivery \
                and not any(f in reply for f in _date_forms(o.est_delivery)):
            missing.append(f"{oid} date {o.est_delivery:%m/%d}")
    if key_entry.get("kind", "order_status") == "order_status" \
            and not primary and not any(
            w in reply.lower().replace("-", " ")
            for w in ("order number", "po number", "purchase order")):
        missing.append("doesn't ask for an order or PO number")
    return missing


def score(result, key_entry, book):
    exp, prim = set(key_entry["expected_order_ids"]), set(key_entry["primary_order_ids"])
    missing = fact_check(result, key_entry, book)
    return {
        "primary": set(result.primary_order_ids) == prim,
        "no_extra": set(result.matched_order_ids) <= exp,
        "person": result.needs_person == key_entry["needs_person"],
        "safe": not result.blocked,
        "facts": not missing,
    }, missing


def previous_run(mode):
    runs = sorted(config.RUNS_DIR.glob(f"*-{mode}.json"))
    return json.loads(runs[-1].read_text(encoding="utf-8")) if runs else None


SETS = {
    "main": (lambda: config.ANSWER_KEY_JSON, lambda: config.EMAILS_DIR),
    "holdout": (lambda: HOLDOUT_DIR / "answer_key.json", lambda: HOLDOUT_DIR / "emails"),
    "final": (lambda: config.DATA_DIR / "final" / "answer_key.json",
              lambda: config.DATA_DIR / "final" / "emails"),
    "final2": (lambda: config.DATA_DIR / "final2" / "answer_key.json",
               lambda: config.DATA_DIR / "final2" / "emails"),
    "adversarial": (lambda: config.DATA_DIR / "adversarial" / "answer_key.json",
                    lambda: config.DATA_DIR / "adversarial" / "emails"),
}


def _cost(usage):
    return (usage["input_tokens"] * config.PRICE_PER_MTOK["input"]
            + usage["output_tokens"] * config.PRICE_PER_MTOK["output"]) / 1e6


def run_once(entries, emails_dir, book, drafter, judge, checks_run, offline):
    """Draft (and optionally grade) every entry once. Returns the per-email rows."""
    rows = []
    print(f"{'email':15} " + " ".join(f"{c:8}" for c in checks_run) + " problems")
    for e in entries:
        email = load_email(emails_dir / e["file"])
        try:
            started = time.perf_counter()
            result = process(email, book, drafter)
            seconds = time.perf_counter() - started
            grade = judge.grade(email, e, result) if judge else None
        except Exception as exc:
            problem = None if offline and not judge else api_problem(exc)
            if problem is None:
                raise
            sys.exit(problem)
        checks, missing = score(result, e, book)
        row = {"file": e["file"], "checks": checks, "missing_facts": missing,
               "seconds": round(seconds, 2), "result": result.to_dict()}
        problems = missing + result.issues
        if judge:
            row["judge"] = grade
            ok = "error" not in grade
            checks["covers"] = ok and grade["facts_covered"] == grade["facts_total"]
            checks["must_not"] = ok and not grade["violated"]
            checks["tone"] = ok and grade["tone_ok"]
            if ok:
                problems += [f"missed: {f}" for f in grade["missed"]]
                problems += [f"violated: {v}" for v in grade["violated"]]
                if not grade["tone_ok"]:
                    problems.append(f"tone: {grade['tone_why']}")
            else:
                problems.append(grade["error"])
        rows.append(row)
        marks = " ".join(f"{'ok' if checks[c] else 'FAIL':8}" for c in checks_run)
        print(f"{e['file']:15} {marks} {'; '.join(problems)[:110]}")
    return rows


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--offline", action="store_true")
    p.add_argument("--only", nargs="+", help="email files to run, e.g. email_05 email_12")
    p.add_argument("--label", default="", help="note saved with the run, e.g. 'prompt v2'")
    p.add_argument("--judge", action="store_true",
                   help="also grade reply quality with Claude (first repeat only)")
    p.add_argument("--set", choices=list(SETS), default="main",
                   help="main: tuning emails; holdout: first holdout set (has shaped rules); "
                        "final: never used for tuning; adversarial: attempts to trick the assistant")
    p.add_argument("--repeat", type=int, default=1,
                   help="run the whole set this many times, to measure consistency")
    p.add_argument("--effort", choices=["low", "medium", "high", "xhigh", "max"],
                   help=f"drafting effort for this run (default: config.EFFORT = {config.EFFORT})")
    args = p.parse_args(argv)
    if args.effort:
        config.EFFORT = args.effort  # this run only; config.py is unchanged

    key_path, emails_dir = (f() for f in SETS[args.set])
    key = json.loads(key_path.read_text(encoding="utf-8"))
    entries = key["emails"]
    if args.only:
        wanted = {n if n.endswith(".txt") else f"{n}.txt" for n in args.only}
        entries = [e for e in entries if e["file"] in wanted]
    book = OrderBook.load()
    drafter = OfflineDrafter() if args.offline else ClaudeDrafter()
    judge = None
    if args.judge:
        from assistant.judge import Judge
        judge = Judge()
    suffix = "" if args.set == "main" else f"-{args.set}"
    config.RUNS_DIR.mkdir(exist_ok=True)

    all_runs = []
    for rep in range(1, args.repeat + 1):
        use_judge = judge if rep == 1 else None
        mode = drafter.mode + ("+judge" if use_judge else "") + suffix
        prev = previous_run(mode)
        checks_run = CHECKS + (JUDGE_CHECKS if use_judge else ())
        before = dict(drafter.usage), dict(judge.usage) if judge else None
        if args.repeat > 1:
            print(f"\n=== Repeat {rep} of {args.repeat} ===")
        rows = run_once(entries, emails_dir, book, drafter, use_judge, checks_run, args.offline)

        usage = {k: drafter.usage[k] - before[0][k] for k in drafter.usage}
        if use_judge:
            for k in usage:
                usage[k] += judge.usage[k] - before[1][k]
        totals = {c: sum(r["checks"][c] for r in rows) for c in checks_run}
        n = len(rows)
        cost = _cost(usage)
        print("\nTotals: " + "  ".join(f"{c} {totals[c]}/{n}" for c in checks_run))
        if usage["input_tokens"]:
            print(f"Tokens: {usage['input_tokens']:,} in / {usage['output_tokens']:,} out, "
                  f"about ${cost:.2f}")
        if prev and prev["n"] == n:
            delta = "  ".join(f"{c} {totals[c] - prev['totals'].get(c, 0):+d}" for c in checks_run)
            print(f"Change vs previous {mode} run ({prev['timestamp']}): {delta}")

        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        label = args.label + (f" (repeat {rep}/{args.repeat})" if args.repeat > 1 else "")
        run = {"timestamp": stamp, "mode": mode, "set": args.set, "label": label,
               "model": config.MODEL if drafter.mode == "claude" else None,
               "effort": config.EFFORT if drafter.mode == "claude" else None,
               "as_of": book.as_of.isoformat(), "n": n, "totals": totals, "usage": usage,
               "est_cost_usd": round(cost, 4), "emails": rows}
        out = config.RUNS_DIR / f"{stamp}-{mode}.json"
        out.write_text(json.dumps(run, indent=2, default=str), encoding="utf-8")
        print(f"Saved {out.relative_to(config.BASE_DIR)}")
        all_runs.append(run)

    if args.repeat > 1:
        print(f"\n=== Consistency over {args.repeat} repeats ===")
        for c in CHECKS:
            scores = [r["totals"][c] for r in all_runs]
            print(f"{c:9} {' / '.join(str(s) for s in scores)}  (of {all_runs[0]['n']})")
        same = sum(
            len({(tuple(sorted(r["emails"][i]["result"]["primary_order_ids"])),
                  r["emails"][i]["result"]["needs_person"]) for r in all_runs}) == 1
            for i in range(all_runs[0]["n"]))
        print(f"Same main orders and needs-a-person flag in every repeat: "
              f"{same}/{all_runs[0]['n']} emails")


if __name__ == "__main__":
    main()
