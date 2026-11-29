<div align="center">

<img src="assets/negative-mark.svg" alt="Negative" width="64">

<img src="assets/banner.svg" alt="Augur — transparent churn scoring" width="100%">

# Augur

**A standard-library churn scoring prototype that is explicit about not being a trained model.**

<p>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/PYTHON-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white&labelColor=05070a">
  <img alt="Runtime deps: none" src="https://img.shields.io/badge/RUNTIME_DEPS-0-c8cdd7?style=for-the-badge&labelColor=05070a">
  <img alt="Tests: 23 passing" src="https://img.shields.io/badge/TESTS-23_PASSING-39c5cf?style=for-the-badge&labelColor=05070a">
  <img alt="License MIT" src="https://img.shields.io/badge/LICENSE-MIT-2ea043?style=for-the-badge&labelColor=05070a">
  <img alt="CI" src="https://github.com/Sifr-Dev/Augur/actions/workflows/ci.yml/badge.svg">
</p>

[English](README.md) | [العربية](README.ar.md)

</div>

> Augur multiplies a feature vector by hand-set coefficients, applies a
> sigmoid, and returns a three-tier risk band. It does not pretend those
> coefficients were learned.

## What it is

Augur is a small, dependency-free scorer: `tenure`, `monthlyCharges`,
`totalCharges` and a one-hot contract type go through six coefficients plus an
intercept, then a numerically safe sigmoid, then a band (`HIGH` > 0.65,
`MEDIUM` > 0.35, otherwise `LOW`). The same `predict_churn` function backs a CLI
demo and a `BaseHTTPRequestHandler` JSON endpoint.

The code is imported from `src/`, the repository is `Sifr-Dev/Augur`, and the
HTTP server identifies itself as `Augur/1.0`.

**This is a prototype, not a trained model.** The weights in
`model_weights.json` are illustrative, chosen by hand. No dataset is bundled, no
training runs, and **no accuracy, AUC or calibration figure is claimed**.

## Current capabilities

- **Deterministic scoring** — `predict_churn` in `src/inference.py`; sigmoid is
  exact at zero and overflow-safe for large magnitudes (`tests/test_inference.py`).
- **Strict thresholds** — `HIGH` above 0.65, `MEDIUM` above 0.35, verified at the
  exact boundaries (`test_thresholds_are_strict_and_exact`).
- **Feature validation** — non-finite values, wrong types, negative tenure and
  unknown contract types are rejected with typed errors (`InputValidationError`,
  `src/inference.py`; `tests/test_inference.py`).
- **CLI demo** — `python3 src/inference.py` prints a fixed score and exits 0;
  CI pins the exact output (`Churn Probability: 0.7373`, `Risk Level: HIGH`).
- **JSON endpoint** — `POST /` with `Content-Type: application/json`; 415 for
  another media type, 405 for other methods, 400 for chunked bodies or invalid
  JSON, 16 KiB body cap (`api/churn.py`; `tests/test_http.py`).
- **Artifact check** — `python3 scripts/train_model.py --check` verifies the
  committed weights match the illustrative export and states that no training
  happened (`scripts/train_model.py`).
- **No third-party runtime packages** — `requirements.txt` documents that the
  runtime is standard library only (`json`, `math`, `os`, `http.server`).
- **23 stdlib `unittest` tests** (`python3 -m unittest discover -s tests`).
- **CI matrix** — Python 3.10, 3.12 and 3.14 for compile/lint/tests, plus a CLI
  contract job.

## Quick start

```sh
git clone https://github.com/Sifr-Dev/Augur.git
cd Augur
python3 src/inference.py
python3 -m unittest discover -s tests -v
```

Start the handler and score a request:

```sh
python3 -c "import sys; sys.path.insert(0,'api'); import churn; from http.server import ThreadingHTTPServer; ThreadingHTTPServer(('127.0.0.1',8899), churn.handler).serve_forever()"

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

Observed on this machine (2026-11-28; Python 3.14.10, AMD Ryzen 7 7435HS,
Linux 7.3.4):

```text
Ran 23 tests in 1.741s
OK

$ python3 src/inference.py
Churn Probability: 0.7373
Risk Level: HIGH

$ python3 scripts/train_model.py --check
[OK] model_weights.json matches the illustrative export; no training performed

$ curl -X POST -H 'Content-Type: application/json' ...
{"churnProbability": 0.7373034537835591, "riskLevel": "HIGH"}
$ curl -X POST without the header -> 415
$ curl -X GET  -> 405
```

CI runs the same suite on Python 3.10, 3.12 and 3.14 (`ci.yml`), with a separate
job pinning the CLI output and the artifact check.

## Architecture

| File | Role |
|---|---|
| `model_weights.json` | The "model": intercept plus six hand-set coefficients |
| `src/inference.py` | `predict_churn`, input validation, sigmoid, CLI demo |
| `api/churn.py` | `BaseHTTPRequestHandler` adapter (415/405/400, 16 KiB cap) |
| `scripts/train_model.py` | Writes/checks the illustrative artifact; performs no training |
| `tests/test_inference.py` | Scoring, validation, thresholds, sigmoid edge cases |
| `tests/test_http.py` | Socket-level HTTP contract, concurrency, limits |
| `tests/test_cli_and_export.py` | CLI output and artifact export contract |

## Benchmarks

Local HTTP round trip for one scoring request, 300 sequential requests, server
and client on the same host.

- **Hardware:** AMD Ryzen 7 7435HS (8C/16T), Linux 7.3.4-zen2 x86_64.
- **Workload:** the documented sample body, threaded `http.server` handler.
- **Methodology:** Python `urllib` timer around request/response; no warm-up
  discarded; includes HTTP parsing and JSON encoding.

```text
n=300  p50 0.553 ms  p99 0.824 ms  max 17.688 ms
```

The scorer itself is a handful of multiplications; this measures the standard
library HTTP server, not a model. There is no accuracy benchmark to report —
see the honesty note above.

## Limitations

- **The coefficients are illustrative and unvalidated.** Any output is a
  demonstration of the pipeline, not a prediction about a real customer.
- No dataset, no training pipeline, no evaluation, no calibration, no drift
  monitoring.
- Only three numeric features and a one-hot contract type; no categorical
  tenure bins, service add-ons, or account history.
- Fixed, hard-coded risk bands; no cost-sensitive threshold selection.
- `api/churn.py` sends `Access-Control-Allow-Origin: *` and has no
  authentication, rate limiting or TLS; it is a local prototype endpoint.
- The handler reads the body into memory with a 16 KiB cap and rejects chunked
  transfer encoding.
- `requirements.txt` is intentionally empty of runtime packages; any real model
  would need offline training dependencies that are not part of this repository.

## Roadmap (NOT IMPLEMENTED)

- Train on a real, licensed churn dataset and report accuracy/AUC with a
  reproducible split.
- Coefficient provenance: keep training code, data hash and evaluation report in
  the repository.
- Probability calibration and cost-based thresholds.
- Additional features and validation of the one-hot encoding.
- A hardened service surface (auth, rate limit, TLS) if this ever leaves a local
  prototype.
- Orchestration packaging (the repository is a library/handler, not a deployed
  service).

## License

MIT. See [LICENSE](LICENSE).
