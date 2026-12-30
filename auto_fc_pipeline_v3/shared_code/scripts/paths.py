"""Keep all intermediate and participant-level files outside version control."""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
V2 = Path(os.environ.get("FC_V2", ROOT.parent / "auto_fc_pipeline_v2")).resolve()
TEMPLATES = ROOT / "shared_code" / "templates"
OUTPUT = ROOT / "output"


def enter_output():
    OUTPUT.mkdir(exist_ok=True)
    os.chdir(OUTPUT)


def matrix_path(name):
    path = Path(name)
    if path.is_file() and "FC_V2" not in os.environ:
        return path
    parts = name.replace(chr(92), "/").split("/")
    if "auto_fc_pipeline_v2" in parts:
        parts = parts[parts.index("auto_fc_pipeline_v2") + 1 :]
    return V2.joinpath(*parts)
