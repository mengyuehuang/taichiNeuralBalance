"""Compare every analysis table with a previous local run."""

import argparse
from pathlib import Path

import pandas as pd
from paths import OUTPUT

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("reference", type=Path, help="Directory containing original CSVs")
args = parser.parse_args()
if args.reference.resolve() == OUTPUT.resolve():
    parser.error("Choose a separate reference directory.")
for name in (
    "inputs",
    "graphs",
    "per_cost",
    "outcomes",
    "model",
    "coefficients",
    "diagnostics",
    "tests",
    "cells",
):
    filename = name + ".csv"
    expected = pd.read_csv(args.reference / filename)
    actual = pd.read_csv(OUTPUT / filename)
    pd.testing.assert_frame_equal(actual, expected, check_exact=True, obj=filename)
    print(f"{filename}: {len(actual)} rows match")
