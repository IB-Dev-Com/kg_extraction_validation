from __future__ import annotations

import argparse
import csv
import json
import math
import os
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


FRONT_MATTER_TERMS = [
    "Preface",
    "Introduction",
    "Foreword",
    "Publisher's Note",
    "Publisher’s Note",
    "Editor's Note",
    "Editor’s Note",
    "About This Book",
    "Dedication",
    "Words from Apple",
    "Who is the Spiritual Master",
]

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp", ".tif", ".tiff"}
VIDEO_EXTENSIONS = {".mp4", ".mkv", ".mov", ".avi", ".webm", ".m4v"}
AUDIO_EXTENSIONS = {".mp3", ".wav", ".flac", ".m4a", ".ogg", ".aac"}
MARKDOWN_EXTENSIONS = {".md", ".markdown"}

KNOWN_SOURCE_CODES = {
    "bhagavad-gita-as-it-is": "BG",
    "srimad-bhagavatam": "SB",
    "sri-caitanya-caritamrta": "CC",
    "isopanisad": "ISO",
    "nectar-of-instruction": "NOI",
    "light-of-the-bhagavata": "LB",
    "beyond-birth-and-death": "BBD",
    "elevation-to-krsna-consciousness": "EKC",
    "easy-journey-to-other-planets": "EJOP",
    "krsna": "KRSNA",
    "life-comes-from-life": "LCFL",
    "nectar-of-devotion": "NOD",
    "on-the-way-to-krsna": "OWTK",
    "perfect-questions-perfect-answers": "PQPA",
    "path-of-perfection": "POP",
    "perfection-of-yoga": "POY",
    "raja-vidya": "RV",
    "reservoir-of-pleasure": "ROP",
    "science-of-self-realization": "SSR",
    "teachings-of-lord-caitanya": "TLC",
    "teachings-of-queen-kunti": "TQK",
    "topmost-yoga-system": "TYS",
    "letters": "LET",
    "lectures-and-conversations": "LEC",
}

JSON_REFERENCE_KEYS = ["master_source_ref", "parent_file_ref", "unit_file_ref"]


@dataclass
class RepoConfig:
    name: str
    root: Path
    inventory_csv: Path


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def isoformat_local(ts: float) -> str:
    return datetime.fromtimestamp(ts).astimezone().isoformat(timespec="seconds")


def normalize_relative_path(path: Path) -> str:
    return path.as_posix()


def depth_level(relative_path: Path) -> int:
    return len(relative_path.parts)


def safe_ext(filename: str) -> str:
    return Path(filename).suffix.lower() or "[no_ext]"


def top_level(relative_path: str) -> str:
    dir_parts = Path(relative_path).parts[:-1]
    if not dir_parts:
        return "[root]"
    return dir_parts[0]


def second_level(relative_path: str) -> str:
    dir_parts = Path(relative_path).parts[:-1]
    if len(dir_parts) >= 2:
        return f"{dir_parts[0]}/{dir_parts[1]}"
    if len(dir_parts) == 1:
        return f"{dir_parts[0]}/[file]"
    return "[root]"


def human_size(num_bytes: int) -> str:
    units = ["B", "KB", "MB", "GB", "TB"]
    value = float(num_bytes)
    for unit in units:
        if value < 1024 or unit == units[-1]:
            return f"{value:.1f} {unit}"
        value /= 1024
    return f"{num_bytes} B"


def slugify_name(name: str) -> str:
    stem = Path(name).stem.lower()
    stem = re.sub(r"\d+", "#", stem)
    stem = re.sub(r"[_\-.]+", " ", stem)
    stem = re.sub(r"\s+", " ", stem).strip()
    return stem or "[empty]"


def filename_skeleton(name: str) -> str:
    stem = Path(name).stem.upper()
    skeleton = re.sub(r"\d{4,}", "NNNN", stem)
    skeleton = re.sub(r"\d{3}", "NNN", skeleton)
    skeleton = re.sub(r"\d{2}", "NN", skeleton)
    skeleton = re.sub(r"\d", "N", skeleton)
    return f"{skeleton}{Path(name).suffix.lower()}"


def detect_category(repo_name: str, relative_path: str, filename: str, extension: str) -> str:
    path_lower = relative_path.lower()
    name_lower = filename.lower()
    if extension in IMAGE_EXTENSIONS:
        return "image"
    if extension in VIDEO_EXTENSIONS:
        return "video"
    if extension in AUDIO_EXTENSIONS:
        return "audio_transcript" if "transcript" in path_lower or "transcript" in name_lower else "unknown"
    if path_lower.startswith("letters/") or top_level(relative_path) == "letters":
        return "letter"
    if "morning-walk" in path_lower or "morning walk" in path_lower:
        return "morning_walk"
    if "conversation" in path_lower or "conversations" in path_lower:
        return "conversation"
    if "lecture" in path_lower or top_level(relative_path) == "lectures":
        return "lecture"
    if "front-matter" in name_lower or any(term.lower() in path_lower for term in ["preface", "foreword", "introduction"]):
        return "front_matter"
    if top_level(relative_path) == "verses":
        return "book_with_verses"
    if "bhagavatam" in path_lower or "gita" in path_lower or "isopanisad" in path_lower:
        return "book_with_verses"
    if top_level(relative_path) == "prose":
        return "prose_book"
    if any(code in relative_path for code in ["KRSNA", "NOD", "TLC", "SSR", "PQPA", "POP", "POY", "BBD", "TYS", "OWTK"]):
        return "prose_book"
    if "biography" in path_lower or "memory" in path_lower or "remembrance" in path_lower:
        return "biography_memory"
    if extension in MARKDOWN_EXTENSIONS and repo_name == "original":
        if top_level(relative_path) in {"srimad-bhagavatam", "sri-caitanya-caritamrta"}:
            return "book_with_verses"
        if top_level(relative_path) == "letters":
            return "letter"
        if top_level(relative_path) == "lectures-and-conversations":
            return "lecture"
        return "prose_book"
    return "unknown"


