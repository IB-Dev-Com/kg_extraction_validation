# KCKE Extraction-Ready Source Files — Gap Analysis and Correction Specification

**Purpose:** Partner-facing report explaining whether the current extraction-ready files are ready for KCKE Knowledge Graph extraction, what gaps were found, and how each source type should be structured before LLM/KG extraction begins.

**Based on uploaded audit outputs:** `00_AUDIT_PLAN.md`, `02_schema_readiness_summary.md`, `07_sample_hierarchy_validation.csv`, `09_sample_source_mapping.csv`, `11_sample_text_preservation.csv`, `13_authority_front_matter_audit.csv`, and `FINAL_EXTRACTION_READY_GAP_ANALYSIS.md`.

**Important limitation:** This report is based on the current sample-mode audit plus schema profiling. It is sufficient to define the repair specification. A full schema pass may refine exact counts, but the blocking pattern is already clear.

---

## 1. Executive Decision

The extraction-ready repository is **organized and useful as a preliminary source-unit layer**, but it is **not yet ready for KG extraction**.

**Decision:** `MUST FIX BEFORE KG EXTRACTION`

Reason: the files often contain useful source text, but they do not consistently preserve the minimum metadata needed for reliable downstream LLM extraction, exact quotation, Neo4j import, authority filtering, and audit traceability.

In practical terms:

- The extraction-ready work should **not be discarded**.
- It can likely be repaired by adding metadata and normalizing schemas.
- It should **not yet be used for paid KG extraction at scale** until the mandatory structural fields are added.

---

## 2. What the Audit Found

### 2.1 Repository-level structure

The original repository is compact and source-oriented. It contains large Markdown source files, dated letter compilations, and year-based lecture/conversation files.

The extraction-ready repository is much more granular and source-type-oriented. It is organized mainly into:

- `verses`
- `prose`
- `letters`
- `lectures`

This organization is good. The issue is not the folder structure. The issue is that the individual JSON files do not yet carry enough explicit metadata and traceability.

### 2.2 Audit sample size and mapping result

| Sample category | Files sampled |
| --- | --- |
| books_with_verses | 45 |
| prose | 35 |
| letters | 35 |
| lectures | 10 |
| lectures_segmented | 10 |
| lectures_raw | 10 |

Mapping result from 145 sampled files:

| Mapping status | Count |
| --- | --- |
| mapped_exact | 123 |
| mapped_probable | 21 |
| mapped_ambiguous | 1 |

This means the broad source-code mapping is promising. However, it mostly maps extraction-ready units back to large original files, not always to precise original source spans. That becomes a problem for exact audit and quotation.

---

## 3. Core Blocking Gaps

The schema profile reported:

- JSON files profiled: **34,232**
- `source_unit_type` missing in **100.0%**
- `is_semantic_chunk` missing in **100.0%**
- `master_source_ref` / `parent_file_ref` / `unit_file_ref` missing in **100.0%**
- `authority_code` present in only **40.3%**
- `paragraphs/segments` present in **78.5%**
- `raw_text/content_text` present in **40.3%**

From the 145-file sample hierarchy audit:

| Field | Present in sample | Present % | Assessment |
| --- | --- | --- | --- |
| source_unit_id | 10 | 6.9% | Missing/weak |
| source_unit_type | 0 | 0.0% | Missing/weak |
| is_semantic_chunk | 0 | 0.0% | Missing/weak |
| master_source_ref | 0 | 0.0% | Missing/weak |
| parent_file_ref | 0 | 0.0% | Missing/weak |
| unit_file_ref | 0 | 0.0% | Missing/weak |
| source_path_or_ref | 135 | 93.1% | Mostly present |
| authority_code | 80 | 55.2% | Missing/weak |
| authority_family | 80 | 55.2% | Missing/weak |
| author_attribution | 0 | 0.0% | Missing/weak |
| source_type_or_content_type | 45 | 31.0% | Missing/weak |
| raw_text_or_equiv | 125 | 86.2% | Missing/weak |
| paragraphs_or_segments | 94 | 64.8% | Missing/weak |
| sequence_index | 80 | 55.2% | Missing/weak |
| source_cleaning_status | 0 | 0.0% | Missing/weak |
| input_file_hash_or_source_hash | 0 | 0.0% | Missing/weak |

