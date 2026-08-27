# Variant Evidence Interpretation Workbench

**Variant Evidence Interpretation Workbench** is an auditable evidence-ledger framework for variant annotation and interpretation research. It normalizes declared allele records, preserves transcript/build and source context, detects opposing evidence directions and incomplete review information, and produces an explicitly educational evidence summary.

The name is intentionally precise: this repository is about **variant evidence interpretation mechanics**, not variant calling, not transcript annotation alone, and not a clinical diagnostic system. The initial fixture is synthetic and labeled `EDUCATIONAL_FIXTURE`; it does not represent a patient, a real ClinVar assertion, a pathogenic variant, a benign variant, or a biological conclusion.

> **Important boundary:** The educational score in this repository is not an ACMG/AMP or ClinGen clinical classification. It must not be used for patient care, diagnosis, treatment, prognosis, or laboratory reporting.

## Why variant interpretation needs an evidence ledger

A variant label is the endpoint of several context decisions: which genome assembly and transcript are used, which condition is being assessed, whether the assertion is germline or somatic, what evidence code and strength were applied, who submitted the assertion, what review status supports it, and what rationale or assertion criteria were recorded. Removing those fields turns an auditable assertion into an opaque label.

ClinVar separates submitted records from aggregate records and represents more than one classification context, including germline Mendelian disease, somatic clinical impact, and somatic oncogenicity [1]. ClinVar also states that classifications are provided by submitters rather than calculated by NCBI [1]. That distinction drives the repository design: a source classification is evidence to preserve and compare, not universal ground truth.

ClinVar review status is also not one simple quality scale. Its review-status guidance distinguishes practice guidelines, expert panels, criteria-provided single submitters, multiple submitters with no conflicts, and criteria-provided conflicts; the meaning differs across germline/oncogenic and somatic clinical-impact aggregation [2]. ClinGen maintains general and criterion-specific recommendations for applying ACMG/AMP criteria, including PVS1, PS1/PM2/PM3, PS2/PM6, PS3/BS3, PP1/BS4, and PP3/BP4 [3]. The workbench therefore stores evidence code, strength, direction, source, review, condition, transcript, and rationale as separate fields.

## What this repository does

The workbench is a compact audit pipeline with four core behaviors.

| Capability | What it records | Why it matters |
| --- | --- | --- |
| Evidence validation | Required fields, allowed contexts, directions, strengths, fixture state | Prevents underspecified rows from being scored silently |
| Variant normalization | Chromosome presentation, allele case, evidence-code case | Makes equivalent presentation comparable while preserving assembly and source identity |
| Conflict detection | Opposing directions, review limitations, missing context | Keeps disagreement visible rather than choosing a winner automatically |
| Educational scoring | A small visible rule table and contributing-row counts | Demonstrates deterministic aggregation without imitating a clinical classifier |
| Provenance | Input SHA-256, mode, environment, data-safety flags | Allows a reviewer to reconstruct what was actually audited |
| Workflow packaging | Nextflow DSL2 modules plus `-stub-run` behavior | Makes agent execution modular, testable, and safe by default |

## What this repository does not do

It does not diagnose a patient, recommend treatment, replace a laboratory or clinician, resolve conflicting ClinVar submissions, or claim that an educational point total is ACMG/AMP-compliant. It does not use protected human data in public fixtures. It does not silently liftover, left-align, trim, or convert HGVS representations without a pinned reference and a recorded transformation. It does not download source databases implicitly or execute scripts found in downloaded archives.

A future real-data adapter may query ClinVar, Ensembl, gnomAD, or other sources, but the adapter must record its endpoint, query, timestamp, database release, response status, identifier version, and checksum where practical. Credentials belong in environment variables or local configuration and never in committed files.

## Evidence model

The central input is a tab-separated evidence ledger. One row is one source assertion or one explicitly documented evidence item. The repository keeps the identity and interpretation context together so that a reviewer can distinguish the same allele represented under different builds, transcripts, conditions, or assertion frameworks.

| Field | Meaning | Required for real evidence |
| --- | --- | --- |
| `variant_id` | Stable source or local identity | Yes |
| `chromosome`, `position`, `reference`, `alternate` | Allele representation | Yes |
| `assembly` | Reference assembly/build | Yes |
| `gene`, `transcript` | Annotation context | Yes when relevant |
| `condition` | Disease, tumor, phenotype, or explicit context | Yes |
| `evidence_code` | Code such as `PVS1`, `PM2`, or `BS1` | Yes |
| `strength` | `VERY_STRONG`, `STRONG`, `MODERATE`, `SUPPORTING`, or other declared level | Yes |
| `direction` | Pathogenic support, benign support, conflict, or unspecified | Yes |
| `classification_context` | Germline, somatic, or educational context | Yes |
| `source_database`, `source_record` | Database and record identifier | Yes |
| `submitter` | Organization or source actor | Yes |
| `review_status` | Source review vocabulary, preserved as text | Yes |
| `assertion_criteria` | Named criteria or rationale framework | Yes |
| `evidence_date` | Source date or audit date | Yes |
| `rationale` | Human-readable evidence explanation | Yes |
| `license` | Reuse and redistribution context | Yes |
| `fixture_status` | `REAL`, `REAL_UNREVIEWED`, `EDUCATIONAL_FIXTURE`, or `STUB` | Yes |

