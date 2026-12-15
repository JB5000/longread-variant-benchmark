"""Readers for the tab-separated variant files used by the benchmark.

Expected header (tab-separated): chrom, pos, type. Extra columns are
ignored. Types are normalised to upper case. Blank lines are skipped.
"""

from __future__ import annotations

import csv
from pathlib import Path

REQUIRED_COLUMNS = ("chrom", "pos", "type")


def read_variant_tsv(path, region=None) -> dict:
    """Return {TYPE: {(chrom, pos), ...}} read from a variant TSV file.

    When region is given, only rows whose optional ``region`` column
    equals it are kept; a filter without that column is an error, so
    a benchmark filtered by difficult/accessible regions can never
    silently score the wrong rows.
    """
    path = Path(path)
    with path.open(newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        fields = reader.fieldnames or []
        missing = [c for c in REQUIRED_COLUMNS if c not in fields]
        if missing:
            raise ValueError(f"{path}: missing required column(s): {', '.join(missing)}")
        if region is not None and "region" not in fields:
            raise ValueError(f"{path}: region filter given but no region column")
        out: dict = {}
        for line_no, row in enumerate(reader, start=2):
            chrom = (row.get("chrom") or "").strip()
            raw_pos = (row.get("pos") or "").strip()
            vtype = (row.get("type") or "").strip().upper()
            if region is not None and (row.get("region") or "").strip() != region:
                continue
            if not chrom and not raw_pos and not vtype:
                continue
            if not chrom or not raw_pos or not vtype:
                raise ValueError(f"{path}:{line_no}: chrom, pos and type are all required")
            try:
                pos = int(raw_pos)
            except ValueError:
                raise ValueError(f"{path}:{line_no}: pos must be an integer, got {raw_pos!r}") from None
            out.setdefault(vtype, set()).add((chrom, pos))
    return out