### Interpretation

The extraction-ready files are not yet self-describing. Much of the needed information may be derivable from folder names or filenames, but for KG extraction we should not rely only on implicit conventions.

The partner should explicitly add these fields to every extraction-ready JSON file:

1. `source_unit_type`
2. `is_semantic_chunk: false`
3. `master_source_ref`
4. `parent_file_ref`
5. `unit_file_ref`
6. `source_unit_id`
7. `authority_code`
8. `authority_family`
9. `author_attribution`
10. `source_cleaning_status`
11. `input_file_hash` or equivalent source checksum
12. `sequence_index` / ordering field
13. paragraph/segment arrays where applicable

---

## 4. Why These Gaps Matter

### 4.1 Missing `source_unit_type`

Without `source_unit_type`, the downstream system does not know whether a file is a verse unit, prose section, letter, lecture, lecture segment, raw transcript, front matter, editorial note, or other source unit. This affects which extraction prompt is used and how the file is validated.

### 4.2 Missing `is_semantic_chunk`

At this stage, these files should be structural source units, not final semantic chunks. Therefore every extraction-ready file should explicitly say:

```json
"is_semantic_chunk": false
```

The LLM will later create semantic chunks, claims, concepts, stories, process chains, instructions, and relationships. If this distinction is not explicit, the system may wrongly treat paragraph/section files as final KG idea chunks.

### 4.3 Missing master/parent/unit references

Every extraction-ready file should point back to the master original source, the parent source file/chapter/letter/lecture, and the exact extraction-ready unit file. Without this, we cannot audit the KG extraction later.

### 4.4 Incomplete authority metadata

Authority controls how the source can be used. The extraction-ready files cannot safely support Siddhanta validation unless authority metadata is present and correct. Some files use broad values like `1`, while the KCKE authority model requires explicit codes such as `P0A`, `P0B`, `P0C`, `P0D`, `D2`, and `D3`.

### 4.5 Text preservation risk

The sample text-preservation report says:

| Exact match | Count |
| --- | --- |
| no | 132 |
| yes | 13 |

Source mutation risk:

| Source mutation risk | Count |
| --- | --- |
| high | 143 |
| medium | 2 |

All 145 samples were marked with the comment: `subset or unit split likely`.

This does not necessarily mean all source text is wrong. It means the current extraction-ready units are smaller than the mapped original source files, but the JSON lacks precise source spans. Therefore the validator cannot confirm exact preservation at the required level.

**Correction:** add exact source-span references: parent source file, section/chapter ID, paragraph ID, and character offsets where possible.

---

## 5. Source-Type-Wise Findings

| Category | Samples | authority_code | paragraphs/segments | raw text | sequence index | source path/ref |
| --- | --- | --- | --- | --- | --- | --- |
| books_with_verses | 45 | 0% | 100% | 100% | 100% | 100% |
| prose | 35 | 100% | 83% | 100% | 100% | 100% |
| letters | 35 | 100% | 0% | 100% | 0% | 100% |
| lectures | 10 | 100% | 100% | 100% | 0% | 100% |
| lectures_segmented | 10 | 0% | 100% | 0% | 0% | 100% |
| lectures_raw | 10 | 0% | 0% | 0% | 0% | 0% |

### 5.1 Books with verses

Current strength: verse files appear to preserve rich verse-level material such as raw text, purport fields, and order fields.

Main gaps:

- no `source_unit_type`
- no `is_semantic_chunk`
- no `master_source_ref`, `parent_file_ref`, `unit_file_ref`
- authority code often missing or too generic
- missing author attribution
- missing source hash / cleaning status

Required correction: each verse JSON must explicitly represent one complete verse source unit and preserve Sanskrit, diacritics, synonyms, translation, purport, and purport paragraphs.

### 5.2 Prose books

Current strength: many prose files have content text, paragraph arrays, sequence fields, and authority metadata.

Main gaps:

- prose files still lack master/parent/unit references
- no explicit `source_unit_type`
- no explicit `is_semantic_chunk`
- no author attribution
- story continuity is risky without previous/next links
- chapter/section titles must be consistently extracted from Markdown structure
- front matter must be separated from main content

