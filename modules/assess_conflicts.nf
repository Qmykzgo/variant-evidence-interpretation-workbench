process ASSESS_CONFLICTS {
    tag "conflict-ledger"
    publishDir "${params.outdir}", mode: 'copy', overwrite: true

    input:
    path evidence

    output:
    path "conflicts.tsv", emit: conflicts

    script:
    """
    python3 ${projectDir}/scripts/assess_conflicts.py ${evidence} conflicts.tsv
    """

    stub:
    """
    printf 'variant_id\\tcategory\\tseverity\\tstate\\tdetail\\nEDUCATIONAL_STUB_VARIANT\\tfixture\\tINFO\\tSTUB\\tSTUB conflict assessment only\\n' > conflicts.tsv
    """
}