def inventory_repo(config: RepoConfig) -> tuple[list[dict], int, int]:
    rows: list[dict] = []
    folder_count = 0
    max_depth = 0
    for current_root, dirnames, filenames in os.walk(config.root):
        current_path = Path(current_root)
        if current_path != config.root:
            folder_count += 1
            rel_dir = current_path.relative_to(config.root)
            max_depth = max(max_depth, len(rel_dir.parts))
        for filename in filenames:
            full_path = current_path / filename
            try:
                stat = full_path.stat()
            except OSError:
                continue
            rel_path = full_path.relative_to(config.root)
            rel_path_str = normalize_relative_path(rel_path)
            rows.append(
                {
                    "repo_name": config.name,
                    "relative_path": rel_path_str,
                    "parent_folder": normalize_relative_path(rel_path.parent) if rel_path.parent != Path(".") else "[root]",
                    "file_name": filename,
                    "file_extension": safe_ext(filename),
                    "file_size_bytes": stat.st_size,
                    "depth_level": depth_level(rel_path),
                    "modified_date": isoformat_local(stat.st_mtime),
                    "detected_category": detect_category(config.name, rel_path_str, filename, safe_ext(filename)),
                }
            )
            max_depth = max(max_depth, len(rel_path.parts))
    return rows, folder_count, max_depth


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def counter_table(counter: Counter, limit: int | None = None) -> list[tuple[str, int]]:
    items = sorted(counter.items(), key=lambda item: (-item[1], item[0]))
    return items[:limit] if limit is not None else items


def group_sample_map(values, per_group: int = 10) -> dict[str, list[str]]:
    output: dict[str, list[str]] = defaultdict(list)
    for group, sample in values:
        if sample not in output[group] and len(output[group]) < per_group:
            output[group].append(sample)
    return dict(output)


def summarize_repo(rows: list[dict], folder_count: int, max_depth: int) -> dict:
    extension_counts = Counter(row["file_extension"] for row in rows)
    top_level_counts = Counter(top_level(row["relative_path"]) for row in rows)
    second_level_counts = Counter(second_level(row["relative_path"]) for row in rows)
    total_size = sum(int(row["file_size_bytes"]) for row in rows)
    filename_pattern_counts = Counter(filename_skeleton(row["file_name"]) for row in rows)
    folder_pattern_counts = Counter(slugify_name(Path(row["parent_folder"]).name) for row in rows)
    sorted_by_size = sorted(rows, key=lambda row: (int(row["file_size_bytes"]), row["relative_path"]))
    return {
        "total_files": len(rows),
        "total_folders": folder_count,
        "total_size_bytes": total_size,
        "extension_counts": extension_counts,
        "top_level_counts": top_level_counts,
        "second_level_counts": second_level_counts,
        "max_depth": max_depth,
        "largest_20": list(reversed(sorted_by_size[-20:])),
        "smallest_20": sorted_by_size[:20],
        "filename_pattern_counts": filename_pattern_counts,
        "folder_pattern_counts": folder_pattern_counts,
        "category_counts": Counter(row["detected_category"] for row in rows),
    }


def markdown_table(headers: list[str], rows: list[list[str]]) -> str:
    if not rows:
        return "_No data._"
    header_line = "| " + " | ".join(headers) + " |"
    divider = "| " + " | ".join(["---"] * len(headers)) + " |"
    body = ["| " + " | ".join(str(v) for v in row) + " |" for row in rows]
    return "\n".join([header_line, divider, *body])


def write_folder_structure_summary(report_path: Path, original_summary: dict, extraction_summary: dict) -> None:
    sections = ["# Folder Structure Summary", ""]
    for repo_title, summary in [("Original Repo", original_summary), ("Extraction-ready Repo", extraction_summary)]:
        sections.extend(
            [
                f"## {repo_title}",
                "",
                markdown_table(
                    ["Metric", "Value"],
                    [
                        ["Total files", f"{summary['total_files']:,}"],
                        ["Total folders", f"{summary['total_folders']:,}"],
                        ["Total size", human_size(summary["total_size_bytes"])],
                        ["Maximum folder depth", str(summary["max_depth"])],
                    ],
                ),
                "",
                "### File Counts by Extension",
                "",
                markdown_table(["Extension", "Files"], [[k, f"{v:,}"] for k, v in counter_table(summary["extension_counts"], 20)]),
                "",
                "### File Counts by Top-level Folder",
                "",
                markdown_table(["Folder", "Files"], [[k, f"{v:,}"] for k, v in counter_table(summary["top_level_counts"], 20)]),
                "",
                "### File Counts by Second-level Folder",
                "",
                markdown_table(["Folder", "Files"], [[k, f"{v:,}"] for k, v in counter_table(summary["second_level_counts"], 25)]),
                "",
                "### Largest 20 Files",
                "",
                markdown_table(["Relative path", "Size"], [[r["relative_path"], human_size(int(r["file_size_bytes"]))] for r in summary["largest_20"]]),
                "",
                "### Smallest 20 Files",
                "",
                markdown_table(["Relative path", "Size"], [[r["relative_path"], human_size(int(r["file_size_bytes"]))] for r in summary["smallest_20"]]),
                "",
                "### Most Common Filename Patterns",
                "",
                markdown_table(["Pattern", "Files"], [[k, f"{v:,}"] for k, v in counter_table(summary["filename_pattern_counts"], 20)]),
                "",
                "### Most Common Folder Naming Patterns",
                "",
                markdown_table(["Pattern", "Files"], [[k, f"{v:,}"] for k, v in counter_table(summary["folder_pattern_counts"], 20)]),
                "",
            ]
        )
    report_path.write_text("\n".join(sections), encoding="utf-8")


