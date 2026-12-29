# Improvement of "How Are Patented AI, Software and Robot Technologies Related to Wage Changes in the United States?" (Fossen, Samaan and Sorgner)

Frontiers in Artificial Intelligence 5:869282, 2022.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
by the census project, for the main regression of the paper (Table 2, model 1, the coefficient of exposure to AI). **It holds code and no result.**
The linked survey extract needs a registered account and two other inputs could not be fetched by script, so the code has been run only on made-up
files, and no result was compared with the paper. **It has never run on the authors' data.**
Everything is in `improved/`. It holds none of the authors' materials and no data.

## Where to get the original materials

- **The paper**: https://doi.org/10.3389/frai.2022.869282. No code and no data of the authors were found for it. Section 2 of the report lists the places searched.
- **IPUMS-CPS** (https://cps.ipums.org), March ASEC samples 2016 to 2021, linked by the IPUMS person identifier: free after registration.
- **Webb (2020) occupation exposure scores** to AI, software and robots at the SOC level (raw scores, not percentiles): offered on the author's web page
  (https://www.michaelwebb.co/) through a sign-up form.
- **BLS Occupational Employment Statistics, May 2018**, national file (https://www.bls.gov/oes/): employment by SOC code, the weights of the merge.
- **Occupation-level controls**: BLS 2018 mean wages, self-employment rates and entry education; Blinder and Krueger (2013) offshorability; routine task
  intensities from O*NET following Acemoglu and Autor (2011). They enter as one file and are not built here.
- **A crosswalk from ASEC occupation codes to SOC codes and a grouping of industry codes into 52 groups**: the paper names neither. They enter as files.

## Running

Python 3 with pandas, numpy and statsmodels. From `improved/`:

    python3 test/make_fake.py test/fake                          # made-up files, about 25 MB
    python3 test/test_run.py test/fake test/test_run.txt         # tests and four planted errors, under a minute

The command for a holder of the data is in `improved/README.md`.
