"""Command-line entry point."""

import argparse
from pathlib import Path

from .pipeline import run


def main():
    parser = argparse.ArgumentParser(description="Inspect the DTU aquatic fluorescence release.")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Project directory")
    parser.add_argument("--download", action="store_true", help="Fetch any missing DTU v1 inputs")
    args = parser.parse_args()
    try:
        report = run(args.root, download=args.download)
    except (ValueError, OSError) as exc:
        parser.exit(1, f"Pipeline stopped. {exc}\n")
    print(f"{report['pairing']['exact_matches']} exact sample matches, "
          f"{report['chemistry']['any_numeric']} with numeric chemistry.")
    print(f"Quality report and figures in {args.root.resolve() / 'results'}")


if __name__ == "__main__":
    main()
