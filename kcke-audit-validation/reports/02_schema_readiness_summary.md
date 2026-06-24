# Schema Readiness Summary

- JSON files profiled: 34,232
- `source_unit_type` missing in 100.0%
- `is_semantic_chunk` missing in 100.0%
- `master/parent/unit` references missing in 100.0%
- `authority_code` present in 40.3%
- `paragraphs/segments` present in 78.5%
- `raw_text/content_text` present in 40.3%

## Interpretation
- `source_unit_type`, `is_semantic_chunk`, and traceability refs are blocking gaps for a later KG extraction pipeline unless they are derivable and enforced consistently.
- `authority_code` is a major gap because it controls source trust tiers and front-matter handling.
- Paragraph/segment preservation is source-type dependent and must be validated by sample.