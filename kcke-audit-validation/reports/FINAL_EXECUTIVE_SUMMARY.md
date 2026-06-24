# Final Extraction-ready Gap Analysis

## Executive Summary
- The extraction-ready repo is structurally organized and useful as a source-unit layer, but the sample audit shows major metadata traceability gaps that are unsafe for direct KG extraction.
- Decision: **must fix before KG extraction**.

## Schema Readiness Findings
- `source_unit_type` is absent in the existing profile and must be added or derivable from folder rules.
- `is_semantic_chunk` is absent in the existing profile and should be explicitly set to `false` for extraction-ready source units.
- `master_source_ref` / `parent_file_ref` / `unit_file_ref` are not present in the existing profile and are a traceability blocker.

## Source-Type Findings
- Verses preserve rich verse-level text and purports but are missing explicit source-unit traceability fields.
- Prose has paragraph structure, but chapter/section continuity metadata and parent links need validation.
- Letters and lectures are usable as source families, but authority and ordering metadata need tightening.

## Mapping Findings
- Sample mappings: 145