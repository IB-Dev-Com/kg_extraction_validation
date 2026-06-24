# Extraction-ready Schema Summary

## Summary Metrics

| Metric | Value |
| --- | --- |
| Total JSON files profiled | 34,232 |
| Files with source_unit_type | 0.0% |
| Files with authority_code | 40.3% |
| Files with paragraphs array | 67.6% |
| Files with raw_text/content_text | 80.5% |
| Files with parent/master/unit references | 0.0% |
| is_semantic_chunk = true | 0.0% |
| is_semantic_chunk = false | 0.0% |
| is_semantic_chunk missing | 100.0% |

## Most Common Key Sets

| Top-level keys | Files |
| --- | --- |
| book_code | book_title | chapter | lila | purport_full | purport_paragraphs | source_edition | source_url | synonyms | synonyms_text | tier | translation | verse_id | verse_num | verse_ref | verse_text | verse_text_devanagari | 11,359 |
| book_code | book_title | canto | chapter | purport_full | purport_paragraphs | source_edition | source_url | synonyms | synonyms_text | tier | translation | verse_id | verse_num | verse_ref | verse_text | verse_text_devanagari | 8,258 |
| authority_code | authority_family | content_type | date_raw | letter_id | letter_text | location | recipient | recipient_raw | source_filename | source_url | tier | word_count | year | 6,582 |
| audio_file | authority_code | authority_family | content_text | content_type | date_raw | lecture_id | lecture_type | location | segment_count | segments | source_filename | source_url | tier | title | total_word_count | year | 3,651 |
| authority_code | authority_family | book_code | book_title | chapter_code | chapter_num | chapter_title | content_text | paragraph_count | paragraphs | section_id | section_num | section_title | source_edition | source_url | tier | word_count | 2,796 |
| authority_code | authority_family | book_code | book_title | chapter_code | chapter_num | chapter_title | content_text | section_id | section_num | section_title | source_edition | source_url | tier | word_count | 765 |
| chapter | purport_full | purport_paragraphs | source_edition | source_url | synonyms | synonyms_text | tier | translation | verse_id | verse_num | verse_text | verse_text_devanagari | verse_text_legacy | 653 |
| lecture | segments | total_segments | total_words | 91 |
| book_code | book_title | purport_full | purport_paragraphs | source_edition | source_url | synonyms | synonyms_text | tier | translation | verse_id | verse_num | verse_ref | verse_text | verse_text_devanagari | 77 |

## Top 20 Unusual Schema Patterns

_No data._

## Sample Files for Major Schema Patterns

### Pattern (11,359 files)

`book_code | book_title | chapter | lila | purport_full | purport_paragraphs | source_edition | source_url | synonyms | synonyms_text | tier | translation | verse_id | verse_num | verse_ref | verse_text | verse_text_devanagari`

- `verses/CC/CC_Adi_01_001.json`
- `verses/CC/CC_Adi_01_002.json`
- `verses/CC/CC_Adi_01_003.json`
- `verses/CC/CC_Adi_01_004.json`
- `verses/CC/CC_Adi_01_005.json`
- `verses/CC/CC_Adi_01_006.json`
- `verses/CC/CC_Adi_01_007.json`
- `verses/CC/CC_Adi_01_008.json`
- `verses/CC/CC_Adi_01_009.json`
- `verses/CC/CC_Adi_01_010.json`
- `verses/CC/CC_Adi_01_011.json`
- `verses/CC/CC_Adi_01_012.json`
- `verses/CC/CC_Adi_01_013.json`
- `verses/CC/CC_Adi_01_014.json`
- `verses/CC/CC_Adi_01_015.json`
- `verses/CC/CC_Adi_01_016.json`
- `verses/CC/CC_Adi_01_017.json`
- `verses/CC/CC_Adi_01_018.json`
- `verses/CC/CC_Adi_01_019.json`
- `verses/CC/CC_Adi_01_020.json`

### Pattern (8,258 files)

`book_code | book_title | canto | chapter | purport_full | purport_paragraphs | source_edition | source_url | synonyms | synonyms_text | tier | translation | verse_id | verse_num | verse_ref | verse_text | verse_text_devanagari`

- `verses/SB/SB_10_01_001.json`
- `verses/SB/SB_10_01_002.json`
- `verses/SB/SB_10_01_003.json`
- `verses/SB/SB_10_01_004.json`
- `verses/SB/SB_10_01_005.json`
- `verses/SB/SB_10_01_008.json`
- `verses/SB/SB_10_01_009.json`
- `verses/SB/SB_10_01_010.json`
- `verses/SB/SB_10_01_011.json`
- `verses/SB/SB_10_01_012.json`
- `verses/SB/SB_10_01_013.json`
- `verses/SB/SB_10_01_014.json`
- `verses/SB/SB_10_01_015.json`
- `verses/SB/SB_10_01_016.json`
- `verses/SB/SB_10_01_017.json`
- `verses/SB/SB_10_01_018.json`
- `verses/SB/SB_10_01_019.json`
- `verses/SB/SB_10_01_020.json`
- `verses/SB/SB_10_01_021.json`
- `verses/SB/SB_10_01_022.json`

