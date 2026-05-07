# Augur

**A small churn scoring demo in plain Python, not a trained model.**

<p>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/PYTHON-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white&labelColor=05070a">
  <img alt="Runtime deps: none" src="https://img.shields.io/badge/RUNTIME_DEPS-0-c8cdd7?style=for-the-badge&labelColor=05070a">
  <img alt="Tests: 23 passing" src="https://img.shields.io/badge/TESTS-23_PASSING-39c5cf?style=for-the-badge&labelColor=05070a">
  <img alt="License MIT" src="https://img.shields.io/badge/LICENSE-MIT-2ea043?style=for-the-badge&labelColor=05070a">
  <img alt="CI" src="https://github.com/Sifr-Dev/Augur/actions/workflows/ci.yml/badge.svg">
</p>

[English](README.md) | [العربية](README.ar.md)

## What it is

Augur takes `tenure`, `monthlyCharges`, `totalCharges` and a one-hot contract
type, multiplies them by six hand-set coefficients plus an intercept, applies a
numerically safe sigmoid, and returns a risk band: `HIGH` above 0.65, `MEDIUM`
above 0.35, otherwise `LOW`. The same `predict_churn` function backs a command
line demo and a `BaseHTTPRequestHandler` JSON endpoint.

**It is not a trained model.** The weights in `model_weights.json` are
illustrative and chosen by hand. There is no dataset, no training and no
accuracy, AUC or calibration figure. Do not use its output to judge a real
customer. The endpoint has no authentication, rate limit or TLS, so run it on
localhost only.

[![CI](https://github.com/Sifr-Dev/Augur/actions/workflows/ci.yml/badge.svg)](https://github.com/Sifr-Dev/Augur/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

Requires Python 3.10 or newer. No packages to install.

## Quick start

```sh
git clone https://github.com/Sifr-Dev/Augur.git
cd Augur
python3 src/inference.py
python3 -m unittest discover -s tests -v
```

Expected: `Churn Probability: 0.7373` and `Risk Level: HIGH`, then 23 tests
passing.

## Current capabilities

- **Deterministic scoring** in `predict_churn` (`src/inference.py`); the sigmoid
  is exact at zero and overflow-safe for large magnitudes.
- **Strict thresholds** at the exact boundaries, covered by
  `test_thresholds_are_strict_and_exact`.
- **Feature validation**: non-finite values, wrong types, negative tenure and
  unknown contract types are rejected with typed errors (`InputValidationError`).
- **CLI demo**: `python3 src/inference.py` prints a fixed score and exits 0.
- **JSON endpoint**: `POST /` with `Content-Type: application/json`; 415 for
  another media type, 405 for other methods, 400 for chunked bodies or invalid
  JSON, and a 16 KiB body cap.
- **Artifact check**: `python3 scripts/train_model.py --check` verifies the
  committed weights match the illustrative export and states that no training
  happened.
- **No third-party runtime packages**: the runtime is the standard library only.
- **23 stdlib `unittest` tests** and a CI matrix on Python 3.10, 3.12 and 3.14.

## Run the endpoint

```sh
python3 -c "import sys; sys.path.insert(0,'api'); import churn; from http.server import ThreadingHTTPServer; ThreadingHTTPServer(('127.0.0.1',8899), churn.handler).serve_forever()"
```

```sh
curl -X POST localhost:8899/ \
  -H 'Content-Type: application/json' \
  -d '{"tenure":12,"monthlyCharges":60,"totalCharges":720,"contractType":"Month-to-month"}'
# {"churnProbability": 0.7373034537835591, "riskLevel": "HIGH"}
```

The `Content-Type` header is required: `curl -d` alone sends
`application/x-www-form-urlencoded` and receives 415.

## Verification

```sh
python3 -m compileall -q src api scripts tests
python3 -m ruff check --select E9,F --output-format=concise .
python3 -m unittest discover -s tests -v
python3 src/inference.py
python3 scripts/train_model.py --check
```

On my machine (Python 3.14.10, AMD Ryzen 7 7435HS, Linux 7.3.4) the suite reports
23 tests passing, the CLI prints `Churn Probability: 0.7373` and
`Risk Level: HIGH`, and the artifact check prints
`[OK] model_weights.json matches the illustrative export; no training performed`.
CI runs the same suite on Python 3.10, 3.12 and 3.14. The architecture, the full
run output and the HTTP benchmark are in
[docs/ENGINEERING.md](docs/ENGINEERING.md).

## Limitations

- **The coefficients are illustrative and unvalidated.** Any output is a
  demonstration of the pipeline, not a prediction about a real customer.
- No dataset, no training pipeline, no evaluation, no calibration, no drift
  monitoring.
- Only three numeric features and a one-hot contract type; no categorical
  tenure bins, service add-ons or account history.
- Fixed, hard-coded risk bands; no cost-sensitive threshold selection.
- `api/churn.py` sends `Access-Control-Allow-Origin: *` and has no
  authentication, rate limiting or TLS; it is a local prototype endpoint.
- The handler reads the body into memory with a 16 KiB cap and rejects chunked
  transfer encoding.

## What it does not do

Augur does not train on a real licensed dataset, does not report accuracy or AUC,
does not calibrate its probabilities, and does not serve with authentication,
rate limiting or TLS. It is not packaged for PyPI.

## License

MIT. See [LICENSE](LICENSE).