def write_source_type_guess_summary(report_path: Path, rows_by_repo: dict[str, list[dict]]) -> None:
    lines = ["# Source Type Guess Summary", ""]
    for repo_name, rows in rows_by_repo.items():
        lines.extend([f"## {repo_name.replace('_', ' ').title()}", ""])
        grouped: dict[str, list[dict]] = defaultdict(list)
        for row in rows:
            grouped[row["detected_category"]].append(row)
        for category, category_rows in sorted(grouped.items(), key=lambda item: (-len(item[1]), item[0])):
            top_folders = counter_table(Counter(top_level(r["relative_path"]) for r in category_rows), 5)
            patterns = counter_table(Counter(filename_skeleton(r["file_name"]) for r in category_rows), 5)
            samples = sorted(r["relative_path"] for r in category_rows)[:10]
            lines.extend(
                [
                    f"### {category}",
                    "",
                    markdown_table(
                        ["Metric", "Value"],
                        [
                            ["Estimated file count", f"{len(category_rows):,}"],
                            ["Top folders", ", ".join(f"{folder} ({count})" for folder, count in top_folders) or "-"],
                            ["Common filename patterns", ", ".join(f"{pattern} ({count})" for pattern, count in patterns) or "-"],
                        ],
                    ),
                    "",
                    "Samples:",
                    "",
                    *[f"- `{sample}`" for sample in samples],
                    "",
                ]
            )
    report_path.write_text("\n".join(lines), encoding="utf-8")


def classify_extraction_filename_pattern(relative_path: str, filename: str) -> str:
    top = top_level(relative_path)
    name = Path(filename).stem
    if top == "prose":
        if re.match(r"^[A-Z0-9]+_Ch\d{3}_S\d{3}$", name):
            return "prose: CODE_ChNNN_SNNN"
        if re.match(r"^[A-Z0-9]+_Ch\d{3}$", name):
            return "prose: CODE_ChNNN"
        if re.match(r"^[A-Z0-9]+_S\d{3}$", name):
            return "prose: CODE_SNNN"
    if top == "verses":
        if re.match(r"^[A-Z0-9]+_\d{2}_\d{2}_\d{3}$", name):
            return "verses: CODE_CC_CC_VVV"
        if re.match(r"^[A-Z0-9]+_\d{2}_\d{3}$", name):
            return "verses: CODE_CC_VVV"
    if top == "letters":
        if re.match(r"^\d{4}-\d{2}-\d{2}_.+", name):
            return "letters: YYYY-MM-DD_subject"
        if re.match(r"^\d{6}.+", name):
            return "letters: yymmdd..."
    if top == "lectures":
        if re.match(r"^\d{6}[a-z0-9-]*$", name.lower()):
            return "lectures: yymmdd..."
        if re.match(r"^[A-Z0-9]+_S\d{3}$", name):
            return "lectures: CODE_SNNN"
    return f"{top}: other"


def write_extraction_filename_patterns(report_path: Path, rows: list[dict]) -> None:
    pattern_counter = Counter()
    pattern_samples = group_sample_map((classify_extraction_filename_pattern(r["relative_path"], r["file_name"]), r["relative_path"]) for r in rows)
    chapter_counter = Counter()
    section_counter = Counter()
    verse_counter = Counter()
    source_codes = Counter()
    for row in rows:
        pattern = classify_extraction_filename_pattern(row["relative_path"], row["file_name"])
        pattern_counter[pattern] += 1
        stem = Path(row["file_name"]).stem
        chapter_match = re.search(r"_Ch(\d{3})", stem)
        section_match = re.search(r"_S(\d{3})", stem)
        verse_match = re.search(r"_(\d{3})$", stem)
        code_match = re.match(r"^([A-Z0-9]+)_", stem)
        if chapter_match:
            chapter_counter[f"Ch{chapter_match.group(1)}"] += 1
        if section_match:
            section_counter[f"S{section_match.group(1)}"] += 1
        if verse_match and top_level(row["relative_path"]) == "verses":
            verse_counter[verse_match.group(1)] += 1
        if code_match:
            source_codes[code_match.group(1)] += 1
    lines = [
        "# Extraction-ready Filename Patterns",
        "",
        "## Major Pattern Groups",
        "",
        markdown_table(["Pattern", "Files"], [[k, f"{v:,}"] for k, v in counter_table(pattern_counter)]),
        "",
        "## Chapter Numbering Patterns",
        "",
        markdown_table(["Chapter token", "Files"], [[k, f"{v:,}"] for k, v in counter_table(chapter_counter, 30)]),
        "",
        "## Section Numbering Patterns",
        "",
        markdown_table(["Section token", "Files"], [[k, f"{v:,}"] for k, v in counter_table(section_counter, 30)]),
        "",
        "## Verse Numbering Patterns",
        "",
        markdown_table(["Verse token", "Files"], [[k, f"{v:,}"] for k, v in counter_table(verse_counter, 30)]),
        "",
        "## Source Code Abbreviations",
        "",
        markdown_table(["Code", "Files"], [[k, f"{v:,}"] for k, v in counter_table(source_codes, 30)]),
        "",
        "## Sample Paths by Pattern",
        "",
    ]
    for pattern, count in counter_table(pattern_counter):
        lines.extend([f"### {pattern} ({count:,})", ""])
        for sample in pattern_samples.get(pattern, [])[:10]:
            lines.append(f"- `{sample}`")
        lines.append("")
    report_path.write_text("\n".join(lines), encoding="utf-8")


