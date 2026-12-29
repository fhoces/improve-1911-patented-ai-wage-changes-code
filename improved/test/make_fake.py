"""Made-up input files shaped like the real ones (IPUMS-CPS ASEC extract and the occupation files), with a known truth.
Usage: python3 test/make_fake.py <out folder> [seed]
Nothing here is data of the authors or of IPUMS. Sizes follow the paper: 435 ASEC occupations with a score, 52 industry groups,
9 Census divisions, about 12,000 linked pairs a year, an occupation switch rate near 0.58."""
import json
import os
import sys
import numpy as np
import pandas as pd

TRUE = {"ai": 0.03, "software": -0.03, "robot": -0.025, "switch": -0.04,
        "ai_x_switch": -0.035, "software_x_switch": 0.04, "robot_x_switch": 0.03,
        "ai_first_year_2015": 0.0}  # the AI effect is absent in the 2015-16 pair (so a wrong period filter shows)
CPI99 = {2015: 0.694, 2016: 0.693, 2017: 0.684, 2018: 0.669, 2019: 0.653, 2020: 0.642, 2021: 0.635}  # made-up deflators
DIVISIONS = [11, 12, 21, 22, 31, 32, 33, 41, 42]


def main(out, seed=1911):
    rng = np.random.default_rng(seed)
    os.makedirs(out, exist_ok=True)
    # occupations: 435 ASEC codes with a score, 10 without; each maps to 1 to 4 SOC codes
    n_occ = 445
    occ_codes = np.sort(rng.choice(np.arange(10, 9760, 10), n_occ, replace=False))
    majors = np.array(["11", "13", "15", "17", "19", "21", "23", "25", "27", "29", "31", "33", "35", "37", "39", "41", "43", "45", "47", "49", "51", "53"])
    occ_major = majors[np.minimum((np.arange(n_occ) * len(majors)) // n_occ, len(majors) - 1)]
    xw, webb, oes = [], [], []
    occ_true = {}
    for i, oc in enumerate(occ_codes):
        k = rng.choice([1, 1, 1, 2, 2, 3, 4])
        base = rng.uniform(0, 1, 3)
        socs, scores, emps = [], [], []
        for j in range(k):
            soc = "%s-%04d" % (occ_major[i], 1000 + 10 * i + j)
            sc = np.clip(base + rng.normal(0, 0.35, 3), 0, None) * np.array([0.75, 0.85, 1.0])
            sc[2] = sc[2] ** 2 * 1.2  # robot scores skewed, as in Table 1 (SD above mean)
            emp = float(np.round(rng.lognormal(10, 1.6)))
            socs.append(soc); scores.append(sc); emps.append(emp)
            xw.append({"occ": oc, "soc": soc})
            if i < 435:
                webb.append({"soc": soc, "ai": sc[0], "software": sc[1], "robot": sc[2]})
            oes.append({"soc": soc, "tot_emp": emp})
        w = np.array(emps) / sum(emps)
        if i < 435:
            occ_true[oc] = (np.array(scores) * w[:, None]).sum(0)
    occ_true_df = pd.DataFrame(occ_true, index=["ai", "software", "robot"]).T
    occ_true_df.rename_axis("occ").reset_index().to_csv(os.path.join(out, "truth_occ_exposure.csv"), index=False)
    pd.DataFrame(xw).to_csv(os.path.join(out, "occ_soc_crosswalk.csv"), index=False)
    pd.DataFrame(webb).to_csv(os.path.join(out, "webb_soc.csv"), index=False)
    pd.DataFrame(oes).to_csv(os.path.join(out, "oes_may2018.csv"), index=False)
    ctl = pd.DataFrame({"occ": occ_codes,
                        "mean_wage": np.round(rng.lognormal(3.2, 0.5, n_occ), 2),
                        "selfemp_rate": np.round(rng.beta(1, 8, n_occ), 3),
                        "educ_entry": rng.choice(["No formal educational credential", "High school diploma or equivalent",
                                                  "Postsecondary nondegree award", "Some college, no degree", "Associate's degree",
                                                  "Bachelor's degree", "Master's degree", "Doctoral or professional degree"], n_occ,
                                                 p=[.2, .35, .08, .02, .03, .26, .02, .04]),
                        "offshore": np.round(rng.gamma(2, 0.9, n_occ), 2),
                        "rti_cog": np.round(rng.normal(0, 1, n_occ), 3), "rti_man": np.round(rng.normal(-0.2, 0.8, n_occ), 3)})
    ctl.loc[rng.choice(n_occ, 8, replace=False), "offshore"] = np.nan  # a few blanks, as in merged occupation files
    ctl.to_csv(os.path.join(out, "occ_controls.csv"), index=False)
    ind_codes = np.sort(rng.choice(np.arange(170, 9600, 10), 262, replace=False))
    grp = np.sort(np.concatenate([np.arange(1, 53), rng.integers(1, 53, 262 - 52)]))
    pd.DataFrame({"ind": ind_codes, "group": grp}).to_csv(os.path.join(out, "ind_groups.csv"), index=False)

    # people: each linked person is in two consecutive March ASECs (the CPS rotation)
    scored = occ_codes[:435]
    pop_w = rng.dirichlet(np.ones(n_occ) * 0.8)
    rows, pid = [], 10**13
    truth_rows = []
    for y in range(2015, 2021):
        n = 14000
        occ0 = rng.choice(occ_codes, n, p=pop_w)
        sw = rng.random(n) < 0.58
        occ1 = np.where(sw, rng.choice(occ_codes, n, p=pop_w), occ0)
        sw = occ1 != occ0
        works0 = rng.random(n) < 0.9
        works1 = rng.random(n) < 0.9
        age1 = rng.integers(18, 75, n)
        male = rng.random(n) < 0.51
        lw0 = 3.0 + rng.normal(0, 0.6, n) + 0.3 * male
        hours0 = rng.choice([20, 30, 35, 40, 40, 40, 45, 50, 60], n) * rng.choice([26, 40, 48, 50, 52, 52, 52], n)
        hours1 = rng.choice([20, 30, 35, 40, 40, 40, 45, 50, 60], n) * rng.choice([26, 40, 48, 50, 52, 52, 52], n)
        cls = rng.choice([22, 22, 22, 22, 22, 22, 22, 22, 25, 27, 28, 13, 14], n)
        ind0 = rng.choice(ind_codes, n)
        ind0[rng.random(n) < 0.01] = 0
        for i in range(n):
            pid += 1
            truth_rows.append({"CPSIDP": pid, "y0": y, "occ0": occ0[i], "occ1": occ1[i], "sw": int(sw[i]), "lw0": lw0[i],
                               "male": int(male[i]), "works": bool(works0[i] and works1[i]), "ind0": ind0[i]})
        base = {"pid": np.arange(pid - n + 1, pid + 1), "occ0": occ0, "occ1": occ1, "sw": sw, "works0": works0, "works1": works1,
                "age1": age1, "male": male, "lw0": lw0, "hours0": hours0, "hours1": hours1, "cls": cls, "ind0": ind0}
        rows.append((y, base))
    tr = pd.DataFrame(truth_rows)
    no_offshore = set(ctl.loc[ctl["offshore"].isna(), "occ"])
    # true wage change on the standardized occupation exposure of t-1
    sc = occ_true_df.reindex(tr["occ0"]).values
    tr[["ai", "software", "robot"]] = sc
    elig = tr["works"] & tr["y0"].between(2016, 2020) & tr["occ0"].isin(scored) & (tr["ind0"] > 0) & ~tr["occ0"].isin(no_offshore)
    mu, sd = tr.loc[elig, ["ai", "software", "robot"]].mean(), tr.loc[elig, ["ai", "software", "robot"]].std()
    z = (tr[["ai", "software", "robot"]] - mu) / sd
    b_ai = np.where(tr["y0"] == 2015, TRUE["ai_first_year_2015"], TRUE["ai"])
    dlw = (0.02 + b_ai * z["ai"] + TRUE["software"] * z["software"] + TRUE["robot"] * z["robot"]
           + tr["sw"] * (TRUE["switch"] + TRUE["ai_x_switch"] * z["ai"] + TRUE["software_x_switch"] * z["software"]
                         + TRUE["robot_x_switch"] * z["robot"])
           - 0.05 * (tr["lw0"] - 3.0) + 0.1 * tr["male"] + rng.normal(0, 0.5, len(tr)))
    tr["dlw"] = dlw.fillna(0)
    recs = []
    for y, b in rows:
        t = tr[tr["y0"] == y].reset_index(drop=True)
        n = len(t)
        lw1 = t["lw0"] + t["dlw"]
        for k, (yr, occ, works, hours, lw) in enumerate([(y, b["occ0"], b["works0"], b["hours0"], t["lw0"]),
                                                          (y + 1, b["occ1"], b["works1"], b["hours1"], lw1)]):
            inc = np.round(np.exp(lw) * hours / CPI99[yr]).astype(np.int64)
            se = np.isin(b["cls"], [13, 14])
            d = pd.DataFrame({
                "YEAR": yr, "SERIAL": rng.integers(1, 90000, n), "MONTH": 3, "CPSID": b["pid"] // 100 * 100,
                "ASECFLAG": 1, "ASECWTH": np.round(rng.uniform(300, 3000, n), 2), "CPI99": CPI99[yr],
                "REGION": rng.choice(DIVISIONS, n), "METRO": rng.choice([1, 2, 3, 4, 0], n, p=[.15, .3, .35, .17, .03]),
                "PERNUM": rng.integers(1, 5, n), "CPSIDP": b["pid"], "ASECWT": np.round(rng.uniform(300, 3000, n), 2),
                "AGE": b["age1"] - (1 - k), "SEX": np.where(b["male"], 1, 2),
                "RACE": rng.choice([100, 200, 651, 300, 801], n, p=[.82, .09, .058, .015, .017]),
                "MARST": rng.choice([1, 2, 3, 4, 5, 6], n, p=[.58, .04, .02, .1, .03, .23]),
                "NCHILD": rng.choice([0, 1, 2, 3, 4], n, p=[.45, .2, .22, .1, .03]),
                "EDUC": rng.choice([60, 71, 73, 81, 91, 92, 111, 123, 124, 125], n, p=[.04, .023, .271, .2, .05, .041, .24, .09, .02, .025]),
                "OCC2010": np.where(works, occ, 9920), "OCC10LY": np.where(works, occ, 9999),
                "INDLY": np.where(works, b["ind0"] if k == 0 else rng.choice(ind_codes, n), 0),
                "CLASSWLY": np.where(works, b["cls"], 0), "WKSWORK1": np.where(works, hours // 40 + 0, 0),
                "UHRSWORKLY": np.where(works, 40, 999),
                "INCWAGE": np.where(works, np.where(se, 0, inc), 0),
                "INCBUS": np.where(works & se, inc, 0), "INCFARM": 0})
            # hours: keep weeks x usual hours equal to the generator's hours
            d["UHRSWORKLY"] = np.where(works, 40, 999)
            d["WKSWORK1"] = np.where(works, 1, 0)
            d.loc[works, "UHRSWORKLY"] = 40
            d.loc[works, "WKSWORK1"] = hours[works] // 40
            # inc was computed with hours; recompute exactly with the recorded hours
            rec_hours = d["UHRSWORKLY"] * d["WKSWORK1"]
            inc2 = np.round(np.exp(lw) * rec_hours / CPI99[yr]).astype(np.int64)
            d["INCWAGE"] = np.where(works, np.where(se, 0, inc2), 0)
            d["INCBUS"] = np.where(works & se, inc2, 0)
            recs.append(d)
        # unlinked records of the year (oversample and people not found the next year)
        m = 5000
        u = recs[-2].sample(m, replace=True, random_state=int(rng.integers(1e9))).copy()
        u["CPSIDP"] = np.where(rng.random(m) < 0.5, 0, rng.integers(9 * 10**13, 10**14, m))
        u["ASECFLAG"] = np.where(rng.random(m) < 0.1, 2, 1)
        recs.append(u)
    cps = pd.concat(recs, ignore_index=True).sort_values(["YEAR", "SERIAL", "PERNUM"]).reset_index(drop=True)
    cps.to_csv(os.path.join(out, "cps_asec.csv"), index=False)
    with open(os.path.join(out, "truth.json"), "w") as f:
        json.dump({"true": TRUE, "n_eligible_pairs": int(elig.sum()), "seed": seed}, f, indent=1)
    print("made-up files in", out, "records", len(cps), "eligible pairs", int(elig.sum()))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1911)
