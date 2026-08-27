process SUMMARIZE_EVIDENCE {
    tag "${evidence.simpleName}"
    publishDir "${params.outdir}", mode: 'copy', overwrite: true

    input:
    path evidence

    output:
    path "evidence_summary.tsv", emit: summary
    path "evidence_summary.md", emit: summary_markdown

    script:
    """
    python3 ${projectDir}/evidence/cli.py ${evidence} --summary evidence_summary.tsv --conflicts evidence_conflicts.tsv --report evidence_summary.md --mode ${params.mode}
    """

    stub:
    """
    printf 'variant_id\\ttotal_score\\tpositive_rows\\tnegative_rows\\tunresolved_rows\\teducational_category\\tstatus\\tnote\\nEDUCATIONAL_STUB_VARIANT\\t0\\t0\\t0\\t1\\tEDUCATIONAL_INDETERMINATE\\tSTUB\\tSTUB scoring only\\n' > evidence_summary.tsv
    printf '# STUB evidence summary\\n\\nNo biological or clinical interpretation is made.\\n' > evidence_summary.md
    """
}
