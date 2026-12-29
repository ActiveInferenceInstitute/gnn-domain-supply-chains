"""Replay the four-stage supply-chain experiment and save paired JSON traces."""

import argparse
import subprocess
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile

from src.gnn_supply_chains.binding import ROOT, check_model
from src.gnn_supply_chains.orders import Config, json_bytes, load_config
from src.gnn_supply_chains.pipeline import replay as _replay
from src.gnn_supply_chains.policies import Policy
from src.gnn_supply_chains.simulation import run


def replay_prefix(
    config: Config,
    demand: tuple[int, ...],
    mode: Policy,
    shared_reports: bool,
    *,
    report_weeks: frozenset[int] | None = None,
) -> tuple[dict, dict]:
    """Check the replay clock and initial queues before calling the registered engine."""
    if type(config.weeks) is not int or config.weeks < 1:
        raise ValueError("Replay weeks must be a positive integer")
    delays = (config.delivery_delay, config.message_delay)
    if any(type(delay) is not int or delay < 1 for delay in delays):
        raise ValueError("Delivery and message delays must be positive integers")
    if len(config.initial_pipeline) != config.delivery_delay - 1 or (
        len(config.initial_orders) != config.message_delay
    ):
        raise ValueError("Initial pipeline and order rows must match the delays")
    return _replay(config, demand, mode, shared_reports, report_weeks=report_weeks)


def write(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temp = Path(stream.name)
        try:
            stream.write(json_bytes(data))
            stream.close()
            temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--without-reports", action="store_true")
    parser.add_argument("--check-model", action="store_true")
    args = parser.parse_args()
    model_digest = check_model()
    if args.check_model:
        print(f"Matched executable domain binding {model_digest}")
        return
    if args.config is None or args.seed is None or args.output is None:
        parser.error("--config, --seed and --output are required for a replay")
    public, evaluator = run(load_config(args.config), args.seed, not args.without_reports)
    public["model_sha256"] = evaluator["model_sha256"] = model_digest
    evaluator["public_sha256"] = sha256(json_bytes(public)).hexdigest()
    rev = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    dirty = subprocess.check_output(
        ["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT, text=True
    ).strip()
    execution = {"revision": rev, "tracked_changes": bool(dirty)}
    truth = args.output.with_name(f"{args.output.stem}.evaluator.json")
    write(truth, evaluator | {"execution": execution})
    write(args.output, public | {"execution": execution})
    print(f"Wrote {args.output} and {truth}")


if __name__ == "__main__":
    main()
