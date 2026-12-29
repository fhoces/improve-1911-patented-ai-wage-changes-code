"""Equation (1): OLS with errors clustered by occupation (Table 2, model 1)."""
import numpy as np
import pandas as pd
import statsmodels.api as sm

TECH = ["ai", "software", "robot"]


def splines(x, pieces):
    """Piecewise-linear spline terms with knots at quantiles (as Stata mkspline ..., pctile)."""
    knots = np.quantile(x, np.arange(1, pieces) / pieces)
    cols = {}
    for k in range(pieces):
        hi = knots[k] if k < pieces - 1 else np.inf
        if k == 0:
            v = np.minimum(x, hi)
        else:
            v = np.clip(x, knots[k - 1], hi) - knots[k - 1]
        cols[f"sp{k+1}"] = v
    return pd.DataFrame(cols, index=x.index)


def design(t, s):
    t = t.dropna().copy()
    for c in TECH:
        if s["standardize_over"] == "individuals":
            t[c] = (t[c] - t[c].mean()) / t[c].std()
        else:
            occ = t.groupby("occ")[c].first()
            t[c] = (t[c] - occ.mean()) / occ.std()
    X = pd.DataFrame(index=t.index)
    X["switch"] = t["switch"]
    for c in TECH:
        X[c] = t[c]
        X[c + "_x_switch"] = t[c] * t["switch"]
    w0 = t["wage0"] if s["spline_of"] == "level" else np.log(t["wage0"])
    X = X.join(splines(w0, s["spline_pieces"]))
    X["se_uninc"] = t["se_uninc"]; X["se_inc"] = t["se_inc"]
    X["male"] = t["male"]; X["age"] = t["age"]; X["age2"] = t["age"] ** 2
    X["married"] = t["married"]; X["nchild"] = t["nchild"]
    race = np.select([t["race"] == 100, t["race"] == 200, t["race"] == 651], ["white", "black", "asian"], "other")
    for r in ["black", "asian", "other"]:
        X[r] = (race == r).astype(int)
    ed = np.select([t["educ"] < 73, t["educ"] < 81, t["educ"] < 111], ["lths", "hs", "somecol"], "college")
    for e in ["hs", "somecol", "college"]:
        X[e] = (ed == e).astype(int)
    X["metro"] = t["metro"].isin([2, 3, 4]).astype(int)
    for c in ["mean_wage", "fem_share", "selfemp_rate", "offshore", "rti_cog", "rti_man"]:
        X[c] = t[c]
    for name, col in [("reg", "region"), ("yr", "year"), ("ind", "indgrp"), ("o2", "occ2"), ("edent", "educ_entry")]:
        X = X.join(pd.get_dummies(t[col].astype(str), prefix=name, drop_first=True, dtype=float))
    X = sm.add_constant(X.astype(float), has_constant="add")
    return t["dlw"], X, t["occ"]


def fit(t, s):
    y, X, groups = design(t, s)
    res = sm.OLS(y, X).fit(cov_type="cluster", cov_kwds={"groups": groups.astype(int).values})
    return {"coef_ai": res.params["ai"], "se_ai": res.bse["ai"], "n": int(res.nobs), "r2": res.rsquared,
            "coef_ai_x_switch": res.params["ai_x_switch"], "se_ai_x_switch": res.bse["ai_x_switch"],
            "coef_software": res.params["software"], "coef_robot": res.params["robot"], "n_occ": groups.nunique()}
