#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
python_bin="${PYTHON:-.venv/bin/python}"
"$python_bin" -m unittest discover -s tests -q
"$python_bin" tools/verify_claims.py --self-test --summary
"$python_bin" tools/run_locked_record.py > /dev/null
"$python_bin" tools/run_locked_record_2.py > /dev/null
"$python_bin" tools/attribution_a_to_b.py > /dev/null
"$python_bin" tools/build_facts.py
"$python_bin" tools/build_scorecard.py
printf '%s\n' 'Review passed: tests, numbers audit and mutation check, locked record, attribution, facts, scorecard.'
