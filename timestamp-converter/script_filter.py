#!/usr/bin/env python3
from __future__ import annotations

import json
import sys

from timestamp_converter import build_items, parse_query


def main() -> int:
    query = " ".join(sys.argv[1:]).strip()
    parsed = parse_query(query)
    print(json.dumps({"items": build_items(parsed)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
