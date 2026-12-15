"""Variant-count metrics for calls compared with a truth set.

A variant is identified by the tuple (chrom, pos, type). Counts are
exact-match only: this first version does not do interval overlap or
normalisation, and says so in the benchmark documentation.
"""

from __future__ import annotations


def _prf(tp: int, fp: int, fn: int) -> dict:
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "precision": precision, "recall": recall, "f1": f1}


def count_matches(calls: set, truth: set) -> dict:
    """True/false positives and missed variants for one variant set."""
    return _prf(len(calls & truth), len(calls - truth), len(truth - calls))


def metrics_by_type(calls_by_type: dict, truth_by_type: dict) -> dict:
    """Metrics per variant type, over the union of observed types."""
    out = {}
    for vtype in sorted(set(calls_by_type) | set(truth_by_type)):
        out[vtype] = count_matches(
            set(calls_by_type.get(vtype, set())),
            set(truth_by_type.get(vtype, set())),
        )
    return out


def summarize(calls_by_type: dict, truth_by_type: dict) -> dict:
    """Overall metrics plus the per-type breakdown."""
    all_calls = {v for vs in calls_by_type.values() for v in vs}
    all_truth = {v for vs in truth_by_type.values() for v in vs}
    return {
        "overall": count_matches(all_calls, all_truth),
        "by_type": metrics_by_type(calls_by_type, truth_by_type),
        "n_calls": len(all_calls),
        "n_truth": len(all_truth),
    }
