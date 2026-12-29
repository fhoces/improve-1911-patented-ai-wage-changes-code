# Improvement report: patented AI, software and robot exposure and US wage changes

| | |
|---|---|
| Study | How Are Patented AI, Software and Robot Technologies Related to Wage Changes in the United States? |
| Authors | Frank M. Fossen, Daniel Samaan and Alina Sorgner, 2022 |
| Version used | Frontiers in Artificial Intelligence 5:869282 (2022), https://doi.org/10.3389/frai.2022.869282 |
| Census score before | 3 of 7: method described with no materials; the sources are public, the authors published nothing |
| Census score after | 4 of 7: code written from the paper, tested on made-up survey files; mark "our code, never run on the authors' data" |
| Date | 28 December 2026 |
| Done by | Claude Opus 5.5, under the census project's improvement protocol |
| Cost | 4.14 dollars at API list prices: 1.88 for the searches, the code and its checks and 2.26 for the second check and this repository |

## 1. Summary
The authors published no code and no data. This improvement adds Python code, written from the paper, for the whole chain from a linked March CPS extract and occupation-level exposure scores to the coefficient of exposure to AI in Table 2, model (1). The code was tested only on made-up files, because the linked survey extract needs a sign-in and two other inputs could not be fetched by script, so the main number was not computed.

## 2. What the authors published
The article only. Its data statement says that publicly available datasets were analyzed and names IPUMS-CPS and the web page of Michael Webb. Searched on 28 December 2026: GitHub repositories (two queries, no result), DataCite (no candidate), Zenodo (no result), openICPSR (server error). The census intake of 12 December 2026 had searched the publisher's page, an author's page, Zenodo, Harvard Dataverse, OSF, Hugging Face and the web, with no result.

## 3. What was improved
Folder `code/`. `build.py` links each person's two March ASEC records by the IPUMS person identifier, computes the real hourly wage of each income year from labor income and hours, takes the log change, flags an occupation switch, and merges the three exposure scores of Webb (2020) to the occupation of the first year. Where an ASEC occupation covers several SOC codes, the scores are averaged with employment weights, as the paper says (Data section). `estimate.py` standardizes the scores, builds the controls of equation (1) (switch interactions, 10 wage splines, self-employment, demographic, region, year, industry and 2-digit occupation dummies, occupation-level controls) and runs OLS with standard errors clustered by occupation. `settings.py` holds every choice the paper leaves open, each as a named switch. `run_all.py` runs the chain with one command.

Folder `test/`. `make_fake.py` writes made-up files with the columns, codes and blanks of an IPUMS-CPS extract and of the occupation files, with 435 scored occupations, 52 industry groups and about 11,000 linked pairs a year, and a known true effect. `test_run.py` runs the tests.

## 4. How it was checked
- On made-up files, the code recovers the generator's AI coefficient (0.0322 against a true 0.0300, standard error 0.0037), the switch interaction (-0.0325 against -0.0350) and the exact number of eligible pairs (54,819). Passed.
- The occupation exposure of the merge step equals the generator's employment-weighted values (largest gap below 1e-15), and a hand-made two-code case gives 0.75. Passed.
- Four planted errors were caught: exposure merged on the second year's occupation (caught by the count of pairs; the main coefficient barely moves, since it rests on people who keep their occupation), an unweighted mean of SOC scores (caught by the merge test), the period taken by the second year (caught by the count of pairs), and the wage change reversed.
- A run from a clean copy gave identical results.
- Second check, by a separate agent that had not built the code: it wrote its own version of the chain from the paper and the list of choices fixed before any run, before reading this code, and ran it on the same made-up files. Both give 0.0322 (standard error 0.0037) and 54,819 pairs; the coefficients agree to twelve decimals.
- Checks that fell short. The made-up files give the current job and the longest job of the income year the same code for every worker, and keep each person's class of worker the same in both years. So an error in either choice passes every test: the second check planted three such errors and none was caught. Two of the four planted errors above (exposure on the second year's occupation, period by the second year) and two planted by the second check (occupation controls and industry merged on the second year, wage income only) are caught only by the exact count of pairs: the coefficient moves by less than one standard error.
- Not done: no run on the authors' data, so the printed 0.0268 (standard error 0.0115, 58,394 observations) was not tested.

## 5. What it does not do
It does not reproduce Table 2. It does not build the occupation-level controls (BLS wages, self-employment rates and entry education, the offshorability score of Blinder and Krueger, the routine task intensities from O*NET): they enter as one input file. It does not supply the crosswalk from ASEC occupations to SOC codes or the grouping of industries into 52 groups, which the paper does not name. It does not cover Tables 3 to 5.

## 6. Choices the paper does not state
All are in `settings.py` and `out/choices.tsv`. The ones most likely to matter: the five pairs of years (first year 2016 to 2020: the tables name the ASEC 2016 to 2021 as source, the counts of Table 3 add up, and the 2016 to 2019 column leaves out the 2020 and 2021 surveys), labor income including self-employment income, the occupation of the longest job of the income year, no survey weights, standardization over the individuals of the sample, and wage splines with knots at deciles.

## 7. How to get the data
- IPUMS-CPS, ASEC samples 2016 to 2021 (cps.ipums.org): free, after registration. Not obtained.
- Webb (2020), raw occupation exposure scores at the SOC level: the link on the author's page opens a sign-up form. Not obtained. A public file of the same author holds percentile ranks at a coarser occupation level, which is not the input the paper describes.
- BLS Occupational Employment Statistics, May 2018, national file (bls.gov): public, but the site refuses scripts. Not obtained.
- Blinder and Krueger (2013) offshorability, O*NET task data and BLS entry education: public. Not obtained.
The repository holds no data.

## 8. How to run it
Python 3 with pandas, numpy and statsmodels (tested with pandas 2.2, numpy 1.26, statsmodels 0.14).
From the folder `improved/`:
- Made-up files and tests: `python3 test/make_fake.py test/fake` then `python3 test/test_run.py test/fake test/test_run.txt`.
- Real data, once obtained and laid out as in `inputs/SOURCES.tsv`: `python3 code/run_all.py <inputs folder> out`.

## 9. Files
`improved/code/`: the chain (`build.py`, `estimate.py`), the open choices (`settings.py`) and the one command (`run_all.py`). `improved/test/`: the generator of made-up files (`make_fake.py`), the tests (`test_run.py`) and their output (`test_run.txt`). `improved/inputs/SOURCES.tsv`: the six input files and where each is held. `improved/out/`: `checks.txt` and `choices.tsv`. The authors published no materials, and the repository holds no data.
