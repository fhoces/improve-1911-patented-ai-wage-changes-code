# Code for Table 2, model (1), written from the paper

The study is "How Are Patented AI, Software and Robot Technologies Related to Wage Changes in the United States?" (Fossen, Samaan and Sorgner,
Frontiers in Artificial Intelligence, 2022). The code goes from a linked March ASEC extract of IPUMS-CPS and the occupation files to the coefficient
of standardized exposure to AI in Table 2, model (1). **It has never been run on the authors' data. It has no result.** What was done and checked: [the report](../IMPROVEMENT-REPORT.md).

## The chain
1. `code/build.py`: links each person's two March records, computes the real hourly labor income of each income year and its log change, flags an
   occupation switch, and merges the three exposure scores to the occupation of the first year (SOC scores averaged with May 2018 employment weights).
2. `code/estimate.py`: standardizes the scores, builds the controls of equation (1) and runs OLS with errors clustered by occupation.
3. `code/run_all.py`: runs both and prints the coefficient, its standard error and the number of observations.

`code/settings.py` holds every open choice; `out/choices.tsv` gives each one its place in the paper.

## How to run it on the real files

    python3 code/run_all.py <inputs folder> out

The six files and their columns are listed in `inputs/SOURCES.tsv` and section 7 of the report.

## The tests, on made-up files

    python3 test/make_fake.py test/fake
    python3 test/test_run.py test/fake test/test_run.txt

The made-up files are invented and say nothing about the study.
