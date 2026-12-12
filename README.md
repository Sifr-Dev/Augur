# Augur

**A churn scoring demo in plain Python. It applies six hand-set coefficients and
returns a risk band. It is not a trained model.**

<p align="center"><img src="assets/brand/product.svg" alt="Augur" width="64" height="64"></p>

<p>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/PYTHON-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white&labelColor=05070a">
  <img alt="Runtime deps: none" src="https://img.shields.io/badge/RUNTIME_DEPS-0-c8cdd7?style=for-the-badge&labelColor=05070a">
  <img alt="Tests: 34 passing" src="https://img.shields.io/badge/TESTS-34_PASSING-39c5cf?style=for-the-badge&labelColor=05070a">
  <img alt="License MIT" src="https://img.shields.io/badge/LICENSE-MIT-2ea043?style=for-the-badge&labelColor=05070a">
  <img alt="CI" src="https://github.com/Sifr-Dev/Augur/actions/workflows/ci.yml/badge.svg">
</p>

[English](README.md) | [العربية](README.ar.md)

## What it is

Augur turns four customer values into one score and one of three risk bands. It
is a reference implementation of the full path: validation, a logistic
expression, stable arithmetic, a typed result, a file reader, a command line
front end and a JSON endpoint. The runtime is the Python standard library. It is
for engineers who want a small, inspectable example of the whole scoring path,
and for readers who want every claim in a model README to match the code.

The score is the output of a sigmoid:

```text
z = intercept
  + tenure          * w_tenure
  + monthlyCharges  * w_monthlyCharges
  + totalCharges    * w_totalCharges
  + w_contract_<selected type>

p = 1 / (1 + exp(-z))
```

`tenure` is months on the account, `monthlyCharges` is the current monthly bill,
`totalCharges` is lifetime billed amount, and the contract type is one of
`Month-to-month`, `One year` or `Two year`. The band is `HIGH` when `p > 0.65`,
`MEDIUM` when `p > 0.35`, otherwise `LOW`. The comparison happens on the logit,
so the threshold is exact rather than rounded.

The coefficients in `model_weights.json` are mine, set by hand. Longer tenure
lowers the score, a higher monthly bill raises it, a larger lifetime total lowers
it slightly, a monthly contract adds the most and a two year contract subtracts
the most. The values are round numbers chosen so the committed sample covers all
three bands. Nothing was fitted, averaged or tuned against an outcome.

The file input is a JSON object with a `customers` array:

```json
{
  "customers": [
    {
      "id": "c-1001",
      "tenure": 2,
      "monthlyCharges": 95.5,
      "totalCharges": 191.0,
      "contractType": "Month-to-month"
    }
  ]
}
```

All four fields are required. `id` is optional and defaults to `record-N`. The
three numeric fields must be finite and non-negative. The contract string is
case sensitive and must match one of the three types exactly.

**Augur is an illustrative demo, not a predictive model.** There is no dataset,
no training, no validation split, no accuracy or AUC figure, no calibration and
no fairness analysis. The score has no established relationship to real churn.
Do not use it to judge a customer.

Requires Python 3.10 or newer. There is nothing to install.

## Quick start

```sh
git clone https://github.com/Sifr-Dev/Augur.git
cd Augur
python3 src/inference.py --input samples/customers.json
```

Output on Python 3.14.10:

```text
ID       TENURE   MONTHLY      TOTAL  CONTRACT          SCORE  RISK
c-1001        2     95.50     191.00  Month-to-month   0.9003  HIGH
c-1002        8     72.25     578.00  Month-to-month   0.8106  HIGH
c-1003       18     70.00    1260.00  One year         0.3684  MEDIUM
c-1004       34     55.50    1887.00  Two year         0.0515  LOW
c-1005        1    110.00     110.00  Month-to-month   0.9254  HIGH
c-1006       16     75.00    1200.00  One year         0.4134  MEDIUM
6 customers scored: 3 HIGH, 2 MEDIUM, 1 LOW
```

The `SCORE` column is the probability rounded to four decimals for display. The
library returns the full double, for example `0.900280936592814`.