Special risk: Kṛṣṇa Book and other narrative prose texts should not be split so small that story flow is lost.

### 5.3 Letters

Current strength: letters are organized by date range and many fields appear usable.

Main gaps:

- authority metadata must be explicit and standardized as `P0D`
- author attribution missing in sample
- source-unit type missing
- traceability refs missing
- paragraph array preservation must be verified
- full letter should remain one source unit where possible

Important: it is okay not to infer deep context now. LLM will do that later. But the letter metadata must be structurally preserved.

### 5.4 Lectures

Current strength: lectures are separated into lecture families, including year-based, segmented, and raw variants.

Main gaps:

- raw lecture `.txt` files have almost no extraction-ready metadata
- segmented lecture JSON files have unstable authority/front-matter behavior in sample
- source-unit type missing
- lecture type and speaker identity must be explicit
- transcript order and offsets need to be stable
- segmented lectures must point back to the full lecture parent

Important: transcript-first processing is acceptable. Timestamps can be added later. But stable segment ID, sequence order, parent lecture reference, and transcript offsets must be preserved.

---

## 6. Authority and Front-Matter Findings

The sample audit found:

| Front matter detected | Count |
| --- | --- |
| no | 125 |
| yes | 20 |

Front matter risk:

| Front matter risk | Count |
| --- | --- |
| low | 142 |
| high | 3 |

High-risk examples in the sample:

| Sample ID | Authority code | Notes |
| --- | --- | --- |
| lecture_segmented_LEC_02 |  | front matter or editorial material |
| lecture_segmented_LEC_03 |  | front matter or editorial material |
| lecture_segmented_LEC_04 |  | front matter or editorial material |

### Required authority rule

Do not assign authority based only on the book or folder. Assign it based on author attribution and source type.

| Source | Correct authority code |
|---|---|
| Śrīla Prabhupāda book translation/purport/authored introduction/preface | `P0A` |
| Śrīla Prabhupāda lecture/class | `P0B` |
| Śrīla Prabhupāda conversation/morning walk/interview | `P0C` |
| Śrīla Prabhupāda letter | `P0D` |
| Śrīla Prabhupāda article/essay/BTG writing | `P0E` |
| Editor/publisher/institutional front matter | `D3` or contextual/editorial |
| Biography/memory | `D2` |
| AI/generated summary | `G1`, not authority |

Front matter such as `About This Book`, `Words from Apple`, editor notes, publisher notes, metadata tables, and generated summaries must not be treated as `P0A` unless authored by Śrīla Prabhupāda.

---

## 7. What an Extraction-Ready JSON Should Mean

An extraction-ready JSON is a **structural source unit**.

It is not a final semantic chunk, final KG node, LLM claim extraction, relationship extraction, or interpretation.

It should preserve source identity, source hierarchy, raw text, paragraph or segment boundaries, sequence order, source provenance, authority metadata, and reconstruction ability.

The LLM should later create semantic content from this structural source unit.

---

## 8. Mandatory Common JSON Fields

Every extraction-ready JSON file should include the following common block.

```json
{
  "source_unit_id": "stable_unique_id",
  "source_unit_type": "book_verse | prose_section | letter | lecture | lecture_segment | conversation | front_matter | image | video | biography_memory",
  "is_semantic_chunk": false,
  "source_family": "verses | prose | letters | lectures | conversations | media",
  "source_code": "BG | SB | CC | KRSNA | ROP | LET | LEC | ...",
  "source_title": "Human-readable source title",
  "author_attribution": "A.C. Bhaktivedanta Swami Prabhupada | editor | publisher | disciple | unknown",
  "authority_code": "P0A | P0B | P0C | P0D | P0E | D2 | D3 | G1 | ...",
  "authority_family": "SRILA_PRABHUPADA_PRIMARY | SECONDARY_CONTEXTUAL | EDITORIAL | AI_GENERATED",
  "can_define_siddhanta": true,
  "can_support_siddhanta": true,
  "context_sensitivity": "low | medium | high | very_high",
  "master_source_ref": {
    "repo": "vedabase-original-main",
    "relative_path": "path/to/original.md",
    "source_hash": "sha256_if_available"
  },
  "parent_file_ref": {
    "relative_path": "path/to/parent/original.md",
    "parent_unit_id": "chapter_or_letter_or_lecture_id"
  },
  "unit_file_ref": {
    "repo": "extraction-ready",
    "relative_path": "path/to/current/file.json",
    "unit_hash": "sha256_if_available"
  },
  "source_cleaning_status": "cleaned | needs_review | generated_summary_detected | uncertain",
  "sequence_index": 1,
  "previous_unit_id": "previous_id_or_null",
  "next_unit_id": "next_id_or_null"
}
```

