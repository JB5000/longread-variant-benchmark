# Long-read Variant Benchmark

**Status: skeleton stage.** A minimal benchmark skeleton exists and
runs end to end on the tiny synthetic example in `examples/` (invented
positions, not real data): it reads calls and truth TSV files,
optionally filters by region, lists false positives and missed
variants on request, and prints precision/recall/F1 counts as JSON.
Twenty-two unit tests pass locally and in GitHub Actions, and the
package installs with its own `longread-benchmark` command. No real
dataset has been downloaded and no HG002/GIAB benchmark has been run
yet. This file records the question and the selection criteria the
first real version will follow, and it will be replaced by the full
plain-language README (question, data, command, results, limitations)
once the first real benchmark runs end to end.

Design documents prepared so far: `docs/BENCHMARK_PLAN.md`,
`docs/DATASET_CANDIDATES.md`, `docs/DATASET_SELECTION.md` and
`docs/METRICS.md`. No real dataset has been downloaded yet.

## Question

On public HG002 HiFi data with the GIAB truth set, how accurately
does one reproducible command call small and structural variants,
and where does it fail, by variant type and by difficult region?

## How the dataset will be chosen

- Public HG002 HiFi reads with the matching GIAB truth set, each
  with a stable public reference (accession or DOI) that can be
  cited, and with the exact truth-set version recorded.
- A subset small enough to run end to end first; the chosen inputs,
  with their source references, are documented in this repository
  before pipeline code is built around them.

## Planned approach

- One command from reads to benchmark figures and tables, with
  containers and green tests before anything is presented as a result.
- Small and structural variant calls compared with the GIAB truth
  by variant type and by difficult region.
- Precision, recall, cost per run, and where the calls fail,
  published from code, not by hand.

## Limitations

- No real dataset has been downloaded and no HG002/GIAB benchmark has
  been run yet. The only run so far is the synthetic example, and its
  numbers are not results.
- Benchmark numbers only describe agreement with the GIAB truth on
  HG002, not accuracy on any other genome.
