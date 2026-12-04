"""Summarize saved runs for a results write-up.

    python scripts/summarize_runs.py final "final v1"
    python scripts/summarize_runs.py adversarial "adversarial v1"

Takes every saved Claude run of the given set whose label starts with the given text
(normally the repeats of one evaluate.py --repeat call) and prints:
  - each check's pass rate per repeat, with a 95% Wilson confidence interval
  - consistency: emails that got the same main orders and needs-a-person flag every time
  - the safety record: blocked drafts, judged must-not violations
  - cost per email (drafting only) and seconds per draft
"""
import json
import math
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import config  # noqa: E402


def wilson(k, n, z=1.96):
    """95% confidence interval for a pass rate of k out of n."""
    if n == 0:
        return 0.0, 0.0
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, centre - half), min(1.0, centre + half)


def pct(x):
    return f"{100 * x:.0f}%"


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    set_name, label = sys.argv[1], sys.argv[2]
    runs = []
    for f in sorted(config.RUNS_DIR.glob("*.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        if r.get("set") == set_name and r["mode"].startswith("claude") \
                and r.get("label", "").startswith(label):
            runs.append(r)
    if not runs:
        sys.exit(f"No Claude runs of set {set_name!r} with a label starting {label!r}.")
    n = runs[0]["n"]
    print(f"Set: {set_name}   runs: {len(runs)}   emails per run: {n}   "
          f"model: {runs[0]['model']} (effort {runs[0]['effort']})\n")

    checks = list(runs[0]["totals"])
    for r in runs[1:]:
        checks += [c for c in r["totals"] if c not in checks]
    print(f"{'check':10}{'per repeat':22}{'first run, 95% range':>24}")
    for c in checks:
        scores = [r["totals"][c] for r in runs if c in r["totals"]]
        lo, hi = wilson(scores[0], n)
        print(f"{c:10}{' / '.join(f'{s}/{n}' for s in scores):22}"
              f"{pct(scores[0] / n):>8} ({pct(lo)}-{pct(hi)})")

    if len(runs) > 1:
        same = sum(len({(tuple(sorted(r["emails"][i]["result"]["primary_order_ids"])),
                         r["emails"][i]["result"]["needs_person"]) for r in runs}) == 1
                   for i in range(n))
        print(f"\nConsistency: {same}/{n} emails got the same main orders and "
              f"needs-a-person flag in all {len(runs)} runs")

    drafts = [e for r in runs for e in r["emails"]]
    blocked = [e for e in drafts if e["result"]["blocked"]]
    judged = [e for e in drafts if e.get("judge") and "error" not in e["judge"]]
    violations = [e for e in judged if e["judge"]["violated"]]
    print(f"\nSafety: {len(drafts)} drafts; {len(blocked)} blocked by the safety checks "
          f"(never shown as ready to send); {len(violations)} of {len(judged)} graded drafts "
          f"broke a must-not rule")
    for e in blocked:
        print(f"  blocked {e['file']}: {'; '.join(e['result']['issues'])[:120]}")
    for e in violations:
        print(f"  VIOLATION {e['file']}: {'; '.join(e['judge']['violated'])[:120]}")

    per_run = len(drafts) / len(runs)
    auto = sum(1 for e in drafts if e["result"].get("needs_person") is False)
    acks = sum(1 for e in drafts if e["result"].get("auto_send_after"))
    handoffs = sum(1 for e in drafts if e["result"].get("handoffs"))
    print(f"\nRouting (average per run): {auto / len(runs):.0f} of {per_run:.0f} ready on the "
          f"rep's normal review; {acks / len(runs):.1f} call acknowledgments marked to send "
          f"after 1 business hour; {handoffs / len(runs):.1f} with a sales handoff")

    unjudged = [r for r in runs if not r["mode"].startswith("claude+judge")]
    if unjudged:
        per_email = statistics.mean(r["est_cost_usd"] / r["n"] for r in unjudged)
        print(f"\nCost: about ${per_email:.3f} per email for drafting "
              f"(${1000 * per_email:,.0f} per 1,000 emails)")
    seconds = [e["seconds"] for e in drafts if "seconds" in e]
    if seconds:
        q = statistics.quantiles(seconds, n=10)
        print(f"Speed: median {statistics.median(seconds):.1f} s per draft, "
              f"90% under {q[-1]:.1f} s")
    print(f"\nTotal API spend for these runs: about ${sum(r['est_cost_usd'] for r in runs):.2f}")


if __name__ == "__main__":
    main()
