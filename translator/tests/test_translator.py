import json
import tempfile
import unittest
from pathlib import Path

from translator import (
    build_items,
    build_request_payload,
    cache_key,
    detect_target_language,
    translate_text,
)


class FakeHTTPClient:
    def __init__(self, body):
        self.body = body
        self.calls = []

    def post_json(self, url, headers, payload, timeout):
        self.calls.append(
            {
                "url": url,
                "headers": headers,
                "payload": payload,
                "timeout": timeout,
            }
        )
        return self.body


class TranslatorTests(unittest.TestCase):
    def test_detects_chinese_as_english_target(self):
        self.assertEqual(detect_target_language("你好，今天怎么样"), "English")

    def test_detects_non_chinese_as_simplified_chinese_target(self):
        self.assertEqual(detect_target_language("Ship the small fix first."), "Simplified Chinese")

    def test_build_request_payload_limits_output_and_requests_translation_only(self):
        payload = build_request_payload("hello", model="gpt-5-nano", max_output_tokens=160)

        self.assertEqual(payload["model"], "gpt-5-nano")
        self.assertEqual(payload["max_output_tokens"], 160)
        self.assertIn("Return only the translation", payload["instructions"])
        self.assertEqual(payload["input"], "hello")

    def test_translate_text_uses_responses_api_and_extracts_output_text(self):
        client = FakeHTTPClient({"output_text": "你好"})

        result = translate_text(
            "hello",
            api_key="sk-test",
            model="gpt-5-nano",
            http_client=client,
            cache_dir=None,
        )

        self.assertEqual(result.translation, "你好")
        self.assertEqual(len(client.calls), 1)
        self.assertEqual(client.calls[0]["url"], "https://api.openai.com/v1/responses")
        self.assertEqual(client.calls[0]["headers"]["Authorization"], "Bearer sk-test")
        self.assertLessEqual(client.calls[0]["payload"]["max_output_tokens"], 160)

    def test_translate_text_uses_cache_when_available(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache_dir = Path(tmp)
            key = cache_key("hello", "gpt-5-nano", 160)
            (cache_dir / f"{key}.txt").write_text("你好", encoding="utf-8")
            client = FakeHTTPClient({"output_text": "unused"})

            result = translate_text(
                "hello",
                api_key="sk-test",
                model="gpt-5-nano",
                http_client=client,
                cache_dir=cache_dir,
            )

        self.assertEqual(result.translation, "你好")
        self.assertTrue(result.from_cache)
        self.assertEqual(client.calls, [])

    def test_build_items_prompts_for_api_key_when_missing(self):
        items = build_items("", api_key="", model="gpt-5-nano")

        self.assertEqual(items[0]["title"], "Missing OPENAI_API_KEY")
        self.assertFalse(items[0]["valid"])

    def test_build_items_returns_usage_prompt_for_empty_query_with_key(self):
        items = build_items("", api_key="sk-test", model="gpt-5-nano")

        self.assertEqual(items[0]["title"], "Type text to translate")
        self.assertFalse(items[0]["valid"])

    def test_build_items_returns_copyable_translation(self):
        client = FakeHTTPClient({"output_text": "你好"})

        items = build_items(
            "hello",
            api_key="sk-test",
            model="gpt-5-nano",
            http_client=client,
            cache_dir=None,
        )

        self.assertEqual(items[0]["title"], "你好")
        self.assertEqual(items[0]["arg"], "你好")
        self.assertTrue(items[0]["valid"])
        encoded = json.dumps({"items": items}, ensure_ascii=False)
        self.assertIn("你好", encoded)


if __name__ == "__main__":
    unittest.main()
