from __future__ import annotations

import argparse

from .data import SyntheticSceneBuilder, load_source_manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Build labelled 3-input SAFIRA training scenes from source WAV files.")
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--train", type=int, default=1000)
    parser.add_argument("--validation", type=int, default=200)
    parser.add_argument("--test", type=int, default=200)
    parser.add_argument("--duration-seconds", type=float, default=1.0)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    sources = load_source_manifest(args.manifest)
    SyntheticSceneBuilder(sources, duration_seconds=args.duration_seconds, seed=args.seed).build(
        args.output,
        {"train": args.train, "validation": args.validation, "test": args.test},
    )


if __name__ == "__main__":
    main()
