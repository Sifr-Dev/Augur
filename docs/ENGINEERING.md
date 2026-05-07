# Engineering notes

## Layout

| File | Role |
|---|---|
| `model_weights.json` | The model: intercept plus six hand-set coefficients |
| `src/inference.py` | `predict_churn`, input validation, sigmoid, CLI demo |
| `api/churn.py` | `BaseHTTPRequestHandler` adapter (415/405/400, 16 KiB cap) |
| `scripts/train_model.py` | Writes and checks the illustrative artifact; performs no training |
| `tests/test_inference.py` | Scoring, validation, thresholds, sigmoid edge cases |
| `tests/test_http.py` | Socket-level HTTP contract, concurrency, limits |
| `tests/test_cli_and_export.py` | CLI output and artifact export contract |

## Full verification run

```console
$ python3 -m unittest discover -s tests -v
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

CI runs the same suite on Python 3.10, 3.12 and 3.14, with a separate job
pinning the CLI output and the artifact check.

## HTTP round trip

Local round trip for one scoring request, 300 sequential requests, server and
client on the same machine.

- Hardware: AMD Ryzen 7 7435HS (8C/16T), Linux 7.3.4-zen2 x86_64.
- Workload: the documented sample body, threaded `http.server` handler.
- Method: Python `urllib` timer around request and response; no warm-up
  discarded; includes HTTP parsing and JSON encoding.

```text
n=300  p50 0.553 ms  p99 0.824 ms  max 17.688 ms
```

The scorer itself is a handful of multiplications; this measures the standard
library HTTP server, not a model. There is no accuracy benchmark to report.
