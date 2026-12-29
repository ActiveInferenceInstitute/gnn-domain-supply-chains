"""Inspect the historical stress world at seed 60000 with the unregistered step interface."""

import argparse
import json
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from studies.decision_time import historical_trace as trace  # noqa: E402

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", nargs="?", default="primary", choices=("primary", "second"))
    print(json.dumps(trace(parser.parse_args().study), indent=2, allow_nan=False))
