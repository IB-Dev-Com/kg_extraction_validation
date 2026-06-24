# Final Structure Discovery Report

## 1. Executive summary

- The original repo looks like a compact authoring source: 3,728 files across 17 folders, dominated by large Markdown files and a few scripts.
- The extraction-ready repo looks like a decomposition target: 34,324 files across 45 folders, dominated by JSON units organized under `prose`, `verses`, `letters`, and `lectures`.
- Path-based categories suggest the extraction-ready repo is strongly source-type organized.

## 2. Folder layout overview

- Original top-level folders: `lectures-and-conversations`, `letters`, `scripts`, `sri-caitanya-caritamrta`, `srimad-bhagavatam`, plus standalone Markdown titles at repo root.
- Extraction-ready top-level folders: `lectures`, `letters`, `prose`, `verses`.

## 3. Total files/folders/size in each repo

| Repo | Files | Folders | Size | Max depth |
| --- | --- | --- | --- | --- |
| original | 3,728 | 17 | 118.5 MB | 3 |
| extraction_ready | 34,324 | 45 | 257.2 MB | 3 |

## 4. File extension distribution

| Repo | Top extensions |
| --- | --- |
| original | .md (3716), .py (8), [no_ext] (2), .jsonl (1), .sh (1) |
| extraction_ready | .json (34232), .txt (92) |

## 5. Top-level and second-level folder summaries

| Repo | Top-level leaders | Second-level leaders |
| --- | --- | --- |
| original | lectures-and-conversations (3651), letters (29), [root] (24), srimad-bhagavatam (11), scripts (10), sri-caitanya-caritamrta (3) | lectures-and-conversations/1976 (703), lectures-and-conversations/1975 (564), lectures-and-conversations/1974 (439), lectures-and-conversations/1973 (401), lectures-and-conversations/1972 (392), lectures-and-conversations/1977 (388) |
| extraction_ready | verses (20347), letters (6582), lectures (3834), prose (3561) | verses/CC (11359), verses/SB (8258), letters/1970-1974 (3133), letters/1975-1977 (1738), letters/1966-1969 (1584), prose/[file] (1398) |

## 6. Detected source-type categories

| Repo | Category counts |
| --- | --- |
| original | conversation (3651), letter (29), prose_book (20), book_with_verses (15), unknown (12), front_matter (1) |
| extraction_ready | book_with_verses (20347), letter (6582), lecture (3834), prose_book (3561) |

## 7. Original Markdown heading patterns

- Markdown files with front matter terms: 205 of 3,716.
- Markdown files with likely metadata tables: 3.
- Common pattern: one H1 title, occasional H2 structural sections, repeated H3 units for letters/front matter/sections.

## 8. Extraction-ready JSON schema patterns

- JSON files profiled: 34,232.
- With `source_unit_type`: 0.0%.
- With paragraph arrays: 67.6%.
- With parent/master/unit refs: 0.0%.
- `is_semantic_chunk`: true 0.0%, false 0.0%, missing 100.0%.

## 9. Extraction-ready filename patterns

- Prose filenames strongly suggest chapter and section slicing with `CODE_ChNNN_SNNN`.
- Verse filenames strongly suggest book/chapter/verse slicing with `CODE_CC_CC_VVV` style tokens.
- Letters and lectures are likely date-segmented, with some additional raw/segmented sub-structures.

## 10. Source-code mapping hypothesis

- See `source_code_mapping_hypothesis.md` for detailed mappings and examples.
- Shared codes likely include canonical abbreviations such as `SB`, `CC`, `BG`, `NOI`, `KRSNA`, and multiple prose-book codes.

## 11. Important structural observations

- The original repo mixes root-level standalone books with major multi-canto/multi-lila subtrees and dated correspondence/transcript subtrees.
- The extraction-ready repo appears normalized by source type first and source code second, which will make downstream validation more systematic.
- Original Markdown files are coarse-grained; extraction-ready JSON files are fine-grained.

## 12. Questions we need to answer before full validation

1. What is the intended one-to-many mapping between each original Markdown file and extraction-ready JSON units?
2. Are letters and lectures expected to preserve original yearly grouping, or only source identity and chronology?
3. Which JSON key sets are canonical versus exceptional?
4. Which source codes are authoritative when original filenames are slugs rather than abbreviations?

## 13. Recommended next-step validation strategy

1. Lock a source-code mapping table between original slugs/folders and extraction-ready codes.
2. Validate one representative sample per major source type and schema pattern before scaling to full repo comparison.
3. Compare expected unit counts per source after defining the validation grain for chapters, sections, verses, letters, and transcript segments.
4. Only then move to content alignment and extraction-quality checks.
