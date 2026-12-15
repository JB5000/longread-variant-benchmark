# Long-read Variant Benchmark

**Status: design stage.** No dataset has been downloaded and no
pipeline has been run yet. This file records the question and the
selection criteria the first version will follow, and it will be
replaced by the full plain-language README (question, data, command,
results, limitations) once the first benchmark runs end to end.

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

- No dataset has been downloaded and no benchmark has been run yet.
  Nothing in this repository is a result.
- Benchmark numbers only describe agreement with the GIAB truth on
  HG002, not accuracy on any other genome.
