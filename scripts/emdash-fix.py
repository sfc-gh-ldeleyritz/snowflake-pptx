#!/usr/bin/env python3
"""
Scan a YAML spec file for em-dash (U+2014) and en-dash (U+2013) characters
and replace them in-place.

  em-dash (—) -> colon (:)
  en-dash (–) -> hyphen (-)

Usage:
    python3 emdash-fix.py <spec.yaml>
"""
import sys

EM_DASH = "\u2014"
EN_DASH = "\u2013"


def main():
    if len(sys.argv) != 2:
        print("Usage: emdash-fix.py <spec.yaml>")
        sys.exit(1)

    path = sys.argv[1]
    with open(path, encoding="utf-8") as f:
        content = f.read()

    fixed = content.replace(EM_DASH, ":").replace(EN_DASH, "-")

    if fixed == content:
        print(f"No em/en-dashes found in {path}")
        sys.exit(0)

    with open(path, "w", encoding="utf-8") as f:
        f.write(fixed)

    em_count = content.count(EM_DASH)
    en_count = content.count(EN_DASH)
    parts = []
    if em_count:
        parts.append(f"{em_count} em-dash(es) -> ':'")
    if en_count:
        parts.append(f"{en_count} en-dash(es) -> '-'")
    print(f"Fixed in {path}: {', '.join(parts)}")


if __name__ == "__main__":
    main()
