#!/usr/bin/env python3
import argparse
import hashlib
import json
from pathlib import Path


def sha256_digest(file_path: Path) -> str:
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(8192):
            h.update(chunk)
    return h.hexdigest()


def _matches_prefix(rel_posix: str, prefixes: list[str]) -> bool:
    for prefix in prefixes:
        p = prefix.strip("/")
        if rel_posix == p or rel_posix.startswith(p + "/"):
            return True
    return False


def generate_hash_entries(
    input_dir: str,
    source: str = "prebuilt",
    include_prefixes: list[str] | None = None,
    exclude_prefixes: list[str] | None = None,
) -> list[dict]:
    root = Path(input_dir)
    entries = []
    for file_path in sorted(root.rglob("*")):
        if not file_path.is_file():
            continue
        rel_posix = file_path.relative_to(root).as_posix()
        if include_prefixes and not _matches_prefix(rel_posix, include_prefixes):
            continue
        if exclude_prefixes and _matches_prefix(rel_posix, exclude_prefixes):
            continue
        entries.append({
            "file": rel_posix,
            "source": source,
            "sha256": sha256_digest(file_path),
        })
    return entries


def main():
    ap = argparse.ArgumentParser(description="Generate sha256 manifest for a prebuilt directory.")
    ap.add_argument("dir", help="Input directory to hash.")
    ap.add_argument("output", nargs="?", default="hash.json", help="Output JSON path.")
    ap.add_argument("--source", default="prebuilt", help="Source label for manifest entries.")
    ap.add_argument(
        "--include-prefix",
        action="append",
        default=[],
        help="Only include relative paths under this prefix (repeatable).",
    )
    ap.add_argument(
        "--exclude-prefix",
        action="append",
        default=[],
        help="Exclude relative paths under this prefix (repeatable).",
    )
    args = ap.parse_args()

    entries = generate_hash_entries(
        args.dir,
        source=args.source,
        include_prefixes=args.include_prefix,
        exclude_prefixes=args.exclude_prefix,
    )
    result = {"hash": entries}

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
        f.write("\n")

    print(f"Wrote {args.output}, {len(entries)} entries")


if __name__ == "__main__":
    main()

