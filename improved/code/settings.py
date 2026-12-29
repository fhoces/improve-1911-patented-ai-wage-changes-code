"""Every open choice of the paper, as a named switch, with its place in the paper.
Each default and its alternative are listed in out/choices.tsv."""

SETTINGS = {
    # C1, Data section and Table 3: pairs whose FIRST ASEC year is in this range ("first", default) or whose second year is ("second").
    "period_by": "first",
    "period_years": (2016, 2020),
    # C3, Data section ("labor income"): "wage_bus_farm" = INCWAGE + INCBUS + INCFARM; "wage_only" = INCWAGE.
    "income": "wage_bus_farm",
    # C6, Data section: occupation of the income year ("OCC10LY") or current job ("OCC2010").
    "occ_var": "OCC10LY",
    # C6: industry of the income year.
    "ind_var": "INDLY",
    # C6: class of worker of the income year.
    "class_var": "CLASSWLY",
    # C7, Data section: "employment" weights SOC scores by May 2018 OES employment; "unweighted" is a plain mean.
    "soc_weighting": "employment",
    # C7: standardize exposure over "individuals" of the estimation sample or over "occupations".
    "standardize_over": "individuals",
    # C8, Method section: splines of the "level" or the "log" of the initial real hourly wage; number of pieces.
    "spline_of": "level",
    "spline_pieces": 10,
    # C9: use the occupation of year t-1 ("t-1", the paper) for exposure; "t" exists only for planted-error tests.
    "exposure_year": "t-1",
    # C5: "t_minus_t1" = ln w_t - ln w_{t-1} (the paper); the reverse exists only for planted-error tests.
    "change": "t_minus_t1",
}
