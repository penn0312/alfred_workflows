import json
import unittest
from datetime import datetime
from zoneinfo import ZoneInfo

from timestamp_converter import build_items, parse_query


TZ = ZoneInfo("Asia/Shanghai")


class TimestampConverterTests(unittest.TestCase):
    def test_empty_query_returns_current_time_formats(self):
        now = datetime(2026, 6, 12, 10, 30, 45, 123000, tzinfo=TZ)

        parsed = parse_query("", now=now, tz=TZ)

        self.assertEqual(parsed.mode, "now")
        self.assertEqual(parsed.dt, now)

        items = build_items(parsed, tz=TZ)
        titles = [item["title"] for item in items]
        self.assertIn("1781231445", titles)
        self.assertIn("1781231445123", titles)
        self.assertIn("2026-06-12 10:30:45", titles)
        self.assertIn("2026-06-12T10:30:45+08:00", titles)

    def test_seconds_timestamp_converts_to_local_and_utc(self):
        parsed = parse_query("1718179200", tz=TZ)

        self.assertEqual(parsed.mode, "timestamp")
        self.assertEqual(parsed.dt.strftime("%Y-%m-%d %H:%M:%S"), "2024-06-12 16:00:00")

        items = build_items(parsed, tz=TZ)
        titles = [item["title"] for item in items]
        self.assertIn("2024-06-12 16:00:00", titles)
        self.assertIn("2024-06-12 08:00:00 UTC", titles)
        self.assertIn("1718179200", titles)
        self.assertIn("1718179200000", titles)

    def test_milliseconds_timestamp_converts_to_local_time(self):
        parsed = parse_query("1718179200123", tz=TZ)

        self.assertEqual(parsed.mode, "timestamp")
        self.assertEqual(parsed.dt.strftime("%Y-%m-%d %H:%M:%S"), "2024-06-12 16:00:00")
        self.assertEqual(parsed.millis, 1718179200123)

    def test_local_datetime_string_converts_to_timestamps(self):
        parsed = parse_query("2026-06-12 10:30", tz=TZ)

        self.assertEqual(parsed.mode, "datetime")
        self.assertEqual(parsed.seconds, 1781231400)
        self.assertEqual(parsed.millis, 1781231400000)

    def test_local_date_string_defaults_to_midnight(self):
        parsed = parse_query("2026-06-12", tz=TZ)

        self.assertEqual(parsed.mode, "datetime")
        self.assertEqual(parsed.dt.strftime("%Y-%m-%d %H:%M:%S"), "2026-06-12 00:00:00")

    def test_unrecognized_query_returns_help_item(self):
        parsed = parse_query("not a time", tz=TZ)

        self.assertEqual(parsed.mode, "error")
        items = build_items(parsed, tz=TZ)
        self.assertEqual(items[0]["title"], "无法识别时间或时间戳")

    def test_script_filter_items_are_json_serializable(self):
        parsed = parse_query("1718179200", tz=TZ)
        payload = {"items": build_items(parsed, tz=TZ)}

        encoded = json.dumps(payload, ensure_ascii=False)

        self.assertIn("2024-06-12 16:00:00", encoded)


if __name__ == "__main__":
    unittest.main()
