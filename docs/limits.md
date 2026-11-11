# Limits

**English** | [العربية](ar/limits.md)

Augur is a reference implementation of the scoring path, not a churn product.
The limits below are properties of the design, not open work.

## The coefficients are hand-set

`model_weights.json` contains six coefficients and one intercept. I chose them
by hand to make the demo behave in the expected direction:

| Coefficient | Value | Intended effect |
|---|---|---|
| `tenure` | -0.045 | Longer tenure lowers the score |
| `monthlyCharges` | 0.018 | A higher monthly bill raises the score |
| `totalCharges` | -0.00015 | A larger lifetime total lowers the score slightly |
| `contract_Month-to-month` | 1.45 | The riskiest contract contributes most |
| `contract_One year` | 0.05 | Roughly neutral |
| `contract_Two year` | -1.25 | The most committed contract lowers the score |
| intercept | -0.85 | Sets the base rate below the MEDIUM boundary |

The values are round numbers picked so the six-record sample lands in all three
bands. They are not fitted, not averaged from historical data and not tuned
against a target metric. `scripts/train_model.py` writes and verifies exactly
this artifact and performs no training.

## There is no validation

There is no dataset, no train/test split, no holdout and no evaluation script.
The repository reports no accuracy, precision, recall, AUC, log loss, lift or
business outcome. Any number I could quote would be a demonstration of the
arithmetic, not evidence that the score predicts churn.

## There is no calibration

The output of the sigmoid is not a calibrated probability. It is the output of
a logistic expression with arbitrary scale. A score of 0.7 does not mean that
70 percent of similar customers cancel, because nothing established that
mapping. The fixed bands at 0.35 and 0.65 are display thresholds chosen for the
demo, not cost-sensitive decision thresholds.

## There is no fairness analysis

The scorer does not use gender, age, location, ethnicity or any protected
attribute, because it only sees tenure, charges and contract type. That is not a
fairness guarantee. Charges and tenure can correlate with protected attributes,
no subgroup error rates were measured, and no disparate impact analysis was
performed. A production model would need both.

## The feature set is deliberately small

Four inputs cannot describe a customer. There is no usage, no support history,
no service mix, no payment behaviour and no seasonality. The score is a
transparent function of the four values, and that is the point of the demo, but
it bounds what the output can possibly mean.

## The HTTP endpoint is a prototype

`api/churn.py` has no authentication, no authorization, no rate limit, no TLS
and no request logging. It sends `Access-Control-Allow-Origin: *`. The body is
read into memory with a 16 KiB cap, and chunked transfer encoding is rejected.
Run it on localhost, behind a reverse proxy, or not at all.

## The measured number is not model quality

The only performance figure in this repository is a local HTTP round trip. It
measures `http.server` and JSON handling, not prediction quality, and it does
not imply a throughput or latency target.

## What would make it real

A licensed historical dataset with a defined label and observation window, a
documented split by time, calibrated probabilities, subgroup error reporting and
a serving layer with authentication, limits and monitoring. None of that is in
this repository, and I have not simulated it.
