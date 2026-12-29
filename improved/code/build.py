"""From the IPUMS-CPS ASEC extract and the occupation files to the estimation table of equation (1)."""
import numpy as np
import pandas as pd

NIU_INC = 99999999


def occ_exposure(webb, xwalk, oes, weighting):
    """Webb SOC scores averaged within each ASEC occupation (Data section: weights = BLS May 2018 employment)."""
    m = xwalk.merge(webb, on="soc", how="inner")
    if weighting == "employment":
        m = m.merge(oes, on="soc", how="inner")
        w = m["tot_emp"].astype(float)
    else:
        w = pd.Series(1.0, index=m.index)
    out = {}
    for c in ["ai", "software", "robot"]:
        m["_w"] = w * m[c]
        g = m.assign(_wt=w).groupby("occ")
        out[c] = g["_w"].sum() / g["_wt"].sum()
    occsoc2 = m.groupby("occ")["soc"].first().str[:2]
    df = pd.DataFrame(out)
    df["occ2"] = occsoc2
    return df.reset_index()


def person_year(cps, s):
    d = cps[(cps["ASECFLAG"] == 1) & (cps["CPSIDP"] != 0)].copy()
    inc = d["INCWAGE"].where(d["INCWAGE"] != NIU_INC)
    if s["income"] == "wage_bus_farm":
        for c in ["INCBUS", "INCFARM"]:
            inc = inc + d[c].where(d[c] != NIU_INC)
    hours = d["UHRSWORKLY"].where(d["UHRSWORKLY"] < 999) * d["WKSWORK1"]
    wage = inc * d["CPI99"] / hours
    d["wage"] = wage.where((inc > 0) & (hours > 0))
    d["occ"] = d[s["occ_var"]].where(d[s["occ_var"]] > 0)
    d["ind"] = d[s["ind_var"]].where(d[s["ind_var"]] > 0)
    cls = d[s["class_var"]]
    d["se_uninc"] = (cls == 13).astype(int)
    d["se_inc"] = (cls == 14).astype(int)
    return d


def pairs(d, s):
    a = d.add_suffix("_0").rename(columns={"CPSIDP_0": "CPSIDP"})
    b = d.add_suffix("_1").rename(columns={"CPSIDP_1": "CPSIDP"})
    a["YEAR_next"] = a["YEAR_0"] + 1
    p = a.merge(b, left_on=["CPSIDP", "YEAR_next"], right_on=["CPSIDP", "YEAR_1"], how="inner")
    lo, hi = s["period_years"]
    yr = p["YEAR_0"] if s["period_by"] == "first" else p["YEAR_1"]
    return p[(yr >= lo) & (yr <= hi)].copy()


def table(cps, webb, xwalk, oes, occctl, indgrp, s):
    d = person_year(cps, s)
    # share of women by occupation, from the microdata (Method section), pooled over the extract
    fem = d.dropna(subset=["occ"]).groupby("occ")["SEX"].apply(lambda x: (x == 2).mean()).rename("fem_share")
    p = pairs(d, s)
    p = p[(p["wage_0"] > 0) & (p["wage_1"] > 0)]
    if s["change"] == "t_minus_t1":
        p["dlw"] = np.log(p["wage_1"]) - np.log(p["wage_0"])
    else:
        p["dlw"] = np.log(p["wage_0"]) - np.log(p["wage_1"])
    p["switch"] = (p["occ_0"] != p["occ_1"]).astype(int)
    ex = occ_exposure(webb, xwalk, oes, s["soc_weighting"])
    key = "occ_0" if s["exposure_year"] == "t-1" else "occ_1"
    p = p.merge(ex, left_on=key, right_on="occ", how="inner", suffixes=("", "_x"))
    # occupation-level controls and 2-digit group always of t-1 (paper)
    p = p.drop(columns=["occ2"]).merge(ex[["occ", "occ2"]].rename(columns={"occ": "occ_0"}), on="occ_0", how="left")
    p = p.merge(occctl.rename(columns={"occ": "occ_0"}), on="occ_0", how="left")
    p = p.merge(fem.rename_axis("occ_0").reset_index(), on="occ_0", how="left")
    p = p.merge(indgrp.rename(columns={"ind": "ind_0", "group": "indgrp"}), on="ind_0", how="left")
    t = pd.DataFrame({
        "dlw": p["dlw"], "switch": p["switch"], "ai": p["ai"], "software": p["software"], "robot": p["robot"],
        "wage0": p["wage_0"], "se_uninc": p["se_uninc_0"], "se_inc": p["se_inc_0"],
        "male": (p["SEX_1"] == 1).astype(int), "age": p["AGE_1"], "married": p["MARST_1"].isin([1, 2]).astype(int),
        "nchild": p["NCHILD_1"], "race": p["RACE_1"], "educ": p["EDUC_1"], "metro": p["METRO_1"], "region": p["REGION_1"],
        "year": p["YEAR_1"], "indgrp": p["indgrp"], "occ2": p["occ2"], "occ": p["occ_0"],
        "mean_wage": p["mean_wage"], "fem_share": p["fem_share"], "selfemp_rate": p["selfemp_rate"],
        "educ_entry": p["educ_entry"], "offshore": p["offshore"], "rti_cog": p["rti_cog"], "rti_man": p["rti_man"],
    })
    return t
