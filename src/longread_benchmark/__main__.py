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
    parser.add_argument("--region", default=None, help="Only score rows whose region column equals this value")
    parser.add_argument("--details", action="store_true", help="Also list false-positive and missed variants")
    args = parser.parse_args(argv)
    try:
        calls = read_variant_tsv(args.calls, region=args.region)
        truth = read_variant_tsv(args.truth, region=args.region)
        summary = summarize(calls, truth)
        if args.details:
            def flat(by_type):
                return {(chrom, pos, vtype) for vtype, variants in by_type.items() for chrom, pos in variants}

            all_calls, all_truth = flat(calls), flat(truth)
            fmt = lambda variants: [list(v) for v in sorted(variants)]
            summary["false_positives"] = fmt(all_calls - all_truth)
            summary["missed"] = fmt(all_truth - all_calls)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
