"""Auditable variant-evidence normalization and educational scoring."""

from .core import EvidenceRecord, EvidenceScore, detect_conflicts, normalize_record, score_records

__all__ = ["EvidenceRecord", "EvidenceScore", "detect_conflicts", "normalize_record", "score_records"]
