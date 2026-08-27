process NORMALIZE_VARIANT {
    tag "${evidence.simpleName}"
    publishDir "${params.outdir}", mode: 'copy', overwrite: true

    input:
    path evidence

    output:
    path "normalized_evidence.tsv", emit: normalized

    script:
    """
    python3 ${projectDir}/scripts/normalize_variant.py ${evidence} normalized_evidence.tsv
    """

    stub:
    """
    printf 'variant_id\\tchromosome\\tposition\\treference\\talternate\\tassembly\\tgene\\ttranscript\\tcondition\\tevidence_code\\tstrength\\tdirection\\tclassification_context\\tsource_database\\tsource_record\\tsubmitter\\treview_status\\tassertion_criteria\\tevidence_date\\trationale\\tlicense\\tfixture_status\\nEDUCATIONAL_STUB_VARIANT\\t1\\t1\\tA\\tG\\tEDUCATIONAL_BUILD\\tEDUCATIONAL_GENE\\tEDUCATIONAL_TX\\tEDUCATIONAL_CONTEXT\\tPVS1\\tVERY_STRONG\\tUNSPECIFIED\\tEDUCATIONAL_CONTEXT\\tEDUCATIONAL_SOURCE\\tSTUB\\tSTUB\\tSTUB\\tSTUB\\t2026-08-27\\tSTUB normalization only\\tCC0-1.0\\tSTUB\\n' > normalized_evidence.tsv
    """
}
