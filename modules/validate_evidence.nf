process VALIDATE_EVIDENCE {
    tag "${evidence.simpleName}"
    publishDir "${params.outdir}", mode: 'copy', overwrite: true

    input:
    path evidence

    output:
    path "evidence.validated.tsv", emit: validated

    script:
    """
    python3 ${projectDir}/scripts/validate_evidence.py ${evidence}
    cp ${evidence} evidence.validated.tsv
    """

    stub:
    """
    printf 'variant_id\\tevidence_code\\tstrength\\tdirection\\tfixture_status\\nEDUCATIONAL_STUB_VARIANT\\tSTUB\\tNOT_APPLICABLE\\tUNSPECIFIED\\tSTUB\\n' > evidence.validated.tsv
    """
}
