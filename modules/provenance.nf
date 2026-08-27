process CAPTURE_PROVENANCE {
    tag "provenance"
    publishDir "${params.outdir}", mode: 'copy', overwrite: true

    input:
    path evidence

    output:
    path "provenance.txt", emit: provenance

    script:
    """
    python3 ${projectDir}/scripts/provenance.py ${evidence} ${params.mode} provenance.txt
    """

    stub:
    """
    printf 'mode=STUB\\nnetwork_downloads=false\\nprotected_patient_data=false\\nremote_content_execution=false\\nevidence_sha256=STUB\\n' > provenance.txt
    """
}
