"""Tests on made-up files: python3 test/test_run.py <fake folder> <out file>
T0: the default recovers the generator's AI coefficient (within 3 clustered SE) and its exact count of eligible pairs.
T1: the employment-weighted mean of SOC scores on a hand-made case (scores 0 and 1, employment 1 and 3: 0.75).
P1 to P4: planted errors (IMPROVEMENT-REPORT.md, section 4); each must make T0 fail."""
import json
import os
import sys
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "code"))
from settings import SETTINGS
import build
import run_all

fake, outfile = sys.argv[1], sys.argv[2]
truth = json.load(open(os.path.join(fake, "truth.json")))
b, n_true = truth["true"]["ai"], truth["n_eligible_pairs"]
bx = truth["true"]["ai_x_switch"]
occ_truth = pd.read_csv(os.path.join(fake, "truth_occ_exposure.csv")).set_index("occ")
lines, ok_all = [], True


def t0(res):
    ok = (abs(res["coef_ai"] - b) < 3 * res["se_ai"] and abs(res["coef_ai_x_switch"] - bx) < 3 * res["se_ai_x_switch"]
          and res["n"] == n_true)
    return ok, "coef %.4f (truth %.4f, SE %.4f), AI x switch %.4f (truth %.4f, SE %.4f), N %d (truth %d)" % (
        res["coef_ai"], b, res["se_ai"], res["coef_ai_x_switch"], bx, res["se_ai_x_switch"], res["n"], n_true)


def t2(s):
    """Occupation exposure of the merge step against the generator's employment-weighted truth."""
    r = run_all.load(fake)
    ex = build.occ_exposure(r["webb"], r["xwalk"], r["oes"], s["soc_weighting"]).set_index("occ")
    diff = (ex[["ai", "software", "robot"]] - occ_truth.loc[ex.index, ["ai", "software", "robot"]]).abs().max().max()
    return diff < 1e-9 and len(ex) == len(occ_truth), "%d occupations, largest gap %.2e" % (len(ex), diff)


res = run_all.run(fake)
ok, txt = t0(res)
lines.append("T0 default: %s: %s" % ("passed" if ok else "FAILED", txt)); ok_all &= ok

ex = build.occ_exposure(pd.DataFrame({"soc": ["11-1", "11-2"], "ai": [0.0, 1.0], "software": [0.0, 1.0], "robot": [0.0, 1.0]}),
                        pd.DataFrame({"occ": [10, 10], "soc": ["11-1", "11-2"]}),
                        pd.DataFrame({"soc": ["11-1", "11-2"], "tot_emp": [1.0, 3.0]}), "employment")
ok = abs(ex["ai"].iloc[0] - 0.75) < 1e-12
ok2, txt2 = t2(SETTINGS)
lines.append("T2 occupation exposure against the generator: %s: %s" % ("passed" if ok2 else "FAILED", txt2)); ok_all &= ok2
lines.append("T1 weighted mean: %s: %.4f against 0.7500" % ("passed" if ok else "FAILED", ex["ai"].iloc[0])); ok_all &= ok

planted = {"P1 exposure merged on the occupation of year t": {"exposure_year": "t"},
           "P2 unweighted mean of SOC scores": {"soc_weighting": "unweighted"},
           "P3 period by the second year": {"period_by": "second", "period_years": (2016, 2021)},
           "P4 wage change reversed": {"change": "t1_minus_t"}}
for name, change in planted.items():
    s = dict(SETTINGS); s.update(change)
    ok, txt = t0(run_all.run(fake, s))
    ok2, txt2 = t2(s)
    caught = not (ok and ok2)
    lines.append("%s: %s (T0 %s, T2 %s): %s; %s" % (name, "caught" if caught else "NOT CAUGHT", "passes" if ok else "fails",
                                                   "passes" if ok2 else "fails", txt, txt2))
    ok_all &= caught
lines.append("ALL TESTS PASSED" if ok_all else "SOME TESTS FAILED")
open(outfile, "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
