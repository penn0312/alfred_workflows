from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from zoneinfo import ZoneInfo


LOCAL_TZ = datetime.now().astimezone().tzinfo or ZoneInfo("Asia/Shanghai")


@dataclass(frozen=True)
class ParsedQuery:
    mode: str
    query: str
    dt: Optional[datetime] = None
    seconds: Optional[int] = None
    millis: Optional[int] = None
    error: Optional[str] = None


def parse_query(query: str, now: Optional[datetime] = None, tz=LOCAL_TZ) -> ParsedQuery:
    raw = query.strip()
    if raw == "" or raw.lower() == "now":
        current = now or datetime.now(tz)
        current = _ensure_tz(current, tz)
        return _parsed("now", raw, current, tz)

    if re.fullmatch(r"[+-]?\d{10}(\.\d+)?", raw):
        seconds_float = float(raw)
        dt = datetime.fromtimestamp(seconds_float, tz)
        return _parsed("timestamp", raw, dt, tz)

    if re.fullmatch(r"[+-]?\d{13}", raw):
        millis = int(raw)
        dt = datetime.fromtimestamp(millis / 1000, tz)
        return _parsed("timestamp", raw, dt, tz)

    parsed_dt = _parse_datetime(raw, tz)
    if parsed_dt is not None:
        return _parsed("datetime", raw, parsed_dt, tz)

    return ParsedQuery(mode="error", query=raw, error="无法识别时间或时间戳")


def build_items(parsed: ParsedQuery, tz=LOCAL_TZ) -> List[Dict[str, Any]]:
    if parsed.mode == "error" or parsed.dt is None:
        return [
            {
                "title": "无法识别时间或时间戳",
                "subtitle": "示例：ts、ts now、ts 1718179200、ts 1718179200000、ts 2026-06-12 10:30",
                "valid": False,
                "icon": {"path": "icon.png"},
            }
        ]

    dt = _ensure_tz(parsed.dt, tz)
    seconds = int(dt.timestamp())
    millis = int(dt.timestamp() * 1000)
    local_text = dt.strftime("%Y-%m-%d %H:%M:%S")
    iso_text = dt.isoformat(timespec="seconds")
    utc_text = dt.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    if parsed.mode == "now":
        return [
            _copy_item(str(seconds), "秒级 Unix 时间戳"),
            _copy_item(str(millis), "毫秒级 Unix 时间戳"),
            _copy_item(local_text, "本地时间"),
            _copy_item(iso_text, "ISO 8601"),
            _copy_item(utc_text, "UTC 时间"),
        ]

    return [
        _copy_item(local_text, "本地时间"),
        _copy_item(iso_text, "ISO 8601"),
        _copy_item(utc_text, "UTC 时间"),
        _copy_item(str(seconds), "秒级 Unix 时间戳"),
        _copy_item(str(millis), "毫秒级 Unix 时间戳"),
    ]


def _parsed(mode: str, query: str, dt: datetime, tz) -> ParsedQuery:
    dt = _ensure_tz(dt, tz)
    return ParsedQuery(
        mode=mode,
        query=query,
        dt=dt,
        seconds=int(dt.timestamp()),
        millis=int(dt.timestamp() * 1000),
    )


def _ensure_tz(dt: datetime, tz) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=tz)
    return dt.astimezone(tz)


def _parse_datetime(raw: str, tz) -> Optional[datetime]:
    normalized = raw.strip().replace("/", "-")
    normalized = normalized.replace("T", " ")
    if normalized.endswith("Z"):
        try:
            return datetime.fromisoformat(normalized[:-1]).replace(tzinfo=timezone.utc).astimezone(tz)
        except ValueError:
            return None

    formats = [
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%Y-%m-%d",
        "%Y%m%d%H%M%S",
        "%Y%m%d",
    ]
    for fmt in formats:
        try:
            dt = datetime.strptime(normalized, fmt)
            return dt.replace(tzinfo=tz)
        except ValueError:
            pass

    try:
        dt = datetime.fromisoformat(normalized)
    except ValueError:
        return None

    return _ensure_tz(dt, tz)


def _copy_item(title: str, subtitle: str) -> Dict[str, Any]:
    return {
        "title": title,
        "subtitle": f"{subtitle} - Enter 复制",
        "arg": title,
        "text": {"copy": title, "largetype": title},
        "valid": True,
        "icon": {"path": "icon.png"},
    }
