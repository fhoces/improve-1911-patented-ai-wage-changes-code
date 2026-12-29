"""One command: python3 code/run_all.py <inputs folder> [<out folder>]
Reads the six input files named in inputs/SOURCES.tsv and prints the AI coefficient of Table 2, model (1)."""
import os
import sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from settings import SETTINGS
import build, estimate

FILES = {"cps": "cps_asec.csv", "webb": "webb_soc.csv", "xwalk": "occ_soc_crosswalk.csv", "oes": "oes_may2018.csv",
         "occctl": "occ_controls.csv", "indgrp": "ind_groups.csv"}


def load(folder):
    missing = [f for f in FILES.values() if not os.path.exists(os.path.join(folder, f))]
    if missing:
        sys.exit("STOP: missing input files in %s: %s (see inputs/SOURCES.tsv and IMPROVEMENT-REPORT.md, section 7, for what each holds)" % (folder, ", ".join(missing)))
    r = {k: pd.read_csv(os.path.join(folder, f), dtype={"soc": str}) for k, f in FILES.items()}
    return r


def run(folder, s=SETTINGS):
    r = load(folder)
    t = build.table(r["cps"], r["webb"], r["xwalk"], r["oes"], r["occctl"], r["indgrp"], s)
    return estimate.fit(t, s)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: python3 code/run_all.py <inputs folder> [<out folder>]")
    res = run(sys.argv[1])
    line = "AI exposure (standardized), Table 2 model (1): coef %.4f, SE %.4f, N %d, occupations %d, R2 %.3f" % (
        res["coef_ai"], res["se_ai"], res["n"], res["n_occ"], res["r2"])
    print(line)
    if len(sys.argv) > 2:
        os.makedirs(sys.argv[2], exist_ok=True)
        pd.DataFrame([res]).to_csv(os.path.join(sys.argv[2], "result.csv"), index=False)
