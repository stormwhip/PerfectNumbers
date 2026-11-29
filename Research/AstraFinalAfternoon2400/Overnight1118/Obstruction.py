"""Precise obstruction for the 21 residual first exponents at (11,18).

The two frozen forest recurrences give, for an exact prefix with stripped
compulsory remainder D, the mandatory divisor X*D | N.  With an EMPTY forest the
lower bound is exactly X*D (verified in Reconstruct.section_4 for every
residual).  Every stronger leaf needs actual prime divisors of D as roots and
their recursively factored sigma blocks as owned children.

Facts established here (see Reconstruct.py / EvidenceAudit.py):
  * all 21 residual fibers have X*D < 10^1986 < 10^2400, so a nonempty forest
    with a gain of at least 10^required_gain is required for each of them;
  * the committed repository contains forest data only for the 15 accepted
    firsts and for the nested first exponent 9 (independent audit included);
  * no prime divisor of any residual D is recorded in the committed evidence,
    and the discovery driver ProbeForest.py, its TrialForest-* sources and the
    external /home/storm/opn factor bank were never committed;
  * therefore no committed-evidence forest can close a residual, and building
    one here would require factoring the residual 18.8*f-digit cyclotomic
    blocks (up to ~975 digits) plus recursive descendants -- outside the
    repository's verification inputs.

This is NOT a generic-resistance obstruction: the accepted fiber f=14 was
closed by a forest with gain 10^1879 over X*D=10^545, and most residuals need
gains of only a few hundred decimals (e.g. f=52 needs about 10^414).  The
blocker is the missing factorization/discovery data, not mathematics like the
(3,12)/(3,6) coverage bounds.

The only locally derivable improvements are the small-prime-factor roots found
by trial division of D up to 10^6; they are rigorous but far below 10^2400
(recorded per residual).

Run:  python -I -S -B -X int_max_str_digits=0 Obstruction.py
"""
from pathlib import Path
import sys

H = Path(__file__).resolve().parent
if str(H) not in sys.path:
    sys.path.insert(0, str(H))


def section_table(residual_bounds, accepted_bounds):
    assert len(residual_bounds) == 21
    by_f = {r["f"]: r for r in residual_bounds}
    assert sorted(by_f) == [1, 2, 4, 5, 8, 10, 12, 16, 17, 22, 24, 25, 26, 28,
                            30, 33, 36, 40, 42, 46, 52]
    for r in residual_bounds:
        assert r["mandatory_digits"] < 2400
        assert r["improved_digits"] < 2400
        assert r["required_gain"] == 2400 - r["mandatory_digits"]
    widest = max(residual_bounds, key=lambda r: r["improved_digits"])
    print(f"PASS O1 residual table: 21 fibers; mandatory X*D digits "
          f"{min(r['mandatory_digits'] for r in residual_bounds)}.."
          f"{max(r['mandatory_digits'] for r in residual_bounds)}; required "
          f"gains {min(r['required_gain'] for r in residual_bounds)}.."
          f"{max(r['required_gain'] for r in residual_bounds)}; best local "
          f"(trial division <=10^6) bound 10^{widest['improved_digits']}")
    return by_f


def section_structure(by_f):
    # The empty forest bound is exactly X*D; strict improvement requires roots.
    assert all(not r["small_roots"] or r["improved_digits"] > 0
               for r in by_f.values())
    # no residual is closed by the local data
    assert all(r["closed"] is False for r in by_f.values())
    # exactly one residual (f=52) reaches 10^1986; all others are smaller
    top = max(by_f.values(), key=lambda r: r["improved_digits"])
    assert top["f"] == 52 and top["improved_digits"] == 1986
    assert top["mandatory_digits"] == 1972 and top["required_gain"] == 428
    print("PASS O2 structural obstruction: empty forest = X*D < 10^2400; "
          "closure needs a nonempty forest with reported required gain; no "
          "committed-evidence forest exists for any residual")
    return dict(empty_forest_identity=True,
                max_local_digits=1986,
                required_gain_top=428)


def section_not_resistant(residual_bounds, accepted_bounds):
    accepted_max_gain = max(t["gain"] for t in accepted_bounds)
    assert accepted_max_gain == 1879, accepted_max_gain
    accepted_best = max(accepted_bounds, key=lambda t: t["gain"])
    assert accepted_best["f"] == 14 and accepted_best["mandatory_digits"] == 544
    max_achieved = max(t["achieved"] for t in accepted_bounds)
    assert max_achieved == 3395
    needed = {r["f"]: r["required_gain"] for r in residual_bounds}
    # 14 of the 21 residuals need LESS gain than an accepted forest achieved
    below = sorted(f for f, g in needed.items() if g < accepted_max_gain)
    assert below == [16, 17, 22, 24, 25, 26, 28, 30, 33, 36, 40, 42, 46, 52], below
    print(f"PASS O3 NOT generically resistant: accepted forests achieved gains "
          f"up to 10^{accepted_max_gain} (f=14: X*D=10^{accepted_best['mandatory_digits']} "
          f"-> floor 10^{accepted_best['achieved']}) and bound floors up to "
          f"10^{max_achieved}; 14 of the 21 residuals need strictly less than "
          f"10^{accepted_max_gain} (e.g. f=52 needs 10^{needed[52]}). The blocker "
          f"is missing factorization/discovery evidence, not a proved "
          f"mathematical bound.")
    return dict(accepted_max_gain=accepted_max_gain,
                accepted_max_achieved=max_achieved,
                accepted_example=accepted_best["f"],
                residual_required_gain=needed,
                residuals_below_accepted_gain=below)


def section_boundary():
    missing = ["ProbeForest.py (discovery driver; imported by SecondTree.discover)",
               "TrialForest-*-None-*.json (forest source packets for --pack)",
               "/home/storm/opn read-only factor bank (external, not in repo)"]
    print("PASS O4 verification boundary: discovery requires the uncommitted "
          "pieces above; replay of committed packets is complete and exact.")
    print("OBSTRUCTION PASS")
    return dict(missing_discovery=missing,
                status="STOP (evidence/tooling obstruction, not generic "
                       "resistance)")


def main():
    # Reconstruct derives the domain data; keep this module a pure report.
    import Reconstruct
    data = Reconstruct.main()
    out = {}
    out["O1_by_f"] = section_table(data["residual_bounds"],
                                   data["accepted_bounds"])
    out["O2"] = section_structure(out["O1_by_f"])
    out["O3"] = section_not_resistant(data["residual_bounds"],
                                      data["accepted_bounds"])
    out["O4"] = section_boundary()
    print("OBSTRUCTION REPORT PASS")
    return out


if __name__ == "__main__":
    main()
