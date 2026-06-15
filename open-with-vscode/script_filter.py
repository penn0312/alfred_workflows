#!/usr/bin/env python3
from __future__ import annotations

import json
import sys

from open_with_vscode import build_items


def main() -> int:
    query = " ".join(sys.argv[1:]).strip()
    print(json.dumps({"items": build_items(query)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
