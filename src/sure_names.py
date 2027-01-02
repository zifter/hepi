"""I2: recounts the saved table of answers and applies the whole decision table of the plan (plans/names-of-pieces.md).

Usage: sure_names.py

It does not run the program that gave the answers: that needs records of the eBL site which we may not pass on. Here are the counts, their exact 95%
limits, the five outcomes of the plan, and what happens to the limit if some of the sure answers were judged otherwise."""

import csv

from scipy.stats import beta

from common import ROOT

TABLE = ROOT / "hypotheses/I2/data.csv"
LATER, OTHER = "named after 2023", "letters and records"


def limits(k, n):
    """Clopper and Pearson: 95% limits of a share, k of n."""
    return (float(beta.ppf(0.025, k, n - k + 1)) if k else 0.0, float(beta.ppf(0.975, k + 1, n - k)) if k < n else 1.0) if n else (0.0, 1.0)


def count(rows):
    """{name: (hits, of how many)}"""
    later = [r for r in rows if r["set"] == LATER]
    main, sure = [r for r in later if r["in_main_count"] == "1"], [r for r in later if r["sure"] == "1"]
    share = lambda R, c: (sum(r[c] == "1" for r in R), len(R))
    return {
        "first": share(main, "program_first"),
        "ebl_first": share(main, "ebl_first"),
        "sure": share(later, "sure"),
        "sure_right": share(sure, "sure_right"),
        "false_removed": share(later, "sure_when_series_removed"),
        "false_letters": share([r for r in rows if r["set"] == OTHER], "sure"),
        "false_shuffled": share(later, "sure_when_shuffled"),
    }


def outcome(n, gain_low):
    """The decision table, in the order in which the plan reads it. gain_low: the lower end of the gain over the eBL way, from verify.py."""
    if any(limits(*n[k])[0] > 0.01 for k in ("false_removed", "false_letters", "false_shuffled")):
        return "the count is void"
    first, right, (sure, of) = limits(*n["first"]), limits(*n["sure_right"]), n["sure"]
    listed = sure >= 0.1 * of and right[0] > 0.8
    if listed:
        return "fit for use" if first[0] > 0.5 and gain_low > 0 else "only the list of sure names is fit"
    return "does not work" if first[1] < 0.5 and (sure < 0.02 * of or right[1] < 0.8) else "not proven"


if __name__ == "__main__":
    import json

    with open(TABLE, encoding="utf8", newline="") as f:
        n = count(list(csv.DictReader(f)))
    for name, (k, of) in n.items():
        print(f"{name:15} {k:4} of {of:4} = {k / of:.3f} [{limits(k, of)[0]:.3f}; {limits(k, of)[1]:.3f}]")
    card = json.loads((ROOT / "hypotheses/I2/card.json").read_text(encoding="utf8"))
    print("outcome in the plan:", outcome(n, card["metrics"]["gain"]["low"]))
    k, of = n["sure_right"]
    print(f"\nif the {of} sure answers were judged otherwise:")
    for right in range(k - 3, k + 4):
        low = limits(right, of)[0]
        print(f"  {right} of {of} right: lower limit {low:.3f}, {'passes' if low > 0.8 else 'does not pass'}" + "  <- as counted" * (right == k))
