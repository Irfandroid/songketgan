"""Audit a flat image dataset: count, exact duplicates, and resolutions.

Usage:
    python scripts/audit_dataset.py --path dataset_256
"""
import argparse
import hashlib
import json
import os
from collections import Counter

from PIL import Image


def audit(root):
    files = [f for f in os.listdir(root) if os.path.isfile(os.path.join(root, f))]
    hashes = Counter()
    sizes = Counter()
    failures = []

    for name in files:
        path = os.path.join(root, name)
        try:
            with open(path, "rb") as handle:
                digest = hashlib.sha256(handle.read()).hexdigest()
            hashes[digest] += 1
        except OSError as exc:
            failures.append({"file": name, "error": str(exc)})
            continue

        try:
            with Image.open(path) as image:
                sizes[f"{image.width}x{image.height}"] += 1
        except Exception as exc:  # noqa: BLE001 - report, do not abort the audit
            failures.append({"file": name, "error": str(exc)})

    unique = len(hashes)
    duplicates = sum(count - 1 for count in hashes.values() if count > 1)
    assert unique + duplicates == sum(hashes.values())
    assert sum(hashes.values()) <= len(files)

    return {
        "files": len(files),
        "unique": unique,
        "exact_duplicate_extra_files": duplicates,
        "resolutions": dict(sizes.most_common()),
        "failures": failures[:20],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--path", required=True)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    result = audit(args.path)
    print(json.dumps(result, indent=2) if args.json else result)


if __name__ == "__main__":
    main()
