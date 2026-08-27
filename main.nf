nextflow.enable.dsl=2

include { VALIDATE_EVIDENCE } from './modules/validate_evidence'
include { NORMALIZE_VARIANT } from './modules/normalize_variant'
include { SUMMARIZE_EVIDENCE } from './modules/summarize_evidence'
include { ASSESS_CONFLICTS } from './modules/assess_conflicts'
include { CAPTURE_PROVENANCE } from './modules/provenance'
include { COLLECT_REPORT } from './modules/collect_report'

workflow {
    evidence_ch = Channel.fromPath(params.evidence, checkIfExists: true)
    validated_ch = VALIDATE_EVIDENCE(evidence_ch)
    normalized_ch = NORMALIZE_VARIANT(validated_ch)
    summary_ch = SUMMARIZE_EVIDENCE(normalized_ch)
    conflicts_ch = ASSESS_CONFLICTS(normalized_ch)
    provenance_ch = CAPTURE_PROVENANCE(normalized_ch)
    COLLECT_REPORT(normalized_ch, summary_ch.summary, conflicts_ch, provenance_ch)
}