The schema intentionally preserves review status rather than converting it to a scalar. A four-star practice-guideline record, a three-star expert-panel record, a one-star criteria-provided record, and a zero-star record lacking assertion criteria are different evidence states [2]. For aggregate records, multiple submitters with criteria and no conflicts differ from criteria-provided conflicts [2]. The report therefore shows the original status and the conflict ledger together.

## Normalization and identity decisions

Normalization is limited to presentation-safe operations in the first release: `chr1` becomes `1`, allele strings are uppercased, and evidence codes and enumerated fields are canonicalized. Assembly, position, reference, alternate, transcript, condition, source record, and original provenance remain explicit. A future coordinate-normalization adapter must require a reference FASTA checksum and record every transformation.

This restraint matters because VEP and related annotation workflows depend on the correct assembly, transcript set, cache/database release, plugin versions, and custom annotation sources [4]. A flattened consequence such as “missense variant” is not reproducible context by itself.

## Educational scoring model

The initial score is a **rule-audit demonstration**, not a clinical classifier. The table below is intentionally small and visible in `evidence/core.py`.

| Evidence prefix | Strength | Direction | Educational weight |
| --- | --- | --- | ---: |
| `PVS1` | `VERY_STRONG` | `SUPPORTS_PATHOGENIC` | +8 |
| `PS` | `STRONG` | `SUPPORTS_PATHOGENIC` | +4 |
| `PM` | `MODERATE` | `SUPPORTS_PATHOGENIC` | +2 |
| `PP` | `SUPPORTING` | `SUPPORTS_PATHOGENIC` | +1 |
| `BA1` | `STAND_ALONE` | `SUPPORTS_BENIGN` | −8 |
| `BS` | `STRONG` | `SUPPORTS_BENIGN` | −4 |
| `BS` | `MODERATE` | `SUPPORTS_BENIGN` | −2 |
| `BP` | `SUPPORTING` | `SUPPORTS_BENIGN` | −1 |

Unknown code/strength combinations, `CONFLICTING` directions, and `UNSPECIFIED` directions remain unresolved. The summary reports positive rows, negative rows, unresolved rows, total score, educational category, and status. The category is deliberately named `EDUCATIONAL_PATHOGENICITY_SUPPORT`, `EDUCATIONAL_BENIGN_SUPPORT`, or `EDUCATIONAL_INDETERMINATE` so that it cannot be mistaken for a clinical classification.

## Conflict semantics

The workbench distinguishes at least four kinds of disagreement.

| Conflict type | Example | Correct response |
| --- | --- | --- |
| Evidence-direction conflict | One record supports pathogenicity and another supports benignity | Preserve both; emit `CONFLICTING` |
| Classification conflict | Source classifications disagree in the same declared context | Preserve source records and review status; do not vote automatically |
| Review limitation | Assertion criteria are absent or insufficient | Emit `CONTEXT_INCOMPLETE` |
| Identity/context gap | Assembly, condition, transcript, or source record is missing | Stop stronger interpretation and emit a gap |

A conflict is not a failed pipeline. It is often the most important result of an evidence audit. The repository’s purpose is to make the disagreement inspectable.

## Quick start

The commands below validate the repository’s educational fixture, run unit tests, and exercise the modular Nextflow wiring without contacting a database or handling patient data.

```bash
python3 scripts/validate_evidence.py assets/test-data/educational_evidence.tsv
python3 -m py_compile evidence/*.py scripts/*.py tests/*.py
python3 -m pytest -q
NXF_ANSI_LOG=false nextflow run main.nf -profile test -stub-run --outdir results/test
```

Run the deterministic educational audit directly:

```bash
python3 evidence/cli.py \
  assets/test-data/educational_evidence.tsv \
  --summary results/evidence_summary.tsv \
  --conflicts results/evidence_conflicts.tsv \
  --report results/evidence_summary.md \
  --mode EDUCATIONAL_FIXTURE
```

Run the same synthetic evidence through Nextflow:

```bash
NXF_ANSI_LOG=false nextflow run main.nf \
  --evidence assets/test-data/educational_evidence.tsv \
  --mode EDUCATIONAL_FIXTURE \
  --outdir results/educational
```

The workflow emits normalized evidence, an educational summary, a conflict ledger, provenance, and a consolidated report. The stub path emits `STUB` artifacts and makes no biological or clinical claim.

## Expected educational result

