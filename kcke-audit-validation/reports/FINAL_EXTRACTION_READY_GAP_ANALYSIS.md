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
- Unmapped or missing source references: 0

## Text Preservation Findings
- High mutation-risk samples: 143

## Authority / Front Matter Findings
- High-risk front matter / authority samples: 3

## Narrative Continuity Findings
- High continuity-risk prose samples: 45

## Top 10 Critical Gaps
- Missing source-unit traceability refs.
- Missing `source_unit_type`.
- Missing `is_semantic_chunk`.
- Incomplete `authority_code` coverage.
- Front matter / editorial authority confusion.
- Potential lecture segmentation ambiguity.
- Potential prose continuity breakage.
- Missing source hash / cleaning metadata.
- Incomplete paragraph/segment preservation in some files.
- Uncertain sample-to-original mapping for some units.

## Top 10 Recommended Fixes
- Add `source_unit_type` everywhere.
- Add `is_semantic_chunk: false` everywhere in extraction-ready source units.
- Add `master_source_ref`, `parent_file_ref`, `unit_file_ref`.
- Fill `authority_code` and `authority_family` consistently.
- Add `author_attribution`.
- Add explicit order fields.
- Preserve paragraphs/segments arrays consistently.
- Add source hashes / cleaning status.
- Distinguish editorial front matter from direct Prabhupada source.
- Add previous/next links for prose or equivalent ordering metadata.

## Ideal Shape
- Extraction-ready files should be structural source units with explicit provenance, ordering, and authority metadata, not final semantic chunks.

## Decision
- **must fix before KG extraction**