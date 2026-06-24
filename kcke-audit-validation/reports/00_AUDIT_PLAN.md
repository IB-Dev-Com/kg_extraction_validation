# Audit Plan

## 1. Source types to audit
- `verses`
- `prose`
- `letters`
- `lectures`

## 2. Sample sizes
- Books with verses: 10 BG, 10 SB, 10 CC, 5 ISO/NOI/LB if present
- Prose: 10 KRSNA, 5 ROP, 5 NOD, 5 LCFL, 5 random prose, plus front-matter examples
- Letters: 10 each from 1966-1969, 1970-1974, 1975-1977, plus 5 undated
- Lectures: 10 normal, 10 segmented, 10 raw/transcript edge cases

## 3. Validations
- Schema readiness from existing extraction-ready inventory/profile
- Source hierarchy on sampled extraction-ready files
- Original-to-extraction mapping on samples
- Text preservation on mapped samples
- Authority and front matter audit
- Narrative continuity audit for prose
- Severity scoring for all sample issues

## 4. Reports
- `01_source_code_mapping_review.md`
- `02_schema_readiness_summary.md`
- `03_schema_readiness_details.csv`
- `04_missing_field_by_source_type.csv`
- `05_sample_selection.csv`
- `06_sample_selection_summary.md`
- `07_sample_hierarchy_validation.csv`
- `08_sample_hierarchy_gap_summary.md`
- `09_sample_source_mapping.csv`
- `10_sample_mapping_failures.md`
- `11_sample_text_preservation.csv`
- `12_sample_text_preservation_examples.md`
- `13_authority_front_matter_audit.csv`
- `14_authority_front_matter_summary.md`
- `15_narrative_continuity_sample.csv`
- `16_narrative_continuity_examples.md`
- `17_gap_severity_register.csv`
- `18_gap_severity_summary.md`
- `FINAL_EXTRACTION_READY_GAP_ANALYSIS.md`
- `FINAL_EXECUTIVE_SUMMARY.md`
- `EXTRACTION_READY_CORRECTION_SPEC.md`

## 5. Status rules
- `PASS`: field or sample fully meets the required structural rule.
- `WARNING`: missing but derivable or non-blocking for the current grain.
- `FAIL`: required structure is absent or text preservation is materially degraded.
- `NEEDS_MANUAL_REVIEW`: mapping, authority, or front-matter classification cannot be resolved deterministically.

## 6. Decision rule
- The extraction-ready repo is only acceptable for KG extraction if the sample audit shows no critical source mapping failures and no critical authority/text-preservation failures.
