"""Benchmark entry point: compare a calls TSV with a truth TSV.

Usage:
    python -m longread_benchmark --calls CALLS.tsv --truth TRUTH.tsv

Prints the summary (overall metrics, per-type metrics, counts) as
JSON on stdout. Comparison is exact-match on (chrom, pos, type).
"""

from __future__ import annotations

import argparse
import json
import sys

from .io import read_variant_tsv
from .metrics import summarize


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="longread-benchmark")
    parser.add_argument("--calls", required=True, help="Tab-separated calls file (chrom, pos, type)")
    parser.add_argument("--truth", required=True, help="Tab-separated truth file (chrom, pos, type)")
    args = parser.parse_args(argv)
    try:
        summary = summarize(read_variant_tsv(args.calls), read_variant_tsv(args.truth))
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