def contains_metadata_table(lines: list[str]) -> bool:
    pipe_rows = 0
    for line in lines:
        stripped = line.strip()
        if stripped.count("|") >= 2:
            pipe_rows += 1
            if pipe_rows >= 3:
                return True
        else:
            pipe_rows = 0
    return False


def scan_markdown_headings(repo_root: Path, rows: list[dict]) -> list[dict]:
    output: list[dict] = []
    for row in rows:
        if row["file_extension"] not in MARKDOWN_EXTENSIONS:
            continue
        full_path = repo_root / Path(row["relative_path"])
        try:
            text = full_path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        lines = text.splitlines()
        h1 = [line[2:].strip() for line in lines if line.startswith("# ")]
        h2 = [line[3:].strip() for line in lines if line.startswith("## ")]
        h3 = [line[4:].strip() for line in lines if line.startswith("### ")][:10]
        joined_lower = "\n".join(lines).lower()
        term_hits = [term for term in FRONT_MATTER_TERMS if term.lower() in joined_lower]
        output.append(
            {
                "relative_path": row["relative_path"],
                "file_size_bytes": row["file_size_bytes"],
                "h1_headings": " || ".join(h1),
                "h2_headings": " || ".join(h2),
                "first_10_h3_headings": " || ".join(h3),
                "front_matter_terms_found": " || ".join(term_hits),
                "contains_separator_line": "yes" if any(line.strip() == "---" for line in lines) else "no",
                "appears_to_contain_metadata_table": "yes" if contains_metadata_table(lines) else "no",
                "heading_counts": f"H1={len(h1)}; H2={len(h2)}; H3_sampled={len(h3)}",
            }
        )
    return output


def write_markdown_structure_summary(report_path: Path, heading_rows: list[dict]) -> None:
    sorted_rows = sorted(heading_rows, key=lambda row: int(row["file_size_bytes"]), reverse=True)
    top_50 = sorted_rows[:50]
    representative = sorted_rows[:10] + sorted(heading_rows, key=lambda row: row["relative_path"])[:10]
    h1_counter = Counter()
    h2_counter = Counter()
    unusual = []
    for row in heading_rows:
        for item in filter(None, row["h1_headings"].split(" || ")):
            h1_counter[item] += 1
        for item in filter(None, row["h2_headings"].split(" || ")):
            h2_counter[item] += 1
        if row["appears_to_contain_metadata_table"] == "yes" or row["contains_separator_line"] == "yes":
            unusual.append(row["relative_path"])
    lines = [
        "# Original Markdown Structure Summary",
        "",
        "## Top 50 Markdown Files by Size",
        "",
        markdown_table(
            ["Relative path", "Size", "H1 count", "H2 count"],
            [
                [
                    row["relative_path"],
                    human_size(int(row["file_size_bytes"])),
                    str(len([x for x in row["h1_headings"].split(" || ") if x])),
                    str(len([x for x in row["h2_headings"].split(" || ") if x])),
                ]
                for row in top_50
            ],
        ),
        "",
        "## 20 Representative Examples",
        "",
        markdown_table(
            ["Relative path", "H1", "H2 sample", "H3 sample"],
            [[row["relative_path"], row["h1_headings"][:80] or "-", row["h2_headings"][:80] or "-", row["first_10_h3_headings"][:80] or "-"] for row in representative[:20]],
        ),
        "",
        "## Observed Heading Patterns",
        "",
        markdown_table(["H1 heading", "Files"], [[k, f"{v:,}"] for k, v in counter_table(h1_counter, 20)]),
        "",
        markdown_table(["H2 heading", "Files"], [[k, f"{v:,}"] for k, v in counter_table(h2_counter, 20)]),
        "",
        "## Warnings About Unusual Structures",
        "",
        f"- Files with separator lines or likely metadata tables: {len(unusual):,}",
        *[f"- `{path}`" for path in unusual[:20]],
        "",
    ]
    report_path.write_text("\n".join(lines), encoding="utf-8")


def normalized_key_set(keys: list[str]) -> str:
    return " | ".join(sorted(keys))