---

## 9. Reference Structures by Source Type

### 9.1 Books with verses

```json
{
  "source_unit_id": "BG_2_13",
  "source_unit_type": "book_verse",
  "is_semantic_chunk": false,
  "source_family": "verses",
  "source_code": "BG",
  "book_title": "Bhagavad-gita As It Is",
  "chapter_number": 2,
  "chapter_title": "Contents of the Gita Summarized",
  "verse_number": "13",
  "verse_ref": "BG 2.13",
  "authority_code": "P0A",
  "author_attribution": "A.C. Bhaktivedanta Swami Prabhupada",
  "sanskrit_text": "...",
  "iast_text": "...",
  "synonyms_text": "...",
  "translation_text": "...",
  "purport_text": "...",
  "purport_paragraphs": [
    {
      "paragraph_id": "BG_2_13_PURPORT_P001",
      "paragraph_index": 1,
      "text": "...",
      "char_start": 0,
      "char_end": 500
    }
  ],
  "master_source_ref": {"relative_path": "bhagavad-gita-as-it-is.md"},
  "parent_file_ref": {"parent_unit_id": "BG_Chapter_2"},
  "unit_file_ref": {"relative_path": "verses/BG/BG_02_13.json"},
  "sequence_index": 213,
  "source_cleaning_status": "cleaned"
}
```

Additional rule: every synonym line must be preserved exactly. Do not merge Sanskrit word meanings at this stage.

### 9.2 Prose section file

```json
{
  "source_unit_id": "KRSNA_Ch001_S001",
  "source_unit_type": "prose_section",
  "is_semantic_chunk": false,
  "source_family": "prose",
  "source_code": "KRSNA",
  "book_title": "Krsna, the Supreme Personality of Godhead",
  "chapter_number": 1,
  "chapter_title": "Advent of Lord Krsna",
  "section_number": 1,
  "section_title": "Advent of Lord Krsna",
  "authority_code": "P0A",
  "author_attribution": "A.C. Bhaktivedanta Swami Prabhupada",
  "content_text": "...",
  "paragraphs": [
    {
      "paragraph_id": "KRSNA_Ch001_S001_P001",
      "paragraph_index": 1,
      "text": "...",
      "char_start": 0,
      "char_end": 800
    }
  ],
  "master_source_ref": {"relative_path": "krsna-the-supreme-personality-of-godhead.md"},
  "parent_file_ref": {"parent_unit_id": "KRSNA_Ch001"},
  "unit_file_ref": {"relative_path": "prose/KRSNA/KRSNA_Ch001_S001.json"},
  "sequence_index": 1,
  "previous_unit_id": null,
  "next_unit_id": "KRSNA_Ch001_S002",
  "source_cleaning_status": "cleaned"
}
```

Prose rule: if the original Markdown has `### 1` followed by `1. Advent of Lord Kṛṣṇa`, then `chapter_title` must not be blank.

### 9.3 Front matter file

```json
{
  "source_unit_id": "ROP_AboutThisBook",
  "source_unit_type": "front_matter",
  "is_semantic_chunk": false,
  "source_family": "prose",
  "source_code": "ROP",
  "section_type": "about_this_book | preface | introduction | foreword | publisher_note | editor_note | metadata_table",
  "section_title": "About This Book",
  "author_attribution": "editor_or_publisher_or_unknown",
  "authority_code": "D3",
  "authority_family": "EDITORIAL_CONTEXTUAL",
  "can_define_siddhanta": false,
  "can_support_siddhanta": false,
  "context_sensitivity": "high",
  "content_text": "...",
  "master_source_ref": {"relative_path": "reservoir-of-pleasure.md"},
  "unit_file_ref": {"relative_path": "prose/ROP/ROP_AboutThisBook.json"},
  "source_cleaning_status": "needs_authority_review"
}
```

