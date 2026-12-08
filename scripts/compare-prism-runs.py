"""Evaluate Prism builds measured with identical launch options and prompt sizes."""

import argparse
import json
import statistics
from collections import defaultdict
from pathlib import Path


def load_runs(paths: list[Path], varying_options: set[str]) -> dict:
    samples = defaultdict(list)
    for path in paths:
        launch = json.loads((path / "launch.json").read_text(encoding="utf-8-sig"))
        args = iter(launch.get("Arguments", launch.get("arguments")))
        comparable = []
        for value in args:
            if value == "--port" or value in varying_options:
                next(args)
            else:
                comparable.append(value)
        for line in (path / "measurements.jsonl").read_text(encoding="utf-8-sig").splitlines():
            row = json.loads(line)
            timings = row["timings"]
            key = (tuple(comparable), row["prompt_tokens"], row["generated_tokens"], timings.get("cache_n", 0))
            samples[key].append(row)
    return samples


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", required=True, type=Path, nargs="+")
    parser.add_argument("--candidate", required=True, type=Path, nargs="+")
    parser.add_argument("--allow-drop-percent", type=float, default=5.0)
    parser.add_argument("--compare-ranking", action="store_true", help="Allow the cache ranking flag to differ")
    parser.add_argument("--compare-host-budget", action="store_true", help="Allow the pinned RAM budget to differ")
    parser.add_argument("--require-same-text", action="store_true", help="Fail if any greedy outputs differ")
    args = parser.parse_args()
    if not 0 <= args.allow_drop_percent < 100:
        parser.error("The allowed drop must be between 0 and 100 percent")

    varying_options = set()
    if args.compare_ranking:
        varying_options.add("--moe-expert-profile")
    if args.compare_host_budget:
        varying_options.add("--moe-host-resident-mib")
    reference = load_runs(args.reference, varying_options)
    candidate = load_runs(args.candidate, varying_options)
    if not reference or reference.keys() != candidate.keys():
        parser.error("Specify identical launch options, token counts and prompt-cache reuse on both sides")

    failed = False
    for key, baseline in reference.items():
        comparison = candidate[key]
        stats = {"prompt_tokens": key[1], "output_tokens": key[2], "cached_tokens": key[3],
                 "runs": [len(baseline), len(comparison)]}
        for label, rate in (("prefill", "prompt_per_second"), ("decode", "predicted_per_second")):
            old = statistics.median(row["timings"][rate] for row in baseline)
            new = statistics.median(row["timings"][rate] for row in comparison)
            if old <= 0 or new <= 0:
                parser.error(f"Missing positive {label} throughput")
            delta = (new / old - 1) * 100
            stats[label] = {"reference_tps": round(old, 2), "candidate_tps": round(new, 2), "percent": round(delta, 2)}
            failed |= delta < -args.allow_drop_percent
        stats["same_greedy_text"] = len({row["text"] for row in [*baseline, *comparison]}) == 1
        failed |= args.require_same_text and not stats["same_greedy_text"]
        if all("total_s" in row for row in [*baseline, *comparison]):
            old = statistics.median(row["total_s"] for row in baseline)
            new = statistics.median(row["total_s"] for row in comparison)
            stats["total"] = {"reference_s": round(old, 3), "candidate_s": round(new, 3)}
        print(json.dumps(stats))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