def scan_json_schema(repo_root: Path, rows: list[dict]) -> list[dict]:
    output: list[dict] = []
    for row in rows:
        if row["file_extension"] != ".json":
            continue
        full_path = repo_root / Path(row["relative_path"])
        try:
            data = json.loads(full_path.read_text(encoding="utf-8", errors="replace"))
        except Exception as exc:
            output.append(
                {
                    "relative_path": row["relative_path"],
                    "top_level_keys": f"[parse_error] {type(exc).__name__}",
                    "source_unit_type": "",
                    "authority_code": "",
                    "book_id_or_code": "",
                    "chapter_number": "",
                    "section_number": "",
                    "verse_number": "",
                    "has_paragraphs_array": "no",
                    "has_raw_text_or_content_text": "no",
                    "has_is_semantic_chunk": "no",
                    "reference_keys_present": "",
                    "is_semantic_chunk_value": "",
                    "json_type": type(None).__name__,
                }
            )
            continue
        if not isinstance(data, dict):
            output.append(
                {
                    "relative_path": row["relative_path"],
                    "top_level_keys": f"[non_object] {type(data).__name__}",
                    "source_unit_type": "",
                    "authority_code": "",
                    "book_id_or_code": "",
                    "chapter_number": "",
                    "section_number": "",
                    "verse_number": "",
                    "has_paragraphs_array": "no",
                    "has_raw_text_or_content_text": "no",
                    "has_is_semantic_chunk": "no",
                    "reference_keys_present": "",
                    "is_semantic_chunk_value": "",
                    "json_type": type(data).__name__,
                }
            )
            continue
        keys = list(data.keys())
        chapter_number = data.get("chapter_number", data.get("chapter", data.get("canto")))
        section_number = data.get("section_number", data.get("section"))
        verse_number = data.get("verse_number", data.get("verse_num"))
        book_value = data.get("book_id", data.get("book_code", data.get("book")))
        refs = [key for key in JSON_REFERENCE_KEYS if key in data]
        output.append(
            {
                "relative_path": row["relative_path"],
                "top_level_keys": normalized_key_set(keys),
                "source_unit_type": str(data.get("source_unit_type", "")),
                "authority_code": str(data.get("authority_code", "")),
                "book_id_or_code": str(book_value if book_value is not None else ""),
                "chapter_number": str(chapter_number if chapter_number is not None else ""),
                "section_number": str(section_number if section_number is not None else ""),
                "verse_number": str(verse_number if verse_number is not None else ""),
                "has_paragraphs_array": "yes" if isinstance(data.get("paragraphs"), list) or isinstance(data.get("purport_paragraphs"), list) else "no",
                "has_raw_text_or_content_text": "yes" if any(key in data for key in ["raw_text", "content_text", "verse_text", "translation"]) else "no",
                "has_is_semantic_chunk": "yes" if "is_semantic_chunk" in data else "no",
                "reference_keys_present": " | ".join(refs),
                "is_semantic_chunk_value": "missing" if "is_semantic_chunk" not in data else str(bool(data.get("is_semantic_chunk"))).lower(),
                "json_type": "object",
            }
        )
    return output


def percentage(numerator: int, denominator: int) -> str:
    return "0.0%" if denominator == 0 else f"{(numerator / denominator) * 100:.1f}%"


def write_json_schema_summary(report_path: Path, schema_rows: list[dict]) -> None:
    total = len(schema_rows)
    keyset_counter = Counter(row["top_level_keys"] for row in schema_rows)
    source_unit_counter = Counter("present" if row["source_unit_type"] else "missing" for row in schema_rows)
    authority_counter = Counter("present" if row["authority_code"] else "missing" for row in schema_rows)
    paragraphs_counter = Counter(row["has_paragraphs_array"] for row in schema_rows)
    raw_counter = Counter(row["has_raw_text_or_content_text"] for row in schema_rows)
    ref_counter = Counter("present" if row["reference_keys_present"] else "missing" for row in schema_rows)
    semantic_counter = Counter(row["is_semantic_chunk_value"] for row in schema_rows)
    keyset_samples = group_sample_map(((row["top_level_keys"], row["relative_path"]) for row in schema_rows), per_group=20)
    unusual = [(keys, count) for keys, count in counter_table(keyset_counter) if count <= max(2, math.ceil(total * 0.002))][:20]
    lines = [
        "# Extraction-ready Schema Summary",
        "",
        "## Summary Metrics",
        "",
        markdown_table(
            ["Metric", "Value"],
            [
                ["Total JSON files profiled", f"{total:,}"],
                ["Files with source_unit_type", percentage(source_unit_counter["present"], total)],
                ["Files with authority_code", percentage(authority_counter["present"], total)],
                ["Files with paragraphs array", percentage(paragraphs_counter["yes"], total)],
                ["Files with raw_text/content_text", percentage(raw_counter["yes"], total)],
                ["Files with parent/master/unit references", percentage(ref_counter["present"], total)],
                ["is_semantic_chunk = true", percentage(semantic_counter["true"], total)],
                ["is_semantic_chunk = false", percentage(semantic_counter["false"], total)],
                ["is_semantic_chunk missing", percentage(semantic_counter["missing"], total)],
            ],
        ),
        "",
        "## Most Common Key Sets",
        "",
        markdown_table(["Top-level keys", "Files"], [[k, f"{v:,}"] for k, v in counter_table(keyset_counter, 20)]),
        "",
        "## Top 20 Unusual Schema Patterns",
        "",
        markdown_table(["Top-level keys", "Files"], [[k, str(v)] for k, v in unusual]),
        "",
        "## Sample Files for Major Schema Patterns",
        "",
    ]
    for keyset, count in counter_table(keyset_counter, 20):
        lines.extend([f"### Pattern ({count:,} files)", "", f"`{keyset}`", ""])
        for sample in keyset_samples.get(keyset, [])[:20]:
            lines.append(f"- `{sample}`")
        lines.append("")
    report_path.write_text("\n".join(lines), encoding="utf-8")


