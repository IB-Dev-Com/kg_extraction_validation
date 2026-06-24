# Executive Summary

The original repo is a relatively compact source repository with 3,728 files and 17 folders. Its structure centers on large Markdown books, dated letter compilations, and year-based lecture/conversation material. At the top level it mixes major canonical subtrees such as `srimad-bhagavatam` and `sri-caitanya-caritamrta` with standalone book files like `science-of-self-realization.md` and `topmost-yoga-system.md`.

The extraction-ready repo is a much more granular repository with 34,324 files and 45 folders. Its top-level organization is clearly by source type: `prose`, `verses`, `letters`, and `lectures`. Within those buckets, filenames and folders strongly suggest source-code-based grouping and unitized outputs such as chapter sections, verses, and segmented transcript units.

The extraction-ready repo does appear to be organized by source type. The strongest signal is `verses/<CODE>` for scripture-style sources and `prose/<CODE>` for prose books, with filename schemes like `CODE_ChNNN_SNNN` and `CODE_CC_CC_VVV`. That means the next audit can likely be designed around a source-type-first validation strategy rather than treating the repo as one flat extraction output.

Before the full audit, several points need clarification. We need an authoritative mapping from original slugs and folder names to extraction-ready source codes. We also need to confirm the expected unit grain for each family: verses, prose sections, letters, lectures, and segmented/raw transcript variants. Finally, we need to decide which JSON schema variants are canonical and which represent special cases.

The next audit prompt should focus on a controlled comparison plan rather than broad text matching. Use the generated reports to choose one representative sample from each major source type and schema pattern, then validate count expectations, path conventions, and source-code mappings before comparing textual content. The JSON profile also shows how often `source_unit_type` (0.0%), paragraph arrays (67.6%), and parent/master/unit references (0.0%) appear, which should shape the next prompt's validation rules.
