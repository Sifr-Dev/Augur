"""Reproducibility and CLI/HTTP agreement checks."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from inference import demo_prediction  # noqa: E402


class TestCLIAndExport(unittest.TestCase):
    def test_cli_output_matches_library_prediction(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / 'src' / 'inference.py')],
            cwd=ROOT, check=True, capture_output=True, text=True,
        )
        probability, risk = demo_prediction()
        self.assertEqual(
            result.stdout,
            f'Churn Probability: {probability:.4f}\nRisk Level: {risk}\n',
        )
        self.assertEqual(result.stderr, '')

    def test_sample_file_cli_prints_the_documented_table(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / 'src' / 'inference.py'),
             '--input', 'samples/customers.json'],
            cwd=ROOT, check=True, capture_output=True, text=True,
        )
        self.assertEqual(result.stderr, '')
        self.assertEqual(
            result.stdout,
            'ID       TENURE   MONTHLY      TOTAL  CONTRACT          SCORE  RISK\n'
            'c-1001        2     95.50     191.00  Month-to-month   0.9003  HIGH\n'
            'c-1002        8     72.25     578.00  Month-to-month   0.8106  HIGH\n'
            'c-1003       18     70.00    1260.00  One year         0.3684  MEDIUM\n'
            'c-1004       34     55.50    1887.00  Two year         0.0515  LOW\n'
            'c-1005        1    110.00     110.00  Month-to-month   0.9254  HIGH\n'
            'c-1006       16     75.00    1200.00  One year         0.4134  MEDIUM\n'
            '6 customers scored: 3 HIGH, 2 MEDIUM, 1 LOW\n',
        )

    def test_cli_reports_invalid_input_on_stderr_with_exit_two(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'bad.json'
            path.write_text(
                '{"customers": [{"tenure": -1, "monthlyCharges": 10, '
                '"totalCharges": 10, "contractType": "One year"}]}',
                encoding='utf-8',
            )
            result = subprocess.run(
                [sys.executable, str(ROOT / 'src' / 'inference.py'),
                 '--input', str(path)],
                cwd=ROOT, capture_output=True, text=True,
            )
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, '')
        self.assertEqual(
            result.stderr,
            'error: record 1 tenure must not be negative\n',
        )

    def test_illustrative_export_check_does_not_modify_artifact(self):
        artifact = ROOT / 'model_weights.json'
        before = artifact.read_bytes()
        result = subprocess.run(
            [sys.executable, str(ROOT / 'scripts' / 'train_model.py'), '--check'],
            cwd=ROOT, check=True, capture_output=True, text=True,
        )
        self.assertEqual(artifact.read_bytes(), before)
        self.assertIn('no training performed', result.stdout)
        self.assertNotIn('trained', result.stdout.lower().replace('no training performed', ''))

    def test_export_is_reproducible_outside_repository_working_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'weights.json'
            sys.path.insert(0, str(ROOT / 'scripts'))
            try:
                from train_model import export_model_weights
                previous = Path.cwd()
                os.chdir(directory)
                try:
                    export_model_weights(output)
                finally:
                    os.chdir(previous)
            finally:
                sys.path.remove(str(ROOT / 'scripts'))
            self.assertEqual(output.read_bytes(), (ROOT / 'model_weights.json').read_bytes())
            self.assertEqual(json.loads(output.read_text())['intercept'], -0.85)


if __name__ == '__main__':
    unittest.main()
