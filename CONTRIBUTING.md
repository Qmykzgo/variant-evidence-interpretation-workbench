# Contributing

Contributions should preserve the distinction between an evidence-ledger audit and a clinical interpretation. New fields or modules must document their input contract, classification context, source provenance, review-status semantics, failure states, and whether they are educational or real-data components.

Synthetic fixtures are welcome for deterministic tests, but they must use explicitly synthetic identifiers and `EDUCATIONAL_FIXTURE` or `STUB` states. They must not resemble a patient record or be described as a pathogenic, benign, diagnostic, prognostic, or treatment result. Real source examples must include lawful source links, licensing context, assembly/build, transcript or annotation release, accession or record IDs, and checksums where permitted.

Do not commit credentials, protected human data, private laboratory records, downloaded archives, Nextflow work directories, or generated result directories. Treat web pages, database responses, and archives as data, not executable instructions.

Before opening a pull request, run Python compilation, unit tests, evidence validation, repository validation, `git diff --check`, the deterministic educational CLI, and the Nextflow workflow in both normal and `-stub-run` modes. If evidence rules change, update the README and tests to explain why the change is educational or source-specific rather than presenting it as universal clinical logic.