Front matter rule: `P0A` is allowed only if the section is directly authored by Śrīla Prabhupāda.

### 9.4 Letter file

```json
{
  "source_unit_id": "LET_1972_0001",
  "source_unit_type": "letter",
  "is_semantic_chunk": false,
  "source_family": "letters",
  "source_code": "LET",
  "letter_id": "LET_1972_0001",
  "year": 1972,
  "date_raw": "...",
  "location": "...",
  "sender": "A.C. Bhaktivedanta Swami Prabhupada",
  "recipient": "...",
  "recipient_raw": "...",
  "authority_code": "P0D",
  "authority_family": "SRILA_PRABHUPADA_PRIMARY",
  "context_sensitivity": "high",
  "can_define_siddhanta": false,
  "can_support_siddhanta": true,
  "letter_text": "...",
  "paragraphs": [
    {
      "paragraph_id": "LET_1972_0001_P001",
      "paragraph_index": 1,
      "text": "..."
    }
  ],
  "master_source_ref": {"relative_path": "letters/1972.md"},
  "unit_file_ref": {"relative_path": "letters/1970-1974/LET_1972_0001.json"},
  "sequence_index": 1,
  "source_cleaning_status": "cleaned"
}
```

Letter rule: do not infer deep context now. Preserve the whole letter and its metadata. LLM will extract instructions and context later.

### 9.5 Lecture file

```json
{
  "source_unit_id": "LEC_1966_660302BG_NEWYORK",
  "source_unit_type": "lecture",
  "is_semantic_chunk": false,
  "source_family": "lectures",
  "source_code": "LEC",
  "lecture_id": "660302BG_NEWYORK",
  "title": "Lecture on Bhagavad-gita 2.7-11",
  "year": 1966,
  "date_raw": "1966-03-02",
  "location": "New York",
  "speaker": "A.C. Bhaktivedanta Swami Prabhupada",
  "authority_code": "P0B",
  "authority_family": "SRILA_PRABHUPADA_PRIMARY",
  "lecture_type": "Bhagavad-gita lecture",
  "content_text": "...",
  "segments": [
    {
      "segment_id": "LEC_1966_660302BG_NEWYORK_SEG001",
      "segment_index": 1,
      "text": "...",
      "transcript_char_start": 0,
      "transcript_char_end": 1200,
      "timestamp_start": null,
      "timestamp_end": null
    }
  ],
  "master_source_ref": {"relative_path": "lectures-and-conversations/1966/660302bg-new-york.md"},
  "unit_file_ref": {"relative_path": "lectures/1966/LEC_1966_660302bg-new-york.json"},
  "source_cleaning_status": "cleaned"
}
```

Lecture rule: timestamp may be added later, but segment order and transcript offsets should be stable now.

### 9.6 Lecture segment file

```json
{
  "source_unit_id": "LEC_1966_660302BG_NEWYORK_SEG001",
  "source_unit_type": "lecture_segment",
  "is_semantic_chunk": false,
  "source_family": "lectures",
  "source_code": "LEC",
  "parent_lecture_id": "LEC_1966_660302BG_NEWYORK",
  "segment_index": 1,
  "speaker": "A.C. Bhaktivedanta Swami Prabhupada",
  "authority_code": "P0B",
  "content_text": "...",
  "transcript_char_start": 0,
  "transcript_char_end": 1200,
  "timestamp_start": null,
  "timestamp_end": null,
  "master_source_ref": {"relative_path": "lectures-and-conversations/1966/660302bg-new-york.md"},
  "parent_file_ref": {"parent_unit_id": "LEC_1966_660302BG_NEWYORK"},
  "unit_file_ref": {"relative_path": "lectures/segmented/660302_BG_02_07_NEWYOR.json"},
  "source_cleaning_status": "cleaned"
}
```

Lecture segment rule: a segment can be an extraction-ready source unit, but it must point back to the full lecture.

---

## 10. Corrective Actions Required Before KG Extraction

