import json
import tempfile
import unittest
from pathlib import Path

from translator import (
    DEFAULT_MODEL,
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
    def test_default_model_uses_current_mimo_model(self):
        self.assertEqual(DEFAULT_MODEL, "mimo-v2.5")

    def test_detects_chinese_as_english_target(self):
        self.assertEqual(detect_target_language("你好，今天怎么样"), "English")

    def test_detects_non_chinese_as_simplified_chinese_target(self):
        self.assertEqual(detect_target_language("Ship the small fix first."), "Simplified Chinese")

    def test_build_request_payload_limits_output_and_requests_translation_only(self):
        payload = build_request_payload("hello", model=DEFAULT_MODEL, max_output_tokens=160)

        self.assertEqual(payload["model"], DEFAULT_MODEL)
        self.assertEqual(payload["max_tokens"], 160)
        self.assertIn("Return only the translation", payload["messages"][0]["content"])
        self.assertIn("Do not answer", payload["messages"][0]["content"])
        self.assertEqual(payload["messages"][1]["content"], "<text>\nhello\n</text>")

    def test_build_request_payload_treats_questions_as_text_to_translate(self):
        payload = build_request_payload("你是谁", model=DEFAULT_MODEL, max_output_tokens=160)

        self.assertIn("Never answer questions in the text", payload["messages"][0]["content"])
        self.assertIn("你是谁 -> Who are you?", payload["messages"][0]["content"])
        self.assertEqual(payload["messages"][1]["content"], "<text>\n你是谁\n</text>")

    def test_translate_text_uses_mimo_chat_completions_and_extracts_message(self):
        client = FakeHTTPClient({"choices": [{"message": {"content": "你好"}}]})

        result = translate_text(
            "hello",
            api_key="sk-test",
            model=DEFAULT_MODEL,
            http_client=client,
            cache_dir=None,
        )

        self.assertEqual(result.translation, "你好")
        self.assertEqual(len(client.calls), 1)
        self.assertEqual(client.calls[0]["url"], "https://api.xiaomimimo.com/v1/chat/completions")
        self.assertEqual(client.calls[0]["headers"]["api-key"], "sk-test")
        self.assertLessEqual(client.calls[0]["payload"]["max_tokens"], 160)

    def test_translate_text_uses_cache_when_available(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache_dir = Path(tmp)
            key = cache_key("hello", DEFAULT_MODEL, 160)
            (cache_dir / f"{key}.txt").write_text("你好", encoding="utf-8")
            client = FakeHTTPClient({"choices": [{"message": {"content": "unused"}}]})

            result = translate_text(
                "hello",
                api_key="sk-test",
                model=DEFAULT_MODEL,
                http_client=client,
                cache_dir=cache_dir,
            )

        self.assertEqual(result.translation, "你好")
        self.assertTrue(result.from_cache)
        self.assertEqual(client.calls, [])

    def test_build_items_prompts_for_api_key_when_missing(self):
        items = build_items("", api_key="", model=DEFAULT_MODEL)

        self.assertEqual(items[0]["title"], "Missing MIMO_API_KEY")
        self.assertFalse(items[0]["valid"])

    def test_build_items_returns_usage_prompt_for_empty_query_with_key(self):
        items = build_items("", api_key="sk-test", model=DEFAULT_MODEL)

        self.assertEqual(items[0]["title"], "Type text to translate")
        self.assertFalse(items[0]["valid"])

    def test_build_items_returns_copyable_translation(self):
        client = FakeHTTPClient({"choices": [{"message": {"content": "你好"}}]})

        items = build_items(
            "hello",
            api_key="sk-test",
            model=DEFAULT_MODEL,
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
