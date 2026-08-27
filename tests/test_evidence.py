from evidence.core import EvidenceRecord, detect_conflicts, normalize_record, score_records


def record(code="PVS1", strength="VERY_STRONG", direction="SUPPORTS_PATHOGENIC", variant="EDUCATIONAL_VARIANT_001"):
    return EvidenceRecord(
        variant_id=variant, chromosome="chr1", position=100, reference="a", alternate="g",
        assembly="EDUCATIONAL_BUILD", gene="EDUCATIONAL_GENE", transcript="EDUCATIONAL_TX",
        condition="EDUCATIONAL_CONTEXT", evidence_code=code, strength=strength, direction=direction,
        classification_context="GERMLINE_MENDELIAN", source_database="EDUCATIONAL_SOURCE",
        source_record="EDU_RECORD", submitter="EDUCATIONAL_SUBMITTER", review_status="criteria provided, single submitter",
        assertion_criteria="EDUCATIONAL_RULES_V0", evidence_date="2026-08-27", rationale="STUB rationale",
        license="CC0-1.0", fixture_status="EDUCATIONAL_FIXTURE",
    )


def test_normalization_removes_chr_prefix_and_uppercases_alleles():
    normalized = normalize_record(record())
    assert normalized.chromosome == "1"
    assert normalized.reference == "A"
    assert normalized.alternate == "G"


def test_educational_score_is_visible_and_not_clinical():
    summary = score_records([record()])
    assert summary.total_score == 8
    assert summary.educational_category == "EDUCATIONAL_PATHOGENICITY_SUPPORT"
    assert summary.status == "EDUCATIONAL_SUMMARY_ONLY"


def test_unknown_or_unspecified_evidence_is_unresolved():
    summary = score_records([record(code="PP3", strength="SUPPORTING", direction="UNSPECIFIED")])
    assert summary.total_score == 0
    assert summary.unresolved_rows == 1
    assert summary.educational_category == "EDUCATIONAL_INDETERMINATE"


def test_opposing_directions_are_preserved_as_conflict():
    conflicts = detect_conflicts([record(), record(code="BS1", strength="STRONG", direction="SUPPORTS_BENIGN")])
    assert any(item["category"] == "evidence_direction" and item["state"] == "CONFLICTING" for item in conflicts)