### Mandatory corrections

1. Add `source_unit_type` to every JSON file.
2. Add `is_semantic_chunk: false` to every extraction-ready JSON file.
3. Add `master_source_ref`, `parent_file_ref`, and `unit_file_ref`.
4. Add or normalize `source_unit_id`.
5. Add `author_attribution`.
6. Normalize `authority_code` and `authority_family`.
7. Add `source_cleaning_status`.
8. Add source hashes/checksums.
9. Ensure paragraphs/segments arrays are present where source type requires them.
10. Add previous/next links or equivalent ordering for prose/narrative material.

### Recommended corrections

1. Add `can_define_siddhanta`, `can_support_siddhanta`, and `context_sensitivity`.
2. Add local original path plus canonical source URL.
3. Add char offsets for exact traceability.
4. Add `section_type` for front matter.
5. Add full source-code mapping table.
6. Add validation report per file after repair.

---

## 11. What Can Be Used Now vs What Must Wait

| Source family | Current usability | Condition before KG extraction |
|---|---|---|
| Verses | Partially usable | Add metadata/authority/traceability before LLM extraction |
| Prose | Partially usable | Add continuity, parent refs, titles, authority checks |
| Letters | Partially usable | Add `source_unit_type`, `P0D`, sender/recipient/date/place consistency |
| Lectures | Not fully ready | Need stable parent/segment model and authority/speaker metadata |
| Lecture raw TXT | Not ready | Must be converted into structured JSON units first |
| Front matter | Risky | Must classify by author attribution before use |

---

## 12. Recommended Repair Workflow

### Step 1 — Schema repair script

Create a deterministic script that reads existing extraction-ready files and adds fields derivable from folder path, filename pattern, source-code map, original Markdown path, current JSON fields, and source type rules.

### Step 2 — Authority normalization

Apply authority rules:

- verses/prose authored by Śrīla Prabhupāda → `P0A`
- lectures → `P0B`
- conversations/morning walks → `P0C`
- letters → `P0D`
- editorial/front matter → `D3` / contextual
- biography/memory → `D2`

### Step 3 — Source traceability repair

Add master original source path, parent file reference, extraction-ready unit path, file hashes, paragraph IDs, sequence indexes, and previous/next unit links where possible.

### Step 4 — Re-run audit

After repair, re-run the validation audit and expect:

- `source_unit_type`: 100% present
- `is_semantic_chunk`: 100% present and false
- `master/parent/unit refs`: 100% present
- `authority_code`: 100% present or intentionally marked `needs_review`
- paragraph/segment preservation: source-type appropriate

### Step 5 — Only then start KG extraction

Once structural readiness passes, run LLM KG extraction.

---

## 13. Final Message to Partner Team

The extraction-ready repository is a useful start. The source-type folder organization and fine-grained unitization are helpful. However, the current files are missing essential metadata required for KG extraction, especially source-unit type, semantic-chunk flag, source traceability references, authority metadata, and source cleaning status.

The current repo should be treated as a **preliminary source-unit layer**, not final extraction-ready KG input.

Before paid LLM extraction begins, please repair the JSON schemas according to the source-type reference structures above. Once this is done, we can re-run a deterministic audit and then proceed safely to KG extraction.

---

## 14. Partner Acceptance Checklist

A source file is acceptable for KG extraction only if:

```text
[ ] source_unit_id present
[ ] source_unit_type present
[ ] is_semantic_chunk = false
[ ] master_source_ref present
[ ] parent_file_ref present where applicable
[ ] unit_file_ref present
[ ] authority_code present
[ ] authority_family present
[ ] author_attribution present or explicitly unknown
[ ] raw/source text present
[ ] paragraphs/segments present where needed
[ ] sequence_index present
[ ] source_cleaning_status present
[ ] source hash or input file hash present
[ ] front matter correctly classified
[ ] prose/narrative continuity preserved
[ ] lecture segments point to parent lecture
[ ] letters preserve sender/recipient/date/place where available
[ ] verses preserve Sanskrit/IAST/synonyms/translation/purport where present
```

If these are not satisfied, the file should remain in `NEEDS_REPAIR` status and should not be passed to KG extraction.
