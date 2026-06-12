#!/usr/bin/env python3
from __future__ import annotations

import json
import os

from ip_address import build_items, collect_addresses


def main() -> int:
    addresses = collect_addresses(os.environ.get("service"))
    print(json.dumps({"items": build_items(addresses)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
