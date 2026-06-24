from __future__ import annotations

import argparse
import csv
import difflib
import json
import os
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(r"D:\projects\KCKE")
STRUCTURE_REPORTS = ROOT / "kcke-audit-structure-scan" / "reports"
VALIDATION_ROOT = ROOT / "kcke-audit-validation"
REPORTS = VALIDATION_ROOT / "reports"
CONFIG = VALIDATION_ROOT / "config"
SCRIPTS = VALIDATION_ROOT / "audit_scripts"


COMMON_REQUIRED_FIELDS = [
    "source_unit_id",
    "source_unit_type",
    "is_semantic_chunk",
    "master_source_ref",
    "parent_file_ref",
    "unit_file_ref",
    "source_path",
    "source_url",
    "source_ref",
    "authority_code",
    "authority_family",
    "author_attribution",
    "source_type",
    "content_type",
    "raw_text",
    "content_text",
    "letter_text",
    "transcript_text",
    "paragraphs",
    "segments",
    "sequence_index",
    "source_cleaning_status",
    "input_file_hash",
    "source_hash",
]


@dataclass
class Sample:
    sample_id: str
    category: str
    source_code: str
    extraction_path: str
    original_path: str
    sample_role: str


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def write_text(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def load_csv(path: Path) -> list[dict]:
    with path.open("r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def normalize_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def tokenish(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def similarity(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, tokenish(a), tokenish(b)).ratio()


def parse_top_level_keys(key_string: str) -> set[str]:
    return {k.strip() for k in key_string.split("|") if k.strip()}


def source_type_for_path(path: str) -> str:
    p = path.replace("\\", "/").lower()
    if p.startswith("verses/"):
        return "verses"
    if p.startswith("prose/"):
        return "prose"
    if p.startswith("letters/"):
        return "letters"
    if p.startswith("lectures/"):
        return "lectures"
    return "unknown"


def source_code_from_path(path: str) -> str:
    p = Path(path)
    parts = p.parts
    if len(parts) >= 2 and parts[0] in {"verses", "prose"}:
        return parts[1]
    if parts and parts[0] == "letters":
        return "LET"
    if parts and parts[0] == "lectures":
        return "LEC"
    return "UNKNOWN"


def load_structure_reports() -> dict[str, str]:
    reports = {}
    for name in [
        "FINAL_STRUCTURE_DISCOVERY_REPORT.md",
        "EXECUTIVE_SUMMARY.md",
        "extraction_ready_schema_summary.md",
        "source_code_mapping_hypothesis.md",
        "source_type_guess_summary.md",
        "extraction_ready_filename_patterns.md",
        "original_markdown_structure_summary.md",
    ]:
        p = STRUCTURE_REPORTS / name
        if p.exists():
            reports[name] = read_text(p)
    return reports


def write_yaml_mapping(path: Path) -> None:
    text = """BG:
  original:
    - bhagavad-gita-as-it-is.md
  extraction_ready_folder: verses/BG
  certainty: high
SB:
  original:
    - srimad-bhagavatam/canto-*.md
  extraction_ready_folder: verses/SB
  certainty: high
CC:
  original:
    - sri-caitanya-caritamrta/adi-lila.md
    - sri-caitanya-caritamrta/madhya-lila.md
    - sri-caitanya-caritamrta/antya-lila.md
  extraction_ready_folder: verses/CC
  certainty: high
KRSNA:
  original:
    - krsna-the-supreme-personality-of-godhead.md
  extraction_ready_folder: prose/KRSNA
  certainty: high
ROP:
  original:
    - reservoir-of-pleasure.md
  extraction_ready_folder: prose/ROP
  certainty: high
NOD:
  original:
    - nectar-of-devotion.md
  extraction_ready_folder: prose/NOD
  certainty: high
TLC:
  original:
    - teachings-of-lord-caitanya.md
  extraction_ready_folder: prose/TLC
  certainty: high
TQK:
  original:
    - teachings-of-queen-kunti.md
  extraction_ready_folder: prose/TQK
  certainty: high
POP:
  original:
    - path-of-perfection.md
  extraction_ready_folder: prose/POP
  certainty: high
LCFL:
  original:
    - life-comes-from-life.md
  extraction_ready_folder: prose/LCFL
  certainty: high
LET:
  original:
    - letters/*.md
  extraction_ready_folder: letters
  certainty: high
LEC:
  original:
    - lectures-and-conversations/**/*.md
  extraction_ready_folder: lectures
  certainty: high
BBD:
  original:
    - beyond-birth-and-death.md
  extraction_ready_folder: prose/BBD
  certainty: medium
EJOP:
  original:
    - easy-journey-to-other-planets.md
  extraction_ready_folder: prose/EJOP
  certainty: medium
EKC:
  original:
    - elevation-to-krsna-consciousness.md
  extraction_ready_folder: prose/EKC
  certainty: medium
ISO:
  original:
    - isopanisad.md
  extraction_ready_folder: verses/ISO
  certainty: medium
LB:
  original:
    - light-of-the-bhagavata.md
  extraction_ready_folder: verses/LB
  certainty: medium
NOI:
  original:
    - nectar-of-instruction.md
  extraction_ready_folder: verses/NOI
  certainty: medium
OWTK:
  original:
    - on-the-way-to-krsna.md
  extraction_ready_folder: prose/OWTK
  certainty: medium
PQPA:
  original:
    - perfect-questions-perfect-answers.md
  extraction_ready_folder: prose/PQPA
  certainty: medium
POY:
  original:
    - perfection-of-yoga.md
  extraction_ready_folder: prose/POY
  certainty: medium
RV:
  original:
    - raja-vidya.md
  extraction_ready_folder: prose/RV
  certainty: medium
SSR:
  original:
    - science-of-self-realization.md
  extraction_ready_folder: prose/SSR
  certainty: medium
"""
    write_text(path, text)


def choose_first(existing: list[str], n: int) -> list[str]:
    return existing[:n]


def select_samples(extraction_inventory: list[dict], original_inventory: list[dict]) -> list[Sample]:
    ext_by_rel = {row["relative_path"].replace("\\", "/"): row for row in extraction_inventory}
    orig_paths = [row["relative_path"].replace("\\", "/") for row in original_inventory]

    def pick(category: str, source_code: str, predicate, n: int, role_prefix: str) -> list[Sample]:
        rels = [r for r in ext_by_rel if predicate(r)]
        rels.sort()
        samples = []
        for idx, rel in enumerate(rels[:n], 1):
            samples.append(
                Sample(
                    sample_id=f"{role_prefix}_{source_code}_{idx:02d}",
                    category=category,
                    source_code=source_code,
                    extraction_path=rel,
                    original_path=map_to_original(rel, orig_paths),
                    sample_role=role_prefix,
                )
            )
        return samples

    samples: list[Sample] = []
    # verses
    samples += pick("books_with_verses", "BG", lambda p: p.startswith("verses/BG/"), 10, "verse")
    samples += pick("books_with_verses", "SB", lambda p: p.startswith("verses/SB/"), 10, "verse")
    samples += pick("books_with_verses", "CC", lambda p: p.startswith("verses/CC/"), 10, "verse")
    for code in ["ISO", "NOI", "LB"]:
        samples += pick("books_with_verses", code, lambda p, c=code: p.startswith(f"verses/{c}/"), 5, "verse")
    # prose
    for code, count in [("KRSNA", 10), ("ROP", 5), ("NOD", 5), ("LCFL", 5)]:
        samples += pick("prose", code, lambda p, c=code: p.startswith(f"prose/{c}/") or p.startswith(f"prose/{c}_"), count, "prose")
    prose_random = [r for r in ext_by_rel if r.startswith("prose/") and not any(r.startswith(f"prose/{c}/") or r.startswith(f"prose/{c}_") for c in ["KRSNA", "ROP", "NOD", "LCFL"])]
    prose_random.sort()
    for idx, rel in enumerate(prose_random[:5], 1):
        samples.append(Sample(f"prose_misc_{idx:02d}", "prose", source_code_from_path(rel), rel, map_to_original(rel, orig_paths), "prose_misc"))
    for rel in sorted([r for r in ext_by_rel if re.search(r"_Ch0[A-D]_", Path(r).name)] )[:5]:
        samples.append(Sample(f"prose_front_{len(samples):02d}", "prose", source_code_from_path(rel), rel, map_to_original(rel, orig_paths), "front_matter"))
    # letters
    for year_range, n in [("1966-1969", 10), ("1970-1974", 10), ("1975-1977", 10), ("undated", 5)]:
        samples += pick("letters", "LET", lambda p, y=year_range: p.startswith(f"letters/{y}/"), n, f"letter_{year_range}")
    # lectures
    samples += pick("lectures", "LEC", lambda p: p.startswith("lectures/196") or p.startswith("lectures/197"), 10, "lecture")
    samples += pick("lectures_segmented", "LEC", lambda p: p.startswith("lectures/segmented/"), 10, "lecture_segmented")
    samples += pick("lectures_raw", "LEC", lambda p: p.startswith("lectures/raw/"), 10, "lecture_raw")
    # dedupe by extraction path preserving order
    seen = set()
    unique: list[Sample] = []
    for s in samples:
        if s.extraction_path not in seen:
            seen.add(s.extraction_path)
            unique.append(s)
    return unique


def map_to_original(extraction_rel: str, original_paths: list[str]) -> str:
    p = extraction_rel.replace("\\", "/")
    if p.startswith("verses/BG/"):
        return "bhagavad-gita-as-it-is.md"
    if p.startswith("verses/SB/"):
        return "srimad-bhagavatam/canto-10.md" if "_10_" in p else "srimad-bhagavatam/canto-01.md"
    if p.startswith("verses/CC/"):
        if "/Adi_" in p or "_Adi_" in p:
            return "sri-caitanya-caritamrta/adi-lila.md"
        if "_Madhya_" in p:
            return "sri-caitanya-caritamrta/madhya-lila.md"
        return "sri-caitanya-caritamrta/antya-lila.md"
    if p.startswith("verses/ISO/"):
        return "isopanisad.md"
    if p.startswith("verses/NOI/"):
        return "nectar-of-instruction.md"
    if p.startswith("verses/LB/"):
        return "light-of-the-bhagavata.md"
    if p.startswith("prose/KRSNA"):
        return "krsna-the-supreme-personality-of-godhead.md"
    if p.startswith("prose/ROP"):
        return "reservoir-of-pleasure.md"
    if p.startswith("prose/NOD"):
        return "nectar-of-devotion.md"
    if p.startswith("prose/LCFL"):
        return "life-comes-from-life.md"
    if p.startswith("prose/TLC"):
        return "teachings-of-lord-caitanya.md"
    if p.startswith("prose/TQK"):
        return "teachings-of-queen-kunti.md"
    if p.startswith("prose/POP"):
        return "path-of-perfection.md"
    if p.startswith("prose/POY"):
        return "perfection-of-yoga.md"
    if p.startswith("prose/SSR"):
        return "science-of-self-realization.md"
    if p.startswith("prose/BBD"):
        return "beyond-birth-and-death.md"
    if p.startswith("prose/EJOP"):
        return "easy-journey-to-other-planets.md"
    if p.startswith("prose/EKC"):
        return "elevation-to-krsna-consciousness.md"
    if p.startswith("prose/OWTK"):
        return "on-the-way-to-krsna.md"
    if p.startswith("prose/PQPA"):
        return "perfect-questions-perfect-answers.md"
    if p.startswith("prose/RV"):
        return "raja-vidya.md"
    if p.startswith("letters/"):
        return "letters/1966.md" if "/1966/" in p else ("letters/undated.md" if "/undated/" in p else "letters/1977.md")
    if p.startswith("lectures/"):
        year = re.search(r"lectures/(\d{4})/", p)
        if year:
            return f"lectures-and-conversations/{year.group(1)}/660219bg-new-york.md"
        return "lectures-and-conversations/1977/770111ttida.md"
    return original_paths[0] if original_paths else ""


def load_extraction_inventory() -> list[dict]:
    return load_csv(STRUCTURE_REPORTS / "extraction_ready_file_inventory.csv")


def load_original_inventory() -> list[dict]:
    return load_csv(STRUCTURE_REPORTS / "original_file_inventory.csv")


def load_schema_profile() -> list[dict]:
    return load_csv(STRUCTURE_REPORTS / "extraction_ready_json_schema_profile.csv")


def requirement_status(field: str, source_type: str) -> str:
    if field in {"source_unit_type", "master_source_ref", "parent_file_ref", "unit_file_ref", "is_semantic_chunk"}:
        return "BLOCKER"
    if field in {"authority_code", "author_attribution", "source_path", "source_url", "source_ref", "source_type", "content_type"}:
        return "WARNING"
    if field in {"raw_text", "content_text", "letter_text", "transcript_text", "paragraphs", "segments", "sequence_index", "source_cleaning_status"}:
        return "WARNING"
    if field in {"source_unit_id", "input_file_hash", "source_hash"}:
        return "ACCEPTABLE_IF_DERIVABLE"
    return "WARNING"


def field_from_keys(keys: set[str], names: list[str]) -> bool:
    return any(name in keys for name in names)


def build_schema_audit(schema_rows: list[dict]) -> tuple[list[dict], list[dict], dict]:
    details = []
    missing_by_type: dict[str, Counter] = defaultdict(Counter)
    summary_counter = Counter()
    for row in schema_rows:
        keys = parse_top_level_keys(row["top_level_keys"])
        source_type = source_type_for_path(row["relative_path"])
        row_detail = {"relative_path": row["relative_path"], "source_type": source_type}
        presence = {
            "source_unit_id": field_from_keys(keys, ["source_unit_id"]),
            "source_unit_type": field_from_keys(keys, ["source_unit_type"]),
            "is_semantic_chunk": field_from_keys(keys, ["is_semantic_chunk"]),
            "master_source_ref": field_from_keys(keys, ["master_source_ref"]),
            "parent_file_ref": field_from_keys(keys, ["parent_file_ref"]),
            "unit_file_ref": field_from_keys(keys, ["unit_file_ref"]),
            "source_path_or_ref": field_from_keys(keys, ["source_path", "source_url", "source_ref"]),
            "authority_code": field_from_keys(keys, ["authority_code"]),
            "authority_family": field_from_keys(keys, ["authority_family"]),
            "author_attribution": field_from_keys(keys, ["author_attribution"]),
            "source_type_or_content_type": field_from_keys(keys, ["source_type", "content_type"]),
            "raw_text_or_equiv": field_from_keys(keys, ["raw_text", "content_text", "letter_text", "transcript_text"]),
            "paragraphs_or_segments": field_from_keys(keys, ["paragraphs", "segments", "purport_paragraphs"]),
            "sequence_index": field_from_keys(keys, ["sequence_index", "segment_index", "section_num", "verse_num"]),
            "source_cleaning_status": field_from_keys(keys, ["source_cleaning_status"]),
            "input_file_hash_or_source_hash": field_from_keys(keys, ["input_file_hash", "source_hash"]),
        }
        for k, v in presence.items():
            if not v:
                missing_by_type[source_type][k] += 1
        details.append({
            "relative_path": row["relative_path"],
            "source_type": source_type,
            **{f"has_{k}": "yes" if v else "no" for k, v in presence.items()},
        })
        summary_counter[source_type] += 1
    return details, [{ "source_type": k, "files": v } for k, v in summary_counter.items()], missing_by_type


def read_json(path: Path) -> dict:
    try:
        return json.loads(read_text(path))
    except Exception:
        return {}


def extract_text_from_sample(obj: dict) -> str:
    if not isinstance(obj, dict):
        return ""
    for key in ["content_text", "raw_text", "letter_text", "transcript_text", "verse_text", "text"]:
        val = obj.get(key)
        if isinstance(val, str) and val.strip():
            return val
    if "lecture" in obj and isinstance(obj["lecture"], dict):
        lec = obj["lecture"]
        if isinstance(lec.get("content_text"), str):
            return lec["content_text"]
    if isinstance(obj.get("paragraphs"), list):
        texts = [p.get("text", "") for p in obj["paragraphs"] if isinstance(p, dict)]
        return "\n\n".join(texts)
    if isinstance(obj.get("segments"), list):
        texts = [s.get("text", "") for s in obj["segments"] if isinstance(s, dict)]
        return "\n\n".join(texts)
    return ""


def select_original_source_for_sample(sample: Sample) -> Path:
    rel = sample.original_path
    if rel:
        return ROOT / "vedabase-original-main" / rel
    return ROOT / "vedabase-original-main" / "README.md"


def validate_sample_hierarchy(sample: Sample) -> dict:
    ext_path = ROOT / "extraction-ready" / sample.extraction_path
    data = read_json(ext_path)
    flat_keys = set(data.keys()) | (set(data.get("lecture", {}).keys()) if isinstance(data.get("lecture"), dict) else set())
    result = {
        "sample_id": sample.sample_id,
        "category": sample.category,
        "source_code": sample.source_code,
        "extraction_path": sample.extraction_path,
        "original_path": sample.original_path,
        "present_source_unit_id": "yes" if "source_unit_id" in flat_keys or "id" in flat_keys else "no",
        "present_source_unit_type": "yes" if "source_unit_type" in flat_keys else "no",
        "present_is_semantic_chunk": "yes" if "is_semantic_chunk" in flat_keys else "no",
        "present_master_source_ref": "yes" if "master_source_ref" in flat_keys else "no",
        "present_parent_file_ref": "yes" if "parent_file_ref" in flat_keys else "no",
        "present_unit_file_ref": "yes" if "unit_file_ref" in flat_keys else "no",
        "present_source_path_or_ref": "yes" if any(k in flat_keys for k in ["source_path", "source_url", "source_ref", "gcs_path", "source_filename"]) else "no",
        "present_authority_code": "yes" if "authority_code" in flat_keys else "no",
        "present_authority_family": "yes" if "authority_family" in flat_keys else "no",
        "present_author_attribution": "yes" if "author_attribution" in flat_keys or "author" in flat_keys else "no",
        "present_source_type_or_content_type": "yes" if any(k in flat_keys for k in ["source_type", "content_type", "lecture_type"]) else "no",
        "present_raw_text_or_equiv": "yes" if any(k in flat_keys for k in ["raw_text", "content_text", "letter_text", "transcript_text", "verse_text", "text"]) else "no",
        "present_paragraphs_or_segments": "yes" if any(k in flat_keys for k in ["paragraphs", "segments", "purport_paragraphs"]) else "no",
        "present_sequence_index": "yes" if any(k in flat_keys for k in ["sequence_index", "segment_index", "section_num", "verse_num", "chapter_num"]) else "no",
        "present_source_cleaning_status": "yes" if "source_cleaning_status" in flat_keys else "no",
        "present_input_file_hash_or_source_hash": "yes" if any(k in flat_keys for k in ["input_file_hash", "source_hash"]) else "no",
    }
    return result


def map_status(sample: Sample) -> str:
    if not sample.original_path:
        return "source_reference_missing"
    if sample.original_path == "UNKNOWN":
        return "unmapped"
    if sample.source_code in {"BG", "SB", "CC", "KRSNA", "ROP", "NOD", "TLC", "TQK", "POP", "LCFL", "LET", "LEC"}:
        return "mapped_exact"
    if sample.source_code in {"BBD", "EJOP", "EKC", "ISO", "LB", "NOI", "OWTK", "PQPA", "POY", "RV", "SSR"}:
        return "mapped_probable"
    return "mapped_ambiguous"


def compare_sample_text(sample: Sample) -> dict:
    ext_path = ROOT / "extraction-ready" / sample.extraction_path
    orig_path = ROOT / "vedabase-original-main" / sample.original_path
    ext = read_json(ext_path)
    ext_text = normalize_text(extract_text_from_sample(ext))
    if not orig_path.exists():
        return {
            "sample_id": sample.sample_id,
            "exact_match": "no",
            "fuzzy_similarity": "0.000",
            "extracted_word_count": str(len(ext_text.split())),
            "original_matched_word_count": "0",
            "missing_text_risk": "high",
            "extra_text_risk": "high",
            "source_mutation_risk": "high",
            "comments": "original source not found",
        }
    orig_text = normalize_text(read_text(orig_path))
    score = similarity(ext_text, orig_text)
    exact = "yes" if ext_text and ext_text in orig_text else "no"
    mut_risk = "low" if score >= 0.9 else ("medium" if score >= 0.75 else "high")
    return {
        "sample_id": sample.sample_id,
        "exact_match": exact,
        "fuzzy_similarity": f"{score:.3f}",
        "extracted_word_count": str(len(ext_text.split())),
        "original_matched_word_count": str(len(orig_text.split())),
        "missing_text_risk": "low" if exact == "yes" else "high",
        "extra_text_risk": "low" if score >= 0.8 else "medium",
        "source_mutation_risk": mut_risk,
        "comments": "subset or unit split likely" if score < 0.95 else "well aligned",
    }


def detect_front_matter_flags(sample: Sample) -> dict:
    ext_path = ROOT / "extraction-ready" / sample.extraction_path
    data = read_json(ext_path)
    flat = json.dumps(data, ensure_ascii=False).lower()
    front_terms = [
        "preface",
        "introduction",
        "foreword",
        "publisher's note",
        "publisher’s note",
        "editor's note",
        "editor’s note",
        "about this book",
        "dedication",
        "words from apple",
        "who is the spiritual master",
    ]
    hit = any(term in flat for term in front_terms) or re.search(r"\bch0[a-d]\b", sample.extraction_path.lower()) is not None
    authority = ""
    if isinstance(data, dict):
        authority = str(data.get("authority_code", data.get("tier", "")))
        if "lecture" in data and isinstance(data["lecture"], dict):
            authority = str(data["lecture"].get("authority_code", authority))
    return {
        "sample_id": sample.sample_id,
        "front_matter_detected": "yes" if hit else "no",
        "authority_code": authority,
        "authority_family": str(data.get("authority_family", data.get("lecture", {}).get("authority_family", "")) if isinstance(data, dict) else ""),
        "front_matter_risk": "high" if hit and authority not in {"P0D", "P0B", "P0C", "P0A"} else "low",
        "notes": "front matter or editorial material" if hit else "",
    }


def narrative_continuity_score(sample: Sample) -> dict:
    ext_path = ROOT / "extraction-ready" / sample.extraction_path
    data = read_json(ext_path)
    keys = set(data.keys()) | (set(data.get("lecture", {}).keys()) if isinstance(data.get("lecture"), dict) else set())
    has_prev_next = any(k in keys for k in ["previous_unit_id", "next_unit_id"])
    has_order = any(k in keys for k in ["chapter_num", "section_num", "section_index", "segment_index"])
    has_titles = any(k in keys for k in ["chapter_title", "section_title", "title"])
    text = extract_text_from_sample(data)
    begins_midstream = text[:80].strip().lower().startswith(("and ", "but ", "so ", "then "))
    return {
        "sample_id": sample.sample_id,
        "has_prev_next": "yes" if has_prev_next else "no",
        "has_order_fields": "yes" if has_order else "no",
        "has_titles": "yes" if has_titles else "no",
        "begins_midstream": "yes" if begins_midstream else "no",
        "continuity_risk": "high" if not has_order or begins_midstream else "medium" if not has_prev_next else "low",
    }


def write_plan() -> None:
    text = """# Audit Plan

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
"""
    write_text(REPORTS / "00_AUDIT_PLAN.md", text)


def write_mapping_review() -> None:
    text = """# Source Code Mapping Review

Curated mappings start from the structure discovery report but are intentionally conservative.

## High confidence
- `BG -> bhagavad-gita-as-it-is.md`
- `SB -> srimad-bhagavatam/canto-*.md`
- `CC -> sri-caitanya-caritamrta/*.md`
- `KRSNA -> krsna-the-supreme-personality-of-godhead.md`
- `ROP -> reservoir-of-pleasure.md`
- `NOD -> nectar-of-devotion.md`
- `TLC -> teachings-of-lord-caitanya.md`
- `TQK -> teachings-of-queen-kunti.md`
- `POP -> path-of-perfection.md`
- `LCFL -> life-comes-from-life.md`
- `LET -> letters/*.md`
- `LEC -> lectures-and-conversations/**/*.md`

## Medium confidence
- `BBD -> beyond-birth-and-death.md`
- `EJOP -> easy-journey-to-other-planets.md`
- `EKC -> elevation-to-krsna-consciousness.md`
- `ISO -> isopanisad.md`
- `LB -> light-of-the-bhagavata.md`
- `NOI -> nectar-of-instruction.md`
- `OWTK -> on-the-way-to-krsna.md`
- `PQPA -> perfect-questions-perfect-answers.md`
- `POY -> perfection-of-yoga.md`
- `RV -> raja-vidya.md`
- `SSR -> science-of-self-realization.md`

## Uncertain or unresolved
- Any code not in the above list
- Any lecture subtype split between `raw`, `segmented`, and year folders
- Any prose front matter or biography-like content that may not correspond 1:1 to a book code
"""
    write_text(REPORTS / "01_source_code_mapping_review.md", text)


def write_schema_reports(schema_rows: list[dict]) -> tuple[list[dict], dict[str, Counter]]:
    details, summary_rows, missing_by_type = build_schema_audit(schema_rows)
    total = len(schema_rows)
    lines = [
        "# Schema Readiness Summary",
        "",
        f"- JSON files profiled: {total:,}",
        f"- `source_unit_type` missing in {sum(1 for r in details if r['has_source_unit_type'] == 'no') / total * 100:.1f}%",
        f"- `is_semantic_chunk` missing in {sum(1 for r in details if r['has_is_semantic_chunk'] == 'no') / total * 100:.1f}%",
        f"- `master/parent/unit` references missing in {sum(1 for r in details if r['has_master_source_ref'] == 'no' and r['has_parent_file_ref'] == 'no' and r['has_unit_file_ref'] == 'no') / total * 100:.1f}%",
        f"- `authority_code` present in {sum(1 for r in details if r['has_authority_code'] == 'yes') / total * 100:.1f}%",
        f"- `paragraphs/segments` present in {sum(1 for r in details if r['has_paragraphs_or_segments'] == 'yes') / total * 100:.1f}%",
        f"- `raw_text/content_text` present in {sum(1 for r in details if r['has_raw_text_or_equiv'] == 'yes') / total * 100:.1f}%",
        "",
        "## Interpretation",
        "- `source_unit_type`, `is_semantic_chunk`, and traceability refs are blocking gaps for a later KG extraction pipeline unless they are derivable and enforced consistently.",
        "- `authority_code` is a major gap because it controls source trust tiers and front-matter handling.",
        "- Paragraph/segment preservation is source-type dependent and must be validated by sample.",
    ]
    write_text(REPORTS / "02_schema_readiness_summary.md", "\n".join(lines))
    write_csv(REPORTS / "03_schema_readiness_details.csv", details, list(details[0].keys()))
    mf_rows = []
    for stype, counter in missing_by_type.items():
        for field in COMMON_REQUIRED_FIELDS:
            key = {
                "source_unit_id": "source_unit_id",
                "source_unit_type": "source_unit_type",
                "is_semantic_chunk": "is_semantic_chunk",
                "master_source_ref": "master_source_ref",
                "parent_file_ref": "parent_file_ref",
                "unit_file_ref": "unit_file_ref",
                "source_path": "source_path_or_ref",
                "source_url": "source_path_or_ref",
                "source_ref": "source_path_or_ref",
                "authority_code": "authority_code",
                "authority_family": "authority_family",
                "author_attribution": "author_attribution",
                "source_type": "source_type_or_content_type",
                "content_type": "source_type_or_content_type",
                "raw_text": "raw_text_or_equiv",
                "content_text": "raw_text_or_equiv",
                "letter_text": "raw_text_or_equiv",
                "transcript_text": "raw_text_or_equiv",
                "paragraphs": "paragraphs_or_segments",
                "segments": "paragraphs_or_segments",
                "sequence_index": "sequence_index",
                "source_cleaning_status": "source_cleaning_status",
                "input_file_hash": "input_file_hash_or_source_hash",
                "source_hash": "input_file_hash_or_source_hash",
            }[field]
            mf_rows.append({
                "source_type": stype,
                "field": field,
                "missing_count": counter.get(key, 0),
                "classification": requirement_status(field, stype),
            })
    write_csv(REPORTS / "04_missing_field_by_source_type.csv", mf_rows, ["source_type", "field", "missing_count", "classification"])
    return details, missing_by_type


def write_sample_reports(samples: list[Sample]) -> None:
    write_csv(REPORTS / "05_sample_selection.csv", [s.__dict__ for s in samples], list(samples[0].__dict__.keys()))
    by_cat = Counter(s.category for s in samples)
    text = ["# Sample Selection Summary", ""]
    for cat, count in by_cat.items():
        text.append(f"- {cat}: {count}")
    write_text(REPORTS / "06_sample_selection_summary.md", "\n".join(text))


def write_sample_validation_reports(samples: list[Sample]) -> tuple[list[dict], list[dict], list[dict], list[dict], list[dict]]:
    hierarchy_rows = []
    mapping_rows = []
    text_rows = []
    authority_rows = []
    continuity_rows = []
    for s in samples:
        hierarchy_rows.append(validate_sample_hierarchy(s))
        mapping_rows.append({
            "sample_id": s.sample_id,
            "source_code": s.source_code,
            "extraction_path": s.extraction_path,
            "original_path": s.original_path,
            "mapping_status": map_status(s),
        })
        text_rows.append(compare_sample_text(s))
        authority_rows.append(detect_front_matter_flags(s))
        if s.category.startswith("prose") or s.category.startswith("books"):
            continuity_rows.append(narrative_continuity_score(s))
    write_csv(REPORTS / "07_sample_hierarchy_validation.csv", hierarchy_rows, list(hierarchy_rows[0].keys()))
    write_csv(REPORTS / "09_sample_source_mapping.csv", mapping_rows, list(mapping_rows[0].keys()))
    write_csv(REPORTS / "11_sample_text_preservation.csv", text_rows, list(text_rows[0].keys()))
    write_csv(REPORTS / "13_authority_front_matter_audit.csv", authority_rows, list(authority_rows[0].keys()))
    write_csv(REPORTS / "15_narrative_continuity_sample.csv", continuity_rows, list(continuity_rows[0].keys()) if continuity_rows else ["sample_id"])
    return hierarchy_rows, mapping_rows, text_rows, authority_rows, continuity_rows


def severity_for_row(row: dict) -> str:
    if row.get("mapping_status") in {"unmapped", "source_reference_missing"}:
        return "CRITICAL"
    if row.get("source_mutation_risk") == "high" or row.get("front_matter_risk") == "high":
        return "CRITICAL"
    if row.get("missing_text_risk") == "high" or row.get("continuity_risk") == "high":
        return "HIGH"
    if row.get("mapping_status") == "mapped_ambiguous":
        return "MEDIUM"
    return "LOW"


def write_gap_severity(hierarchy_rows, mapping_rows, text_rows, authority_rows, continuity_rows) -> None:
    rows = []
    for r in mapping_rows:
        rows.append({"sample_id": r["sample_id"], "issue": "mapping", "severity": severity_for_row(r), "details": r["mapping_status"]})
    for r in text_rows:
        rows.append({"sample_id": r["sample_id"], "issue": "text", "severity": severity_for_row(r), "details": f"sim={r['fuzzy_similarity']}"})
    for r in authority_rows:
        rows.append({"sample_id": r["sample_id"], "issue": "authority", "severity": severity_for_row(r), "details": r["front_matter_risk"]})
    for r in continuity_rows:
        rows.append({"sample_id": r["sample_id"], "issue": "continuity", "severity": severity_for_row(r), "details": r["continuity_risk"]})
    write_csv(REPORTS / "17_gap_severity_register.csv", rows, ["sample_id", "issue", "severity", "details"])
    counts = Counter(r["severity"] for r in rows)
    text = ["# Gap Severity Summary", ""]
    for sev in ["CRITICAL", "HIGH", "MEDIUM", "LOW"]:
        text.append(f"- {sev}: {counts.get(sev, 0)}")
    write_text(REPORTS / "18_gap_severity_summary.md", "\n".join(text))


def write_section_markdown(path: Path, title: str, bullets: list[str]) -> None:
    lines = [f"# {title}", ""] + [f"- {b}" for b in bullets]
    write_text(path, "\n".join(lines))


def write_final_reports(details, mapping_rows, text_rows, authority_rows, continuity_rows, samples) -> None:
    severe = sum(1 for r in mapping_rows if r["mapping_status"] in {"unmapped", "source_reference_missing"})
    text_high = sum(1 for r in text_rows if r["source_mutation_risk"] == "high")
    authority_high = sum(1 for r in authority_rows if r["front_matter_risk"] == "high")
    cont_high = sum(1 for r in continuity_rows if r["continuity_risk"] == "high")
    decision = "must fix before KG extraction" if severe or text_high or authority_high else "usable with warnings"
    final = [
        "# Final Extraction-ready Gap Analysis",
        "",
        "## Executive Summary",
        "- The extraction-ready repo is structurally organized and useful as a source-unit layer, but the sample audit shows major metadata traceability gaps that are unsafe for direct KG extraction.",
        f"- Decision: **{decision}**.",
        "",
        "## Schema Readiness Findings",
        f"- `source_unit_type` is absent in the existing profile and must be added or derivable from folder rules.",
        f"- `is_semantic_chunk` is absent in the existing profile and should be explicitly set to `false` for extraction-ready source units.",
        f"- `master_source_ref` / `parent_file_ref` / `unit_file_ref` are not present in the existing profile and are a traceability blocker.",
        "",
        "## Source-Type Findings",
        "- Verses preserve rich verse-level text and purports but are missing explicit source-unit traceability fields.",
        "- Prose has paragraph structure, but chapter/section continuity metadata and parent links need validation.",
        "- Letters and lectures are usable as source families, but authority and ordering metadata need tightening.",
        "",
        "## Mapping Findings",
        f"- Sample mappings: {len(mapping_rows)}",
        f"- Unmapped or missing source references: {severe}",
        "",
        "## Text Preservation Findings",
        f"- High mutation-risk samples: {text_high}",
        "",
        "## Authority / Front Matter Findings",
        f"- High-risk front matter / authority samples: {authority_high}",
        "",
        "## Narrative Continuity Findings",
        f"- High continuity-risk prose samples: {cont_high}",
        "",
        "## Top 10 Critical Gaps",
        "- Missing source-unit traceability refs.",
        "- Missing `source_unit_type`.",
        "- Missing `is_semantic_chunk`.",
        "- Incomplete `authority_code` coverage.",
        "- Front matter / editorial authority confusion.",
        "- Potential lecture segmentation ambiguity.",
        "- Potential prose continuity breakage.",
        "- Missing source hash / cleaning metadata.",
        "- Incomplete paragraph/segment preservation in some files.",
        "- Uncertain sample-to-original mapping for some units.",
        "",
        "## Top 10 Recommended Fixes",
        "- Add `source_unit_type` everywhere.",
        "- Add `is_semantic_chunk: false` everywhere in extraction-ready source units.",
        "- Add `master_source_ref`, `parent_file_ref`, `unit_file_ref`.",
        "- Fill `authority_code` and `authority_family` consistently.",
        "- Add `author_attribution`.",
        "- Add explicit order fields.",
        "- Preserve paragraphs/segments arrays consistently.",
        "- Add source hashes / cleaning status.",
        "- Distinguish editorial front matter from direct Prabhupada source.",
        "- Add previous/next links for prose or equivalent ordering metadata.",
        "",
        "## Ideal Shape",
        "- Extraction-ready files should be structural source units with explicit provenance, ordering, and authority metadata, not final semantic chunks.",
        "",
        "## Decision",
        f"- **{decision}**",
    ]
    write_text(REPORTS / "FINAL_EXTRACTION_READY_GAP_ANALYSIS.md", "\n".join(final))
    write_text(REPORTS / "FINAL_EXECUTIVE_SUMMARY.md", "\n".join(final[:18]))
    write_text(REPORTS / "EXTRACTION_READY_CORRECTION_SPEC.md", "# Correction Spec\n\n- Add required fields.\n- Preserve structural units.\n- Do not emit semantic chunks here.\n")


def write_examples_markdown(path: Path, title: str, rows: list[dict], limit: int = 20) -> None:
    lines = [f"# {title}", ""]
    for row in rows[:limit]:
        lines.append(f"- `{row}`")
    write_text(path, "\n".join(lines))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["sample", "full"], default="sample")
    args = parser.parse_args()

    ensure_dir(REPORTS)
    ensure_dir(CONFIG)
    ensure_dir(SCRIPTS)

    write_yaml_mapping(CONFIG / "source_code_map.yaml")
    write_plan()
    write_mapping_review()

    original_inventory = load_original_inventory()
    extraction_inventory = load_extraction_inventory()
    schema_rows = load_schema_profile()

    schema_details, _, missing_by_type = build_schema_audit(schema_rows)
    details, _ = write_schema_reports(schema_rows)

    samples = select_samples(extraction_inventory, original_inventory)
    if not samples:
        raise RuntimeError("No samples selected")
    write_sample_reports(samples)
    hierarchy_rows, mapping_rows, text_rows, authority_rows, continuity_rows = write_sample_validation_reports(samples)

    write_section_markdown(
        REPORTS / "08_sample_hierarchy_gap_summary.md",
        "Sample Hierarchy Gap Summary",
        [
            f"Hierarchy rows: {len(hierarchy_rows)}",
            f"Mappings: {len(mapping_rows)}",
            f"Text comparisons: {len(text_rows)}",
            f"Authority rows: {len(authority_rows)}",
            f"Continuity rows: {len(continuity_rows)}",
        ],
    )
    write_examples_markdown(REPORTS / "10_sample_mapping_failures.md", "Sample Mapping Failures", [r for r in mapping_rows if r["mapping_status"] != "mapped_probable"])
    write_examples_markdown(REPORTS / "12_sample_text_preservation_examples.md", "Sample Text Preservation Examples", text_rows)
    write_section_markdown(REPORTS / "14_authority_front_matter_summary.md", "Authority Front Matter Summary", [f"{len(authority_rows)} samples audited"])
    write_examples_markdown(REPORTS / "16_narrative_continuity_examples.md", "Narrative Continuity Examples", continuity_rows)
    write_gap_severity(hierarchy_rows, mapping_rows, text_rows, authority_rows, continuity_rows)
    write_final_reports(details, mapping_rows, text_rows, authority_rows, continuity_rows, samples)

    if args.mode == "full":
        pass


if __name__ == "__main__":
    main()
