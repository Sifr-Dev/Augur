"""Dependency-free logistic scoring with illustrative, hand-set weights."""

import argparse
import json
import math
import os
import sys


FEATURE_NAMES = (
    'tenure',
    'monthlyCharges',
    'totalCharges',
    'contract_Month-to-month',
    'contract_One year',
    'contract_Two year',
)
CONTRACT_TYPES = ('Month-to-month', 'One year', 'Two year')
REQUIRED_FIELDS = ('tenure', 'monthlyCharges', 'totalCharges', 'contractType')

# Documented semantics: HIGH when p > 0.65, MEDIUM when p > 0.35.
# Classification is performed on the logit, not on the rounded probability.
# sigmoid is strictly monotonic, so z > log(t/(1-t)) is exactly equivalent to
# p > t in real arithmetic, but it does not inherit the double-rounding of
# 1/(1+exp(-z)): at threshold scale one ULP of logit frequently maps to the
# *same* double probability, which made boundary tiers depend on rounding.
HIGH_LOGIT = math.log(0.65 / 0.35)
MEDIUM_LOGIT = math.log(0.35 / 0.65)

SAMPLE_PATH = os.path.join(
    os.path.dirname(__file__), '..', 'samples', 'customers.json'
)


class ModelConfigError(ValueError):
    """The model artifact is missing or contains invalid values."""


class InputValidationError(ValueError):
    """A customer feature is missing, malformed, or unsupported."""


def _finite_number(value, label, error_type=InputValidationError):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise error_type(f'{label} must be a finite number')
    try:
        value = float(value)
    except OverflowError:
        raise error_type(f'{label} must be a finite number') from None
    if not math.isfinite(value):
        raise error_type(f'{label} must be a finite number')
    return value


def _non_negative(value, label):
    value = _finite_number(value, label)
    if value < 0:
        raise InputValidationError(f'{label} must not be negative')
    return value


def load_model(weights_path=None):
    """Load and validate the six-feature model artifact."""
    if weights_path is None:
        weights_path = os.path.join(
            os.path.dirname(__file__), '..', 'model_weights.json'
        )
    with open(weights_path, 'r', encoding='utf-8') as f:
        model = json.load(f)

    if not isinstance(model, dict) or not isinstance(model.get('features'), dict):
        raise ModelConfigError('model must be an object with a features object')
    if 'intercept' not in model:
        raise ModelConfigError('model.intercept is required')
    intercept = _finite_number(model['intercept'], 'model.intercept', ModelConfigError)

    weights = {}
    for name in FEATURE_NAMES:
        if name not in model['features']:
            raise ModelConfigError(f'model.features.{name} is required')
        weights[name] = _finite_number(
            model['features'][name], f'model.features.{name}', ModelConfigError
        )
    return weights, intercept


def predict_churn(tenure, monthly_charges, total_charges, contract_type, weights, intercept):
    """Return a sigmoid score and a risk tier; this is not a trained predictor."""
    tenure = _non_negative(tenure, 'tenure')
    monthly_charges = _non_negative(monthly_charges, 'monthlyCharges')
    total_charges = _non_negative(total_charges, 'totalCharges')
    if contract_type not in CONTRACT_TYPES:
        raise InputValidationError(
            'contractType must be one of: ' + ', '.join(CONTRACT_TYPES)
        )

    # Validate caller-supplied artifacts too; HTTP uses load_model, while the
    # public scoring function can also be used directly by other programs.
    intercept = _finite_number(intercept, 'intercept')
    z = intercept
    z += tenure * _finite_number(weights['tenure'], 'weights.tenure')
    z += monthly_charges * _finite_number(
        weights['monthlyCharges'], 'weights.monthlyCharges'
    )
    z += total_charges * _finite_number(
        weights['totalCharges'], 'weights.totalCharges'
    )
    z += _finite_number(
        weights[f'contract_{contract_type}'], f'weights.contract_{contract_type}'
    )

    # Rewrite exp(-z) for negative logits to avoid overflow in either tail.
    if z >= 0:
        probability = 1.0 / (1.0 + math.exp(-z))
    else:
        exp_z = math.exp(z)
        probability = exp_z / (1.0 + exp_z)

    risk_level = 'LOW'
    if z > HIGH_LOGIT:
        risk_level = 'HIGH'
    elif z > MEDIUM_LOGIT:
        risk_level = 'MEDIUM'
    return probability, risk_level


