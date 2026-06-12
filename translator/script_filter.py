#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import sys

from translator import DEFAULT_MODEL, build_items, default_cache_dir


def main() -> int:
    query = " ".join(sys.argv[1:]).strip()
    api_key = (os.environ.get("MIMO_API_KEY") or os.environ.get("OPENAI_API_KEY", "")).strip()
    model = (os.environ.get("MIMO_MODEL") or os.environ.get("OPENAI_MODEL", DEFAULT_MODEL)).strip() or DEFAULT_MODEL
    items = build_items(query, api_key=api_key, model=model, cache_dir=default_cache_dir())
    print(json.dumps({"items": items}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
