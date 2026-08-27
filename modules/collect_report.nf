process COLLECT_REPORT {
    tag "variant-evidence-report"
    publishDir "${params.outdir}", mode: 'copy', overwrite: true

    input:
    path evidence
    path summary
    path conflicts
    path provenance

    output:
    path "variant_evidence_report.md", emit: report

    script:
    """
    python3 ${projectDir}/scripts/collect_report.py ${evidence} ${summary} ${conflicts} ${provenance} variant_evidence_report.md
    """

    stub:
    """
    printf '# STUB variant evidence report\\n\\nRelease state: STUB\\n\\nNo clinical or biological interpretation is made.\\n' > variant_evidence_report.md
    """
}