def score_record(record, weights, intercept, position=1):
    """Validate one customer mapping and return its score as a flat dict."""
    if not isinstance(record, dict):
        raise InputValidationError('must be a JSON object')
    missing = [name for name in REQUIRED_FIELDS if name not in record]
    if missing:
        raise InputValidationError(
            'is missing required fields: ' + ', '.join(missing)
        )

    identifier = record.get('id', f'record-{position}')
    if not isinstance(identifier, str) or not identifier.strip():
        raise InputValidationError('id must be a non-empty string')

    probability, risk_level = predict_churn(
        record['tenure'],
        record['monthlyCharges'],
        record['totalCharges'],
        record['contractType'],
        weights,
        intercept,
    )
    return {
        'id': identifier,
        'tenure': record['tenure'],
        'monthlyCharges': record['monthlyCharges'],
        'totalCharges': record['totalCharges'],
        'contractType': record['contractType'],
        'probability': probability,
        'riskLevel': risk_level,
    }


def score_records(records, weights, intercept):
    """Score a list of customer mappings, reporting the failing record number."""
    if not isinstance(records, list):
        raise InputValidationError('customers must be a JSON array')
    scored = []
    for position, record in enumerate(records, start=1):
        try:
            scored.append(score_record(record, weights, intercept, position))
        except InputValidationError as exc:
            raise InputValidationError(f'record {position} {exc}') from None
    return scored


def _reject_non_finite(token):
    raise InputValidationError(f'{token} is not a valid sample value')


def load_samples(path):
    """Read a sample file shaped as {"customers": [...]}."""
    try:
        with open(path, 'r', encoding='utf-8') as handle:
            data = json.load(handle, parse_constant=_reject_non_finite)
    except OSError as exc:
        raise InputValidationError(
            f'cannot read {path}: {exc.strerror or exc}'
        ) from None
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise InputValidationError(f'{path} is not valid UTF-8 JSON') from None

    records = data.get('customers') if isinstance(data, dict) else None
    if not isinstance(records, list) or not records:
        raise InputValidationError(
            'sample file must be an object with a non-empty "customers" array'
        )
    return records


def format_table(scored):
    """Render scored records as a fixed-width text table."""
    header = (
        f"{'ID':<8} {'TENURE':>6} {'MONTHLY':>9} {'TOTAL':>10}  "
        f"{'CONTRACT':<15} {'SCORE':>7}  RISK"
    )
    lines = [header]
    for row in scored:
        lines.append(
            f"{row['id']:<8} {row['tenure']:>6g} {row['monthlyCharges']:>9.2f} "
            f"{row['totalCharges']:>10.2f}  {row['contractType']:<15} "
            f"{row['probability']:>7.4f}  {row['riskLevel']}"
        )
    return '\n'.join(lines)


def summarize(scored):
    """Return one line with the record and risk-band counts."""
    counts = {'HIGH': 0, 'MEDIUM': 0, 'LOW': 0}
    for row in scored:
        counts[row['riskLevel']] += 1
    return (
        f'{len(scored)} customers scored: '
        f"{counts['HIGH']} HIGH, {counts['MEDIUM']} MEDIUM, {counts['LOW']} LOW"
    )


def demo_prediction(weights=None, intercept=None):
    """Score the documented demo customer."""
    if weights is None or intercept is None:
        weights, intercept = load_model()
    return predict_churn(12, 60, 720, 'Month-to-month', weights, intercept)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description='Illustrative churn scoring over hand-set coefficients.'
    )
    parser.add_argument(
        '--input',
        metavar='PATH',
        help='JSON sample file shaped as {"customers": [...]}; '
        'without it one fixed demo customer is scored',
    )
    parser.add_argument(
        '--weights',
        metavar='PATH',
        help='model artifact path; defaults to model_weights.json',
    )
    args = parser.parse_args(argv)

    try:
        weights, intercept = load_model(args.weights)
        if args.input is None:
            probability, risk = demo_prediction(weights, intercept)
            print(f'Churn Probability: {probability:.4f}')
            print(f'Risk Level: {risk}')
            return 0
        scored = score_records(load_samples(args.input), weights, intercept)
    except (OSError, ValueError) as exc:
        print(f'error: {exc}', file=sys.stderr)
        return 2

    print(format_table(scored))
    print(summarize(scored))
    return 0


if __name__ == '__main__':
    sys.exit(main())
