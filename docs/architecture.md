# Architecture

**English** | [العربية](ar/architecture.md)

Augur is one logistic expression surrounded by validation, a file reader, a
command line front end and a small HTTP adapter. It has no training component,
no database and no state between requests.

## Layout

| Path | Role |
|---|---|
| `model_weights.json` | Intercept and six hand-set coefficients |
| `src/inference.py` | Artifact loading, validation, scoring, table output, CLI |
| `api/churn.py` | `BaseHTTPRequestHandler` adapter over the same scorer |
| `scripts/train_model.py` | Writes or checks the illustrative artifact, never trains |
| `samples/customers.json` | Six-record sample used by the quick start and tests |
| `tests/` | Scoring, validation, HTTP and CLI contracts |

## Inputs

`predict_churn` takes four customer values and one artifact:

| Value | Type | Rule |
|---|---|---|
| `tenure` | number | finite, zero or greater |
| `monthly_charges` | number | finite, zero or greater |
| `total_charges` | number | finite, zero or greater |
| `contract_type` | string | exactly `Month-to-month`, `One year` or `Two year` |
| `weights`, `intercept` | mapping, number | finite numbers for all six named coefficients |

Booleans are rejected as numbers because Python treats `True` as `1`. Strings
are rejected rather than parsed. `NaN`, `Infinity` and integers too large to
convert to a double are rejected.

The file front end reads a JSON object with a non-empty `customers` array:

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

`id` is optional and defaults to `record-N`. Unknown keys are ignored. Each
record must contain all four required fields. The parser rejects `NaN` and
`Infinity` tokens before they reach the scorer.

The HTTP adapter accepts a JSON object with the same four field names. A missing
field is replaced with the example value in `DEFAULT_INPUT`: `12`, `60`, `720`,
`Month-to-month`. These are example values for a partial request, not
imputation learned from data.

The artifact is a JSON object with an `intercept` number and a `features`
object containing all six names in `FEATURE_NAMES`. Loading rejects a missing
key, a non-object shape, a boolean and a non-finite value with
`ModelConfigError`. A missing or unreadable file raises `OSError`.

## Scoring

The contract type is one-hot encoded. Exactly one `contract_*` coefficient is
added, and the other two are not part of the sum:

```text
z = intercept
  + tenure          * w_tenure
  + monthlyCharges  * w_monthlyCharges
  + totalCharges    * w_totalCharges
  + w_contract_<selected type>

p = 1 / (1 + exp(-z))
```

The implementation evaluates `exp(-z)` when `z >= 0` and rewrites the same
expression as `exp(z) / (1 + exp(z))` when `z < 0`. Both forms are finite for
every double, so the score never overflows and stays inside `[0, 1]`.
`p` is exactly `0.5` at `z = 0`.

The risk band is decided on the logit, not on the rounded probability:

```text
HIGH    when z > log(0.65 / 0.35)
MEDIUM  when z > log(0.35 / 0.65)
LOW     otherwise
```

The comparison is strict. At the exact threshold the lower band applies. Using
the logit avoids the double rounding of `1 / (1 + exp(-z))`, where one unit in
the last place of `z` often maps to the same `p` and would make the band depend
on floating point representation. The sigmoid is strictly monotonic, so the
logit comparison and the probability comparison are equivalent in real
arithmetic.

## Output

The command line without arguments prints one fixed demo customer:

```text
Churn Probability: 0.7373
Risk Level: HIGH
```

With `--input`, the CLI prints one row per record and a summary line:

```text
ID       TENURE   MONTHLY      TOTAL  CONTRACT          SCORE  RISK
c-1001        2     95.50     191.00  Month-to-month   0.9003  HIGH
...
6 customers scored: 3 HIGH, 2 MEDIUM, 1 LOW
```

The table columns are the record id, tenure, monthly charges, total charges,
contract type, the probability rounded to four decimals for display, and the
risk band. The returned probability is not rounded in the library or over HTTP.

The HTTP adapter returns:

```json
{"churnProbability": 0.7373034537835591, "riskLevel": "HIGH"}
```

## Error handling

Library errors are typed. `InputValidationError` covers customer values and
sample files. `ModelConfigError` covers the artifact shape and values. Both
derive from `ValueError`, so a caller can catch either the specific class or
`ValueError`. File errors keep their original `OSError` subclass.

The CLI catches `OSError` and `ValueError`, writes one line to standard error
and exits with status 2:

```text
error: record 1 tenure must not be negative
```

A successful run exits 0. `argparse` handles unknown flags and exits 2 on its
own.

The HTTP adapter maps failures to fixed status codes and JSON error objects:

| Status | Code | Cause |
|---|---|---|
| 200 | none | Score produced |
| 204 | none | `OPTIONS` preflight |
| 400 | `invalid_json` | Body is not UTF-8 JSON |
| 400 | `invalid_input` | Wrong type, non-finite value, negative feature, unknown contract, or body not an object |
| 400 | `empty_body` | `Content-Length: 0` |
| 400 | `invalid_content_length` | Missing, non-integer or negative length |
| 400 | `invalid_encoding` | Any `Transfer-Encoding`, including chunked |
| 405 | none | Method other than `POST` or `OPTIONS`; `Allow: POST, OPTIONS` |
| 413 | `request_too_large` | Body above 16 KiB |
| 415 | `unsupported_media_type` | Media type other than `application/json` |
| 500 | `model_unavailable` | Artifact cannot be read or validated |

Error bodies are `{"error": {"code": "...", "message": "..."}}`. The handler
does not include tracebacks or internal paths in a response. It reads the body
into memory with a 16 KiB cap and closes the connection after a 413 or after
rejecting a transfer encoding.