Run the suite:

```sh
python3 -m unittest discover -s tests -v
```

```text
Ran 34 tests in 1.832s

OK
```

## Run on your own file

Pass any file with the same shape:

```sh
python3 src/inference.py --input path/to/customers.json
```

A missing file, invalid JSON, an empty `customers` array, a missing field, a
negative value or an unknown contract prints one line to standard error and
exits 2:

```text
error: record 1 tenure must not be negative
```

`python3 src/inference.py` without `--input` scores the documented demo customer
and prints `Churn Probability: 0.7373` and `Risk Level: HIGH`.

Use `--weights path/to/model.json` to score against a different artifact that
has the same six feature names and intercept.

## HTTP endpoint

The endpoint wraps the same scorer:

```sh
python3 -c "import sys; sys.path.insert(0,'api'); import churn; from http.server import ThreadingHTTPServer; ThreadingHTTPServer(('127.0.0.1',8900), churn.handler).serve_forever()"
```

```sh
curl -X POST localhost:8900/ \
  -H 'Content-Type: application/json' \
  -d '{"tenure":12,"monthlyCharges":60,"totalCharges":720,"contractType":"Month-to-month"}'
```

```json
{"churnProbability": 0.7373034537835591, "riskLevel": "HIGH"}
```

The media type is required. `curl -d` alone sends
`application/x-www-form-urlencoded` and receives 415. A missing field falls back
to the example value in `DEFAULT_INPUT` (`12`, `60`, `720`, `Month-to-month`).
Those are example values for a partial request, not imputation learned from data.

The endpoint has no authentication, rate limit or TLS. Run it on localhost.

## Verification

```sh
python3 -m compileall -q src api scripts tests
python3 -m ruff check --select E9,F --output-format=concise .
python3 -m unittest discover -s tests -v
python3 src/inference.py --input samples/customers.json
python3 scripts/train_model.py --check
```

The real output from the commit this README describes:

```text
$ python3 -m ruff check --select E9,F --output-format=concise .
All checks passed!

$ python3 -m unittest discover -s tests -v
Ran 34 tests in 1.832s

OK

$ python3 scripts/train_model.py --check
[OK] model_weights.json matches the illustrative export; no training performed
```

The 34 tests cover the artifact, the scoring function, the strict band
boundaries, the sigmoid tails, record and file validation, the HTTP contract
over sockets and the CLI output. CI runs the same suite on Python 3.10, 3.12 and
3.14, and a separate job pins the sample table and the artifact check.

The only performance number I measured is a local HTTP round trip of 300
sequential requests: p50 0.537 ms, p99 0.802 ms, max 11.985 ms on an AMD Ryzen 7
7435HS. It measures the standard library HTTP server, not model quality.

## Documentation

- [docs/architecture.md](docs/architecture.md): inputs, scoring, output and
  error handling in detail.
- [docs/limits.md](docs/limits.md): hand-set weights, absent validation,
  absent calibration and absent fairness analysis.
- [docs/ar/](docs/ar/): the same two documents in Arabic.

## Limits

- The coefficients are illustrative. Any output is a demonstration of the
  pipeline, not a prediction about a real customer.
- No dataset, training pipeline, evaluation, calibration or drift monitoring.
- Four inputs only, so the score cannot describe account behaviour.
- Fixed bands at 0.35 and 0.65, not cost-sensitive thresholds.
- The HTTP adapter is a local prototype with no authentication, rate limit or
  TLS.

<p align="center"><picture><source media="(prefers-color-scheme: light)" srcset="assets/brand/lockup-horizontal-light.svg"><img src="assets/brand/lockup-horizontal-dark.svg" alt="Sifr" width="240"></picture><br><sub><a href="https://sifr.is-a.dev/p/augur/">Augur</a> · part of <a href="https://sifr.is-a.dev">Sifr</a> · <a href="assets/brand/README.md">Brand assets</a></sub></p>

## License

MIT. Copyright (c) 2026 Mohamed Salahy. See [LICENSE](LICENSE).