def derive_original_codes(rows: list[dict]) -> Counter:
    codes = Counter()
    for row in rows:
        path_lower = row["relative_path"].lower()
        parts = Path(row["relative_path"]).parts
        first = parts[0].lower() if parts else ""
        stem = Path(row["relative_path"]).stem.lower()
        if first in KNOWN_SOURCE_CODES:
            codes[KNOWN_SOURCE_CODES[first]] += 1
        if stem in KNOWN_SOURCE_CODES:
            codes[KNOWN_SOURCE_CODES[stem]] += 1
        for slug, code in KNOWN_SOURCE_CODES.items():
            if slug in path_lower:
                codes[code] += 1
    return codes


def derive_extraction_codes(rows: list[dict]) -> Counter:
    codes = Counter()
    for row in rows:
        rel = row["relative_path"]
        parts = Path(rel).parts
        if not parts:
            continue
        top = parts[0]
        if top in {"prose", "verses"}:
            if len(parts) >= 3:
                codes[parts[1].upper()] += 1
            else:
                stem = Path(row["file_name"]).stem
                match = re.match(r"^([A-Z]{2,6})_", stem)
                if match:
                    codes[match.group(1)] += 1
        elif top == "letters":
            codes["LET"] += 1
        elif top == "lectures":
            codes["LEC"] += 1
    return codes


def mapping_examples(original_rows: list[dict], extraction_rows: list[dict], common_codes: list[str]) -> list[list[str]]:
    examples = []
    for code in common_codes[:20]:
        original_example = "-"
        for row in sorted(original_rows, key=lambda r: r["relative_path"]):
            path_lower = row["relative_path"].lower()
            if any(slug in path_lower and mapped == code for slug, mapped in KNOWN_SOURCE_CODES.items()):
                original_example = row["relative_path"]
                break
        extraction_example = "-"
        for row in sorted(extraction_rows, key=lambda r: r["relative_path"]):
            if re.match(fr"^(?:prose|verses)/{re.escape(code)}(?:/|_)", row["relative_path"]) or Path(row["file_name"]).stem.startswith(f"{code}_"):
                extraction_example = row["relative_path"]
                break
        examples.append([code, original_example, extraction_example])
    return examples


def write_mapping_hypothesis(report_path: Path, original_rows: list[dict], extraction_rows: list[dict]) -> None:
    original_codes = derive_original_codes(original_rows)
    extraction_codes = derive_extraction_codes(extraction_rows)
    common_codes = sorted(set(original_codes) & set(extraction_codes))
    original_only = sorted(set(original_codes) - set(extraction_codes))
    extraction_only = sorted(set(extraction_codes) - set(original_codes))
    lines = [
        "# Source Code Mapping Hypothesis",
        "",
        "## Likely Original Source Codes Found",
        "",
        markdown_table(["Code", "Signals"], [[k, f"{v:,}"] for k, v in counter_table(original_codes, 30)]),
        "",
        "## Likely Extraction-ready Source Codes Found",
        "",
        markdown_table(["Code", "Signals"], [[k, f"{v:,}"] for k, v in counter_table(extraction_codes, 30)]),
        "",
        "## Common to Both",
        "",
        ", ".join(common_codes) if common_codes else "_None identified._",
        "",
        "## Only in Original",
        "",
        ", ".join(original_only) if original_only else "_None identified._",
        "",
        "## Only in Extraction-ready",
        "",
        ", ".join(extraction_only) if extraction_only else "_None identified._",
        "",
        "## Likely Mapping Examples",
        "",
        markdown_table(["Code", "Original example", "Extraction-ready example"], mapping_examples(original_rows, extraction_rows, common_codes)),
        "",
    ]
    report_path.write_text("\n".join(lines), encoding="utf-8")


