# Dataset selection protocol

Status: no dataset has been downloaded yet. This document fixes how
the first inputs will be chosen, so the choice is auditable before
any pipeline code is written around it.

## Selection criteria

The first benchmark inputs only enter when all of these hold:

- Public HG002 HiFi reads with a stable public reference (accession
  or DOI) that can be cited.
- The matching GIAB truth set for the same benchmark genome, with
  its exact version, regions and reference build recorded.
- Difficult-region definitions used by the comparison, recorded
  with their source, so precision and recall can be reported by
  region as well as by variant type.
- A subset small enough to run end to end first: one genome, one
  truth-set version, documented download sizes.

## Record for each input chosen

For every input, record here before using it:

| Field | What to write |
| --- | --- |
| Reads reference | Accession or DOI, with link |
| Truth-set reference | GIAB version, accession or DOI, with link |
| Reference build | Genome build the truth set is defined on |
| Difficult regions | Source and version of the region definitions |
| Size | Number of reads or bases and approximate download size |
| Decision | First subset, reserve, or out, with the reason |

## Next step after this protocol

Fill one record per candidate input from the actual public records,
choose the first subset, and only then build the minimal end-to-end
benchmark (small variants first, structural variants after) around it.
