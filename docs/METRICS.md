# Metric definitions

The benchmark compares a calls file with a truth file. Both are
tab-separated with a header row: `chrom`, `pos`, `type`. A variant is
identified by the exact tuple (chrom, pos, type), with type
normalised to upper case.

## Exact-match caveat

The first version counts exact matches only. It does not do interval
overlap, left-alignment, or representation normalisation, so two
records describing the same event in different representations count
as a miss plus a false call. That limitation is deliberate for the
first skeleton and must be revisited before any HG002/GIAB numbers
are presented as results.

## Counts and rates

For each variant type, and overall:

- TP: in calls and in truth
- FP: in calls only
- FN: in truth only
- precision = TP / (TP + FP), or 0 when there are no calls
- recall = TP / (TP + FN), or 0 when there is no truth
- F1 = harmonic mean of precision and recall, or 0 when both are 0

## Synthetic example

`examples/` holds two tiny synthetic TSV files (invented positions,
clearly not real data). Running

```
PYTHONPATH=src python -m longread_benchmark \
  --calls examples/calls_synthetic.tsv \
  --truth examples/truth_synthetic.tsv
```

prints TP=2, FP=1, FN=1 overall: one shared SNP, one shared SV, one
extra SNP call, and one missed INDEL.