### Pattern (6,582 files)

`authority_code | authority_family | content_type | date_raw | letter_id | letter_text | location | recipient | recipient_raw | source_filename | source_url | tier | word_count | year`

- `letters/1966-1969/LET_1966_0001.json`
- `letters/1966-1969/LET_1966_0002.json`
- `letters/1966-1969/LET_1966_0003.json`
- `letters/1966-1969/LET_1966_0004.json`
- `letters/1966-1969/LET_1966_0005.json`
- `letters/1966-1969/LET_1966_0006.json`
- `letters/1966-1969/LET_1966_0007.json`
- `letters/1966-1969/LET_1966_0008.json`
- `letters/1966-1969/LET_1966_0009.json`
- `letters/1966-1969/LET_1966_0010.json`
- `letters/1966-1969/LET_1966_0011.json`
- `letters/1966-1969/LET_1966_0012.json`
- `letters/1966-1969/LET_1966_0013.json`
- `letters/1966-1969/LET_1966_0014.json`
- `letters/1966-1969/LET_1966_0015.json`
- `letters/1966-1969/LET_1966_0016.json`
- `letters/1966-1969/LET_1966_0017.json`
- `letters/1966-1969/LET_1966_0018.json`
- `letters/1966-1969/LET_1966_0019.json`
- `letters/1966-1969/LET_1966_0020.json`

### Pattern (3,651 files)

`audio_file | authority_code | authority_family | content_text | content_type | date_raw | lecture_id | lecture_type | location | segment_count | segments | source_filename | source_url | tier | title | total_word_count | year`

- `lectures/1966/LEC_1966_660000ccny.json`
- `lectures/1966/LEC_1966_660219bg-new-york.json`
- `lectures/1966/LEC_1966_660302bg-new-york.json`
- `lectures/1966/LEC_1966_660304bg-new-york.json`
- `lectures/1966/LEC_1966_660307bg-new-york.json`
- `lectures/1966/LEC_1966_660309bg-new-york.json`
- `lectures/1966/LEC_1966_660311bg-new-york.json`
- `lectures/1966/LEC_1966_660325bg-new-york.json`
- `lectures/1966/LEC_1966_660328bg-new-york.json`
- `lectures/1966/LEC_1966_660330pu-new-york.json`
- `lectures/1966/LEC_1966_660401bg-new-york.json`
- `lectures/1966/LEC_1966_660405bg-new-york.json`
- `lectures/1966/LEC_1966_660406bg-new-york.json`
- `lectures/1966/LEC_1966_660408bg-new-york.json`
- `lectures/1966/LEC_1966_660413bg-new-york.json`
- `lectures/1966/LEC_1966_660415bg-new-york.json`
- `lectures/1966/LEC_1966_660418bg-new-york.json`
- `lectures/1966/LEC_1966_660520bg-new-york.json`
- `lectures/1966/LEC_1966_660523bg-new-york.json`
- `lectures/1966/LEC_1966_660525bg-new-york.json`

### Pattern (2,796 files)

`authority_code | authority_family | book_code | book_title | chapter_code | chapter_num | chapter_title | content_text | paragraph_count | paragraphs | section_id | section_num | section_title | source_edition | source_url | tier | word_count`

- `prose/BBD_Ch001_S001.json`
- `prose/BBD_Ch001_S002.json`
- `prose/BBD_Ch001_S003.json`
- `prose/BBD_Ch001_S004.json`
- `prose/BBD_Ch001_S005.json`
- `prose/BBD_Ch001_S006.json`
- `prose/BBD_Ch001_S007.json`
- `prose/BBD_Ch002_S001.json`
- `prose/BBD_Ch002_S002.json`
- `prose/BBD_Ch002_S003.json`
- `prose/BBD_Ch002_S004.json`
- `prose/BBD_Ch002_S005.json`
- `prose/BBD_Ch002_S006.json`
- `prose/BBD_Ch002_S007.json`
- `prose/BBD_Ch003_S001.json`
- `prose/BBD_Ch003_S002.json`
- `prose/BBD_Ch003_S003.json`
- `prose/BBD_Ch003_S004.json`
- `prose/BBD_Ch003_S005.json`
- `prose/BBD_Ch004_S001.json`

### Pattern (765 files)

`authority_code | authority_family | book_code | book_title | chapter_code | chapter_num | chapter_title | content_text | section_id | section_num | section_title | source_edition | source_url | tier | word_count`

