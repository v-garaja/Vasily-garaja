# How weighting changes a multiple-response table

[Русский](README.md) · [Sample](data/sample.csv) · [Table](results/channels.csv) · [Diagnostics](results/quality.json)

Which channels brought visitors to a fictional shop? Only 816 of 1,200 respondents visited it. They could select more than one channel. Visitors who selected none still belong in the denominator. People who skipped the question by design do not.

![Unweighted and calibrated shares of visitors](results/channels.svg)

Search was mentioned by 516 of 816 visitors (63.24%). Its weighted share is 51.99%. Changing the sample weights changes the estimate. It does not show a change in customer behaviour.

## Run locally

From the project directory with Python 3.10+ and the standard library, run

```sh
python survey.py
python -m unittest -v
python benchmark.py
```

The [script](survey.py) reads the supplied CSV or generates the fictional sample with seed 727 when the CSV is absent. It checks unique IDs, binary flags and skips. Iterative proportional fitting calibrates the full sample to fictional age margins of 45/55% and area margins of 60/40%. Weights sum to 1,200 and the full-sample Kish effective size is 951.16.

The code reshapes 816 visitor records into [2,448 rows](results/long.csv). For each channel, divide the weight of visitors who selected it by the total visitor weight. The percentages may exceed 100% in total. [SPSS syntax](reshape.sps) illustrates an unweighted cross-tab using VARSTOCASES on a copy. Import the sample with numeric response flags into a fresh SPSS session. This illustration was not executed in IBM SPSS.

## Validation and limitations

Nine tests passed locally on CPython 3.15.2, including hand-calculated margins, empty bases, missing categories and non-convergence. [Timing](BENCHMARK.md) covers up to 100,000 responses. A missing category, non-positive target or failure to converge stops calibration. The illustration has no trimming, design-based variance estimates or significance testing. All data is fictional.
