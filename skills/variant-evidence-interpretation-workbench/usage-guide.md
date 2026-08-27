# Variant Evidence Interpretation Workbench usage guide

## Overview

Use this repository when the task is to make variant evidence traceable and reviewable, not when the task is to issue a patient-specific diagnosis. The workbench keeps allele identity, transcript/build context, evidence code and strength, source assertion, submitter, review status, and conflicts visible.

## Prerequisites

Install Python 3.10 or newer and Nextflow 24.04.6. For a real audit, provide lawful access to the declared source records and confirm the relevant classification context. The default fixture is synthetic and intentionally does not contact ClinVar, Ensembl, gnomAD, or patient data.

## Quick Start

```bash
python3 scripts/validate_evidence.py assets/test-data/educational_evidence.tsv
python3 -m pytest -q
NXF_ANSI_LOG=false nextflow run main.nf -profile test -stub-run --outdir results/test
```

Run the deterministic educational fixture:

```bash
python3 evidence/cli.py \
  assets/test-data/educational_evidence.tsv \
  --summary results/evidence_summary.tsv \
  --conflicts results/evidence_conflicts.tsv \
  --report results/evidence_summary.md \
  --mode EDUCATIONAL_FIXTURE
```

The output deliberately includes opposing evidence directions and an unresolved row. It is a demonstration of audit mechanics, not a real variant interpretation.

## Example Prompts

“Normalize these declared evidence records while preserving the original identifier, assembly, transcript, condition, source record, submitter, review status, assertion criteria, and evidence date. Do not liftover or left-align unless the reference version is supplied.”

“Build a conflict ledger for this variant. Separate source disagreement, review-status limitations, missing context, and unresolved evidence codes. Do not select a winning classification automatically.”

“Produce an educational evidence summary for this synthetic fixture. Label it clearly as non-clinical and show each contributing rule, direction, strength, source, and unresolved item.”

## What the Agent Will Do

The agent will validate the evidence schema, normalize presentation-only fields, run the visible educational rule table, detect opposing directions and incomplete review/context, capture non-secret provenance, and assemble a Markdown report. For real sources it should use deliberate database routes and record endpoint, query, timestamp, release, and response metadata.

## Interpreting Results

`EDUCATIONAL_SUMMARY_ONLY` means that the rule audit is deterministic but not clinically validated. `CONFLICTING` means that evidence directions or declared classifications disagree. `CONTEXT_INCOMPLETE` means that review or identity context is insufficient for a stronger statement. An unresolved row is not benign evidence and not evidence of absence.

## Tips

Keep germline Mendelian, somatic clinical-impact, somatic oncogenicity, pharmacogenomic, and other contexts separate. Preserve ClinVar review status in the source vocabulary; four, three, two, one, and zero stars have different meanings depending on the record type and evidence transparency. For VEP or other consequence annotations, pin assembly, transcript set, cache/database release, plugin versions, and custom annotation sources.

## Related Skills

- `bioinformatics-database-workflows`
- `assembly-annotation-workbench`
- `varcal-truthset-workbench`
- `paper-reproduction-workbench`
