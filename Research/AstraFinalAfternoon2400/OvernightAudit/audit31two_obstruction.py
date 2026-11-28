#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Audit the worker's (31,2) ResidualTable.json + Obstruction.json.

Independently recomputes, with the acceptance kernels (both recurrences):
  * per-fiber saved best-forest floors and strict flags from Work/best_<h>.json;
  * base10 = floor10(X*D), needed_gain10 = 2400-base10, gap10;
  * obstruction root caps: v = v_root(D), permitted tail exponent from
    head=256 candidate span, node_cap_extra10 = (tail-v)*(digits(z)-1),
    root_capsum10 = base10 + sum extras;
  * witness entry structure/name checks and the missing h=192 entry.
No worker code is imported.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
W = HERE.parents[0] / "Overnight31Two"
sys.path.insert(0, str(HERE))
import audit7x34_lib as L  # noqa: E402

RESIDUAL = [4, 6, 130, 150, 172, 178, 192, 222, 240, 250, 280, 282]
BANS = (19, 7, 11)


def permitted_span(z, head, bans=BANS):
    out = []
    f = 2
    while len(out) < head:
        if all(((f + 1) % b if z % b == 1 else pow(z, f + 1, b) != 1)
               for b in bans):
            out.append(f)
        f += 2
    return out, f


def main():
    ok = 0
    fail = []

    def ck(cond, msg):
        nonlocal ok
        if cond:
            ok += 1
        else:
            fail.append(msg)
            print("  FAIL:", msg)

    tab = json.loads((W / "ResidualTable.json").read_text())
    obs = json.loads((W / "Obstruction.json").read_text())
    print("== ResidualTable.json ==")
    ck(set(tab) == {str(h) for h in RESIDUAL if h != 192},
       "table covers the 11 attempted residuals (h=192 missing)")
    for h in RESIDUAL:
        rows = ((31, 2), (331, h))
        live, X, D, n = L.exact_state(rows, BANS)
        ck(live, "h=%d exact state legal" % h)
        base = L.floor10(X * D)
        if str(h) not in tab:
            print("  [WARN] h=%d absent from ResidualTable" % h)
            continue
        row = tab[str(h)]
        ck(row["base10"] == base, "h=%d base10 matches" % h)
        ck(row["needed_gain10"] == max(0, 2400 - base),
           "h=%d needed_gain10 honest" % h)
        fp = W / "Work" / row["file"]
        ck(fp.exists(), "h=%d saved best file exists" % h)
        if not fp.exists():
            continue
        d = json.loads(fp.read_text())
        roots = d["roots"]
        owners = [tuple(x) for x in d["owners"]]
        head = d["head"]
        ck(row["roots"] == roots and row["head"] == head
           and row["owners"] == len(owners), "h=%d metadata matches file" % h)
        s = L.State(rows)
        try:
            a = L.Forest(s, roots, owners, head).lower()
            b = L.exact_absence_bound(rows, roots, owners, head, BANS)
        except Exception as exc:
            ck(False, "h=%d recurrence exception %r" % (h, exc))
            continue
        ck(row["forest_floor10"] == L.floor10(a),
           "h=%d Forest floor matches (%s vs %s)"
           % (h, row["forest_floor10"], L.floor10(a)))
        ck(row["exact_leaf_floor10"] == L.floor10(b),
           "h=%d absence/exact floor matches" % h)
        ck(row["both_strict"] == (a > L.B and b > L.B),
           "h=%d strict flag honest (both_strict=%s)" % (h, row["both_strict"]))
        ck(row["gap10"] == 2400 - L.floor10(min(a, b)),
           "h=%d gap10 honest" % h)
        print("  h=%d: claimed %s/%s strict=%s gap=%s; mine %s/%s strict=%s gap=%d"
              % (h, row["forest_floor10"], row["exact_leaf_floor10"],
                 row["both_strict"], row["gap10"], L.floor10(a), L.floor10(b),
                 min(a, b) > L.B, 2400 - L.floor10(min(a, b))))

    print("\n== Obstruction.json ==")
    ck(set(obs) == set(tab), "obstruction covers the same 11 firsts")
    for h in RESIDUAL:
        rows = ((31, 2), (331, h))
        live, X, D, n = L.exact_state(rows, BANS)
        base = L.floor10(X * D)
        if str(h) not in obs:
            print("  [WARN] h=%d absent from Obstruction" % h)
            continue
        o = obs[str(h)]
        ck(o["base10"] == base, "h=%d obstruction base10" % h)
        ck(o["needed_gain10"] == max(0, 2400 - base),
           "h=%d obstruction needed_gain10" % h)
        ck(o["head"] == 256 or o["head"] == 128, "h=%d head valid" % h)
        capsum = base
        for r in o["roots"]:
            z = int(r["prime"])
            v = L.vp(D, z)
            ck(v == r["v"] and v > 0,
               "h=%d root %s divides D with v=%d" % (h, z, v))
            span, ftail = permitted_span(z, o["head"])
            ck(r["tail_exponent"] == ftail,
               "h=%d root %s tail exponent exact" % (h, z))
            ck(r["digits"] == len(str(z)), "h=%d root %s digits" % (h, z))
            extra = (ftail - v) * (len(str(z)) - 1)
            ck(r["node_cap_extra10"] == extra,
               "h=%d root %s cap extra digits exact" % (h, z))
            capsum += extra
        ck(o["root_capsum10"] == capsum, "h=%d root_capsum10 exact" % h)
        print("  h=%d: base10=%d capsum10=%d needed=%d witness=%d"
              % (h, base, capsum, o["needed_gain10"], len(o["witness"])))
        ck(isinstance(o["witness"], list) and len(o["witness"]) > 0,
           "h=%d witness path present" % h)
        for w in o["witness"]:
            ck(isinstance(w.get("z"), str) and int(w["z"]) >= 3,
               "h=%d witness node valid" % h)
            ck(isinstance(w.get("f"), int) and w["f"] >= 1,
               "h=%d witness exponent valid" % h)
            ck(w.get("C_prime") in (None, True, False),
               "h=%d witness primality flag type" % h)
        # witness z strings are truncated to <=40 chars -> C cannot be recomputed
        truncated = [w for w in o["witness"]
                     if len(w["z"]) >= 40 and w["C_prime"] is not None]
        if truncated:
            print("  [WARN] h=%d: %d witness C values are sympy-discovery "
                  "flags on truncated z, not reproducible acceptance evidence"
                  % (h, len(truncated)))

    print("\n" + "=" * 72)
    if fail:
        print("OBSTRUCTION/TABLE AUDIT: FAIL (%d passed, %d failed)"
              % (ok, len(fail)))
        for m in fail:
            print(" -", m)
        return 1
    print("OBSTRUCTION/TABLE AUDIT: PASS (%d checks)" % ok)
    print("  No residual fiber is strict in the worker's saved forests;")
    print("  the residual table is honest, and the obstruction map is")
    print("  arithmetically exact for the root caps it states.  Partial-key")
    print("  status: residual remains {4,6,130,150,172,178,192,222,240,250,")
    print("  280,282}; NO full-key/shard closure is supported.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
