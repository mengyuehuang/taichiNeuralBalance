"""Run the reviewed cohort pipeline, keeping private outputs local."""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCRIPTS = ROOT / "shared_code" / "scripts"


def find_r():
    executable = os.getenv("RSCRIPT") or shutil.which("Rscript")
    if executable:
        return executable
    if os.name == "nt":
        installs = sorted(
            (Path(os.environ["ProgramFiles"]) / "R").glob("R-*/bin/Rscript.exe")
        )
        if installs:
            return str(installs[-1])
    raise SystemExit("Install R with nlme and set RSCRIPT to the Rscript executable.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--analysis-only", action="store_true", help="Stop after resampling."
    )
    parser.add_argument(
        "--reports-only",
        action="store_true",
        help="Reuse complete local analysis outputs.",
    )
    parser.add_argument(
        "--tcp", action="store_true", help="Also compare old and new TCP matrices."
    )
    args = parser.parse_args()
    if args.analysis_only and args.reports_only:
        parser.error("Choose only one stage restriction.")
    steps = []
    if not args.reports_only:
        r = find_r()
        subprocess.run([r, "-e", "library(nlme)"], check=True)
        steps.extend(["01_modularity.py", "02_model.R", "03_resampling.py"])
    if not args.analysis_only:
        steps.extend(
            ["04_dashboard.py", "05_pdf.py", "06_markdown.py", "07_example.py"]
        )
    if args.tcp:
        steps.append("tcp_reproducibility.py")
    for name in steps:
        print(f"Running {name}", flush=True)
        subprocess.run(
            [r if name.endswith(".R") else sys.executable, str(SCRIPTS / name)],
            check=True,
        )
    print("Completed. Private files are under", ROOT / "output")


if __name__ == "__main__":
    main()
