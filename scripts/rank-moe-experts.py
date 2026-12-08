"""Compile Prism aggregate routing counts into a STRP v1 cache profile."""

import argparse
import struct
from pathlib import Path


def build_profile(sources, small_batch_weight):
    shape = None
    counts = None
    sample_count = 0
    for source in sources:
        with source.open("r", encoding="ascii", newline="") as stream:
            for line_number, line in enumerate(stream, 1):
                if not line.endswith("\n"):
                    print(f"Ignoring incomplete last record at {source}:{line_number}")
                    break
                try:
                    magic, layer_text, expert_text, *records = line.strip().split("\t")
                    layers, experts = int(layer_text), int(expert_text)
                    if magic != "QERT1" or not 1 <= layers <= 512 or not 1 <= experts <= 2048:
                        raise ValueError("invalid format or dimensions")
                    if shape is None:
                        shape = layers, experts
                        counts = [0] * (layers * experts)
                    if shape != (layers, experts):
                        raise ValueError("inconsistent model routing dimensions")
                    seen = set()
                    for row in records:
                        key, bulk, small = map(int, row.split(":"))
                        if not 0 <= key < len(counts) or key in seen or bulk < 0 or small < 0:
                            raise ValueError("invalid expert count")
                        seen.add(key)
                        counts[key] += bulk + small_batch_weight * small
                except ValueError as exc:
                    raise ValueError(f"{source}:{line_number}: {exc}") from exc
                sample_count += 1
    if not counts or not any(counts):
        raise ValueError("recording has no routed experts")

    rank = [0] * len(counts)
    ordered = sorted(range(len(counts)), key=lambda key: (-counts[key], key))
    for position, key in enumerate(ordered):
        rank[key] = position
    header = struct.pack("<4s5I", b"STRP", 1, *shape, len(counts), len(counts))
    pairs = b"".join(struct.pack("<HH", *divmod(key, shape[1])) for key in ordered)
    return header + pairs + struct.pack(f"<{len(rank)}i", *rank), sample_count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", type=Path, nargs="+")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--small-batch-weight", type=int, default=1)
    args = parser.parse_args()
    if args.small_batch_weight < 0:
        parser.error("--small-batch-weight must be nonnegative")
    try:
        profile, samples = build_profile(args.sources, args.small_batch_weight)
        with args.out.open("xb") as output:
            output.write(profile)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")
    print(f"Wrote {args.out} from {samples} aggregate records")


if __name__ == "__main__":
    main()
