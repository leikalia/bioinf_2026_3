#!/usr/bin/env python3

import re
import sys
from pathlib import Path


def parse_mapped_percent(flagstat_path: str) -> float:
    text = Path(flagstat_path).read_text(encoding="utf-8")

    match = re.search(r"mapped\s+\(([\d.]+)%", text)
    if not match:
        raise ValueError("Could not find mapped percent in flagstat file")

    return float(match.group(1))


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: parse_flagstat.py <flagstat.txt>", file=sys.stderr)
        sys.exit(2)

    percent = parse_mapped_percent(sys.argv[1])
    print(percent)


if __name__ == "__main__":
    main()