def build_final_report(report_path: Path, original_summary: dict, extraction_summary: dict, heading_rows: list[dict], schema_rows: list[dict], mapping_path: Path) -> None:
    original_heading_terms = sum(1 for row in heading_rows if row["front_matter_terms_found"])
    original_tables = sum(1 for row in heading_rows if row["appears_to_contain_metadata_table"] == "yes")
    extraction_total = len(schema_rows)
    extraction_source_unit = sum(1 for row in schema_rows if row["source_unit_type"])
    extraction_refs = sum(1 for row in schema_rows if row["reference_keys_present"])
    extraction_paragraphs = sum(1 for row in schema_rows if row["has_paragraphs_array"] == "yes")
    extraction_semantic = Counter(row["is_semantic_chunk_value"] for row in schema_rows)
    lines = [
        "# Final Structure Discovery Report",
        "",
        "## 1. Executive summary",
        "",
        f"- The original repo looks like a compact authoring source: {original_summary['total_files']:,} files across {original_summary['total_folders']:,} folders, dominated by large Markdown files and a few scripts.",
        f"- The extraction-ready repo looks like a decomposition target: {extraction_summary['total_files']:,} files across {extraction_summary['total_folders']:,} folders, dominated by JSON units organized under `prose`, `verses`, `letters`, and `lectures`.",
        "- Path-based categories suggest the extraction-ready repo is strongly source-type organized.",
        "",
        "## 2. Folder layout overview",
        "",
        "- Original top-level folders: `lectures-and-conversations`, `letters`, `scripts`, `sri-caitanya-caritamrta`, `srimad-bhagavatam`, plus standalone Markdown titles at repo root.",
        "- Extraction-ready top-level folders: `lectures`, `letters`, `prose`, `verses`.",
        "",
        "## 3. Total files/folders/size in each repo",
        "",
        markdown_table(
            ["Repo", "Files", "Folders", "Size", "Max depth"],
            [
                ["original", f"{original_summary['total_files']:,}", f"{original_summary['total_folders']:,}", human_size(original_summary["total_size_bytes"]), str(original_summary["max_depth"])],
                ["extraction_ready", f"{extraction_summary['total_files']:,}", f"{extraction_summary['total_folders']:,}", human_size(extraction_summary["total_size_bytes"]), str(extraction_summary["max_depth"])],
            ],
        ),
        "",
        "## 4. File extension distribution",
        "",
        markdown_table(
            ["Repo", "Top extensions"],
            [
                ["original", ", ".join(f"{ext} ({count})" for ext, count in counter_table(original_summary["extension_counts"], 8))],
                ["extraction_ready", ", ".join(f"{ext} ({count})" for ext, count in counter_table(extraction_summary["extension_counts"], 8))],
            ],
        ),
        "",
        "## 5. Top-level and second-level folder summaries",
        "",
        markdown_table(
            ["Repo", "Top-level leaders", "Second-level leaders"],
            [
                ["original", ", ".join(f"{n} ({c})" for n, c in counter_table(original_summary["top_level_counts"], 6)), ", ".join(f"{n} ({c})" for n, c in counter_table(original_summary["second_level_counts"], 6))],
                ["extraction_ready", ", ".join(f"{n} ({c})" for n, c in counter_table(extraction_summary["top_level_counts"], 6)), ", ".join(f"{n} ({c})" for n, c in counter_table(extraction_summary["second_level_counts"], 6))],
            ],
        ),
        "",
        "## 6. Detected source-type categories",
        "",
        markdown_table(
            ["Repo", "Category counts"],
            [
                ["original", ", ".join(f"{n} ({c})" for n, c in counter_table(original_summary["category_counts"]))],
                ["extraction_ready", ", ".join(f"{n} ({c})" for n, c in counter_table(extraction_summary["category_counts"]))],
            ],
        ),
        "",
        "## 7. Original Markdown heading patterns",
        "",
        f"- Markdown files with front matter terms: {original_heading_terms:,} of {len(heading_rows):,}.",
        f"- Markdown files with likely metadata tables: {original_tables:,}.",
        "- Common pattern: one H1 title, occasional H2 structural sections, repeated H3 units for letters/front matter/sections.",
        "",
        "## 8. Extraction-ready JSON schema patterns",
        "",
        f"- JSON files profiled: {extraction_total:,}.",
        f"- With `source_unit_type`: {percentage(extraction_source_unit, extraction_total)}.",
        f"- With paragraph arrays: {percentage(extraction_paragraphs, extraction_total)}.",
        f"- With parent/master/unit refs: {percentage(extraction_refs, extraction_total)}.",
        f"- `is_semantic_chunk`: true {percentage(extraction_semantic['true'], extraction_total)}, false {percentage(extraction_semantic['false'], extraction_total)}, missing {percentage(extraction_semantic['missing'], extraction_total)}.",
        "",
        "## 9. Extraction-ready filename patterns",
        "",
        "- Prose filenames strongly suggest chapter and section slicing with `CODE_ChNNN_SNNN`.",
        "- Verse filenames strongly suggest book/chapter/verse slicing with `CODE_CC_CC_VVV` style tokens.",
        "- Letters and lectures are likely date-segmented, with some additional raw/segmented sub-structures.",
        "",
        "## 10. Source-code mapping hypothesis",
        "",
        f"- See `{mapping_path.name}` for detailed mappings and examples.",
        "- Shared codes likely include canonical abbreviations such as `SB`, `CC`, `BG`, `NOI`, `KRSNA`, and multiple prose-book codes.",
        "",
        "## 11. Important structural observations",
        "",
        "- The original repo mixes root-level standalone books with major multi-canto/multi-lila subtrees and dated correspondence/transcript subtrees.",
        "- The extraction-ready repo appears normalized by source type first and source code second, which will make downstream validation more systematic.",
        "- Original Markdown files are coarse-grained; extraction-ready JSON files are fine-grained.",
        "",
        "## 12. Questions we need to answer before full validation",
        "",
        "1. What is the intended one-to-many mapping between each original Markdown file and extraction-ready JSON units?",
        "2. Are letters and lectures expected to preserve original yearly grouping, or only source identity and chronology?",
        "3. Which JSON key sets are canonical versus exceptional?",
        "4. Which source codes are authoritative when original filenames are slugs rather than abbreviations?",
        "",
        "## 13. Recommended next-step validation strategy",
        "",
        "1. Lock a source-code mapping table between original slugs/folders and extraction-ready codes.",
        "2. Validate one representative sample per major source type and schema pattern before scaling to full repo comparison.",
        "3. Compare expected unit counts per source after defining the validation grain for chapters, sections, verses, letters, and transcript segments.",
        "4. Only then move to content alignment and extraction-quality checks.",
        "",
    ]
    report_path.write_text("\n".join(lines), encoding="utf-8")