The checked-in fixture contains five rows for `EDUCATIONAL_VARIANT_001`. It includes synthetic `PVS1` and `PM2` pathogenic-supporting rows, synthetic `BS1` and `BP7` benign-supporting rows, and one unresolved `PP3` row. The deterministic rule audit therefore demonstrates both positive and negative contributions, an unresolved item, and an opposing-direction conflict.

The correct interpretation is: **“The educational ledger was normalized and audited; it contains opposing evidence directions and an unresolved row, and its point total is an educational summary only.”** It would be incorrect to write: “the variant is pathogenic,” “the variant is benign,” “the patient is at risk,” or “the repository performed clinical interpretation.”

## Output layout

| Output | Purpose |
| --- | --- |
| `normalized_evidence.tsv` | Canonical presentation with source fields retained |
| `evidence_summary.tsv` | Machine-readable educational score and counts |
| `evidence_summary.md` | Human-readable summary and guardrails |
| `conflicts.tsv` | Machine-readable direction and context conflicts |
| `provenance.txt` | Input checksum, mode, environment, and safety flags |
| `variant_evidence_report.md` | Consolidated audit report |
| `execution_trace.tsv` | Nextflow execution trace when enabled |

## Agent workflow

An agent should first identify the biological context and ask whether the evidence is germline, somatic clinical impact, somatic oncogenicity, pharmacogenomic, or another domain. It should then preserve source identifiers and review status, validate the ledger, normalize only safe presentation fields, detect conflicts, and report unresolved items before computing the educational summary.

For real records, the agent should keep the original database vocabulary, record the retrieval source and date, pin transcript/build/cache releases, and confirm licensing. If a source is unavailable, the agent should report missing evidence rather than substituting a guess. If the request is patient-specific or would influence care, the repository output is not sufficient; a qualified clinician or expert curator must review the evidence.

## Failure modes

| Failure mode | Why it matters | Workbench response |
| --- | --- | --- |
| Assembly omitted | Coordinates may not identify the same allele | Validation failure or context gap |
| Transcript omitted | Consequence and HGVS interpretation may change | Context gap |
| Mixed germline and somatic context | Evidence frameworks are not interchangeable | Preserve context; do not combine silently |
| Review status flattened | Star meanings depend on record and classification context | Preserve original review vocabulary |
| Evidence direction unspecified | The code cannot safely contribute to a direction | Unresolved row |
| Conflicting source assertions | A single label hides disagreement | Emit `CONFLICTING` and retain both rows |
| Unknown code/strength pair | A guessed weight can create false certainty | Unresolved row |
| Remote archive includes executable content | Downloaded content is untrusted | Inspect as data; never execute automatically |
| Protected human data supplied | Public packaging can violate privacy or access terms | Stop and request an approved access path |

## Reproducibility and provenance

Each run records the input checksum, mode, Python version, platform, and explicit flags for network downloads, protected patient data, and remote-content execution. The initial workflow is offline by design. A production adapter should add database release, query, endpoint, response status, record version, reference FASTA checksum, transcript release, annotation cache, plugin versions, and license metadata.

The provenance model follows the broader reproducibility principle that an analysis should expose its inputs, environment, and decisions rather than only a final label [5]. The repository’s output remains useful when the answer is incomplete because the missing context is itself recorded.

## Limitations

This release does not implement the full ACMG/AMP or ClinGen framework, does not calibrate evidence-code strengths, does not query live databases, does not evaluate functional assay quality, and does not adjudicate source conflicts. It also does not perform clinical-grade coordinate normalization or transcript selection. The educational rule table exists to test data structures and audit behavior, not to support a medical conclusion.

## Roadmap

Planned extensions include adapters for ClinVar submission and aggregate records, assertion-criteria preservation, source-specific review-status parsers, Ensembl VEP cache/build capture, reference-aware allele normalization, evidence-source freshness checks, structured condition and inheritance vocabularies, and report export to a provenance package. Any extension must retain the same boundary: source assertions remain attributable, conflicts remain visible, and automated summaries remain subordinate to qualified expert review.

## Portfolio value

This repository complements the portfolio’s variant-calling benchmark and annotation workbenches by addressing the evidence layer between a VCF consequence and an interpretation claim. It demonstrates practical understanding of variant identity, evidence-code semantics, source provenance, review-status nuance, conflict forensics, reproducible workflow packaging, and the limits of automation in consequential domains.

## References

[1]: https://www.ncbi.nlm.nih.gov/clinvar/docs/clinsig/ "NCBI ClinVar representation of classifications"
[2]: https://www.ncbi.nlm.nih.gov/clinvar/docs/review_status/ "NCBI ClinVar review status"
[3]: https://www.clinicalgenome.org/tools/clingen-variant-classification-guidance/ "ClinGen Variant Classification Guidance"
[4]: https://www.ensembl.org/info/docs/tools/vep/index.html "Ensembl Variant Effect Predictor documentation"
[5]: https://doi.org/10.1038/s41592-020-01019-0 "Ten simple rules for reproducible computational research"