- `prose/EJOP/EJOP_Ch001_S013.json`
- `prose/EJOP/EJOP_Ch001_S014.json`
- `prose/EJOP/EJOP_Ch001_S015.json`
- `prose/EJOP/EJOP_Ch001_S016.json`
- `prose/EJOP/EJOP_Ch001_S017.json`
- `prose/EJOP/EJOP_Ch001_S018.json`
- `prose/EJOP/EJOP_Ch001_S019.json`
- `prose/EJOP/EJOP_Ch001_S020.json`
- `prose/EJOP/EJOP_Ch001_S021.json`
- `prose/EJOP/EJOP_Ch001_S022.json`
- `prose/EJOP/EJOP_Ch001_S023.json`
- `prose/EJOP/EJOP_Ch001_S024.json`
- `prose/EJOP/EJOP_Ch001_S025.json`
- `prose/EJOP/EJOP_Ch001_S026.json`
- `prose/EJOP/EJOP_Ch001_S027.json`
- `prose/EJOP/EJOP_Ch001_S028.json`
- `prose/EJOP/EJOP_Ch001_S029.json`
- `prose/EJOP/EJOP_Ch001_S030.json`
- `prose/EJOP/EJOP_Ch001_S031.json`
- `prose/EJOP/EJOP_Ch001_S032.json`

### Pattern (653 files)

`chapter | purport_full | purport_paragraphs | source_edition | source_url | synonyms | synonyms_text | tier | translation | verse_id | verse_num | verse_text | verse_text_devanagari | verse_text_legacy`

- `verses/BG/BG_10_01.json`
- `verses/BG/BG_10_02.json`
- `verses/BG/BG_10_03.json`
- `verses/BG/BG_10_04.json`
- `verses/BG/BG_10_06.json`
- `verses/BG/BG_10_07.json`
- `verses/BG/BG_10_08.json`
- `verses/BG/BG_10_09.json`
- `verses/BG/BG_10_10.json`
- `verses/BG/BG_10_11.json`
- `verses/BG/BG_10_12.json`
- `verses/BG/BG_10_14.json`
- `verses/BG/BG_10_15.json`
- `verses/BG/BG_10_16.json`
- `verses/BG/BG_10_17.json`
- `verses/BG/BG_10_18.json`
- `verses/BG/BG_10_19.json`
- `verses/BG/BG_10_20.json`
- `verses/BG/BG_10_21.json`
- `verses/BG/BG_10_22.json`

### Pattern (91 files)

`lecture | segments | total_segments | total_words`

- `lectures/segmented/660302_BG_02_07_NEWYOR.json`
- `lectures/segmented/660304_BG_02_11_NEWYOR.json`
- `lectures/segmented/660307_BG_02_12_NEWYOR.json`
- `lectures/segmented/660309_BG_02_12_NEWYOR.json`
- `lectures/segmented/660311_BG_02_13_NEWYOR.json`
- `lectures/segmented/660325_BG_02_44_NEWYOR.json`
- `lectures/segmented/660328_BG_02_46_NEWYOR.json`
- `lectures/segmented/660401_BG_02_48_NEWYOR.json`
- `lectures/segmented/660405_BG_02_49_NEWYOR.json`
- `lectures/segmented/660406_BG_02_51_NEWYOR.json`
- `lectures/segmented/660408_BG_02_55_NEWYOR.json`
- `lectures/segmented/660413_BG_02_55_NEWYOR.json`
- `lectures/segmented/660415_BG_02_58_NEWYOR.json`
- `lectures/segmented/660418_BG_02_59_NEWYOR.json`
- `lectures/segmented/681014_BG_02_19_SEATTL.json`
- `lectures/segmented/681125_BG_02_01_LOSANG.json`
- `lectures/segmented/681127_BG_02_08_LOSANG.json`
- `lectures/segmented/681129_BG_02_13_LOSANG.json`
- `lectures/segmented/681206_BG_02_26_LOSANG.json`
- `lectures/segmented/681211_BG_02_27_LOSANG.json`

### Pattern (77 files)

`book_code | book_title | purport_full | purport_paragraphs | source_edition | source_url | synonyms | synonyms_text | tier | translation | verse_id | verse_num | verse_ref | verse_text | verse_text_devanagari`

- `verses/ISO/ISO_01.json`
- `verses/ISO/ISO_02.json`
- `verses/ISO/ISO_03.json`
- `verses/ISO/ISO_04.json`
- `verses/ISO/ISO_05.json`
- `verses/ISO/ISO_06.json`
- `verses/ISO/ISO_07.json`
- `verses/ISO/ISO_08.json`
- `verses/ISO/ISO_09.json`
- `verses/ISO/ISO_10.json`
- `verses/ISO/ISO_11.json`
- `verses/ISO/ISO_12.json`
- `verses/ISO/ISO_13.json`
- `verses/ISO/ISO_14.json`
- `verses/ISO/ISO_15.json`
- `verses/ISO/ISO_16.json`
- `verses/ISO/ISO_17.json`
- `verses/ISO/ISO_18.json`
- `verses/LB/LB_01.json`
- `verses/LB/LB_02.json`