def write_executive_summary(report_path: Path, original_summary: dict, extraction_summary: dict, schema_rows: list[dict]) -> None:
    source_unit = sum(1 for row in schema_rows if row["source_unit_type"])
    paragraphs = sum(1 for row in schema_rows if row["has_paragraphs_array"] == "yes")
    refs = sum(1 for row in schema_rows if row["reference_keys_present"])
    total = len(schema_rows)
    lines = [
        "# Executive Summary",
        "",
        f"The original repo is a relatively compact source repository with {original_summary['total_files']:,} files and {original_summary['total_folders']:,} folders. Its structure centers on large Markdown books, dated letter compilations, and year-based lecture/conversation material. At the top level it mixes major canonical subtrees such as `srimad-bhagavatam` and `sri-caitanya-caritamrta` with standalone book files like `science-of-self-realization.md` and `topmost-yoga-system.md`.",
        "",
        f"The extraction-ready repo is a much more granular repository with {extraction_summary['total_files']:,} files and {extraction_summary['total_folders']:,} folders. Its top-level organization is clearly by source type: `prose`, `verses`, `letters`, and `lectures`. Within those buckets, filenames and folders strongly suggest source-code-based grouping and unitized outputs such as chapter sections, verses, and segmented transcript units.",
        "",
        "The extraction-ready repo does appear to be organized by source type. The strongest signal is `verses/<CODE>` for scripture-style sources and `prose/<CODE>` for prose books, with filename schemes like `CODE_ChNNN_SNNN` and `CODE_CC_CC_VVV`. That means the next audit can likely be designed around a source-type-first validation strategy rather than treating the repo as one flat extraction output.",
        "",
        "Before the full audit, several points need clarification. We need an authoritative mapping from original slugs and folder names to extraction-ready source codes. We also need to confirm the expected unit grain for each family: verses, prose sections, letters, lectures, and segmented/raw transcript variants. Finally, we need to decide which JSON schema variants are canonical and which represent special cases.",
        "",
        f"The next audit prompt should focus on a controlled comparison plan rather than broad text matching. Use the generated reports to choose one representative sample from each major source type and schema pattern, then validate count expectations, path conventions, and source-code mappings before comparing textual content. The JSON profile also shows how often `source_unit_type` ({percentage(source_unit, total)}), paragraph arrays ({percentage(paragraphs, total)}), and parent/master/unit references ({percentage(refs, total)}) appear, which should shape the next prompt's validation rules.",
        "",
    ]
    report_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Lightweight structure scanner for KCKE audit.")
    parser.add_argument("original_repo", type=Path)
    parser.add_argument("extraction_repo", type=Path)
    parser.add_argument("--output-root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()

    output_root = args.output_root
    reports_dir = output_root / "reports"
    ensure_dir(reports_dir)

    original_config = RepoConfig("original", args.original_repo, reports_dir / "original_file_inventory.csv")
    extraction_config = RepoConfig("extraction_ready", args.extraction_repo, reports_dir / "extraction_ready_file_inventory.csv")

    inventory_fields = [
        "repo_name",
        "relative_path",
        "parent_folder",
        "file_name",
        "file_extension",
        "file_size_bytes",
        "depth_level",
        "modified_date",
        "detected_category",
    ]

    original_rows, original_folder_count, original_max_depth = inventory_repo(original_config)
    extraction_rows, extraction_folder_count, extraction_max_depth = inventory_repo(extraction_config)
    write_csv(original_config.inventory_csv, original_rows, inventory_fields)
    write_csv(extraction_config.inventory_csv, extraction_rows, inventory_fields)

    original_summary = summarize_repo(original_rows, original_folder_count, original_max_depth)
    extraction_summary = summarize_repo(extraction_rows, extraction_folder_count, extraction_max_depth)
    write_folder_structure_summary(reports_dir / "folder_structure_summary.md", original_summary, extraction_summary)
    write_source_type_guess_summary(reports_dir / "source_type_guess_summary.md", {"original": original_rows, "extraction_ready": extraction_rows})
    write_extraction_filename_patterns(reports_dir / "extraction_ready_filename_patterns.md", extraction_rows)

    heading_rows = scan_markdown_headings(original_config.root, original_rows)
    write_csv(
        reports_dir / "original_markdown_heading_patterns.csv",
        heading_rows,
        [
            "relative_path",
            "file_size_bytes",
            "h1_headings",
            "h2_headings",
            "first_10_h3_headings",
            "front_matter_terms_found",
            "contains_separator_line",
            "appears_to_contain_metadata_table",
            "heading_counts",
        ],
    )
    write_markdown_structure_summary(reports_dir / "original_markdown_structure_summary.md", heading_rows)

    schema_rows = scan_json_schema(extraction_config.root, extraction_rows)
    write_csv(
        reports_dir / "extraction_ready_json_schema_profile.csv",
        schema_rows,
        [
            "relative_path",
            "top_level_keys",
            "source_unit_type",
            "authority_code",
            "book_id_or_code",
            "chapter_number",
            "section_number",
            "verse_number",
            "has_paragraphs_array",
            "has_raw_text_or_content_text",
            "has_is_semantic_chunk",
            "reference_keys_present",
            "is_semantic_chunk_value",
            "json_type",
        ],
    )
    write_json_schema_summary(reports_dir / "extraction_ready_schema_summary.md", schema_rows)

    mapping_path = reports_dir / "source_code_mapping_hypothesis.md"
    write_mapping_hypothesis(mapping_path, original_rows, extraction_rows)
    build_final_report(reports_dir / "FINAL_STRUCTURE_DISCOVERY_REPORT.md", original_summary, extraction_summary, heading_rows, schema_rows, mapping_path)
    write_executive_summary(reports_dir / "EXECUTIVE_SUMMARY.md", original_summary, extraction_summary, schema_rows)


if __name__ == "__main__":
    main()
