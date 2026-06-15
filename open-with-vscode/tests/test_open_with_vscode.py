from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from open_with_vscode import build_items, is_path_query, resolve_path_query, search_files


class OpenWithVSCodeTests(unittest.TestCase):
    def test_is_path_query_detects_common_paths(self) -> None:
        self.assertTrue(is_path_query("~/Desktop"))
        self.assertTrue(is_path_query("/tmp"))
        self.assertTrue(is_path_query("./README.md"))
        self.assertTrue(is_path_query("../project"))
        self.assertFalse(is_path_query("config yaml"))

    def test_is_path_query_detects_paths_relative_to_root(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "src").mkdir()
            (root / "src" / "main.py").write_text("", encoding="utf-8")

            self.assertTrue(is_path_query("src/main.py", root=root))
            self.assertFalse(is_path_query("src/missing.py", root=root))

    def test_resolve_path_query_expands_relative_to_root(self) -> None:
        root = Path("/tmp/example")
        self.assertEqual(resolve_path_query("src/main.py", root), root / "src/main.py")

    def test_empty_query_opens_current_root(self) -> None:
        root = Path("/tmp/example")
        items = build_items("", root=root, selection=[])
        self.assertEqual(items[0]["arg"], str(root))
        self.assertIn("Open current Finder folder", str(items[0]["title"]))

    def test_path_query_returns_open_path_item(self) -> None:
        root = Path("/tmp/example")
        items = build_items("~/Desktop", root=root, selection=[])
        self.assertEqual(items[0]["arg"], str(Path.home() / "Desktop"))
        self.assertIn("Open ~/Desktop", str(items[0]["title"]))

    def test_relative_path_query_returns_open_path_item(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "src").mkdir()
            (root / "src" / "main.py").write_text("", encoding="utf-8")

            items = build_items("src/main.py", root=root, selection=[])

        self.assertEqual(items[0]["arg"], str(root / "src" / "main.py"))
        self.assertIn("Open src/main.py", str(items[0]["title"]))

    def test_workflow_cwd_file_does_not_force_path_query_when_root_lacks_it(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            items = build_items("README.md", root=root, selection=[])

        self.assertEqual(items[0]["valid"], False)
        self.assertIn("Search root", str(items[0]["subtitle"]))

    def test_search_files_matches_all_terms_and_skips_dirs(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "src" / "user").mkdir(parents=True)
            (root / "src" / "user" / "api.py").write_text("", encoding="utf-8")
            (root / "src" / "api.py").write_text("", encoding="utf-8")
            (root / "node_modules" / "user").mkdir(parents=True)
            (root / "node_modules" / "user" / "api.js").write_text("", encoding="utf-8")

            results = search_files(root, "user api")

        self.assertEqual([result.relative_path for result in results], ["src/user/api.py"])

    def test_search_files_limits_results(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for index in range(10):
                (root / f"match-{index}.txt").write_text("", encoding="utf-8")

            results = search_files(root, "match", limit=3)

        self.assertEqual(len(results), 3)

    def test_build_items_returns_file_items_for_search(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "config.yaml").write_text("", encoding="utf-8")

            items = build_items("config", root=root, selection=[])

        self.assertEqual(items[0]["title"], "config.yaml")
        self.assertEqual(items[0]["subtitle"], "config.yaml")
        self.assertEqual(items[0]["type"], "file")

    def test_build_items_returns_invalid_item_when_no_results(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            items = build_items("missing", root=Path(directory), selection=[])

        self.assertEqual(items[0]["valid"], False)
        self.assertIn("No matching files", str(items[0]["title"]))

    def test_build_items_returns_invalid_item_when_finder_root_is_unavailable(self) -> None:
        with patch("open_with_vscode.get_finder_current_folder", return_value=None):
            items = build_items("config", root=None, selection=[])

        self.assertEqual(items[0]["valid"], False)
        self.assertIn("Cannot read Finder folder", str(items[0]["title"]))

    def test_absolute_path_query_works_when_finder_root_is_unavailable(self) -> None:
        with patch("open_with_vscode.get_finder_current_folder", return_value=None):
            items = build_items("~/Desktop", root=None, selection=[])

        self.assertEqual(items[0]["arg"], str(Path.home() / "Desktop"))
        self.assertIn("Open ~/Desktop", str(items[0]["title"]))

    def test_empty_query_opens_single_selected_item(self) -> None:
        selected = Path("/tmp/example/src/main.py")
        items = build_items("", root=Path("/tmp/example"), selection=[selected])

        self.assertEqual(items[0]["arg"], str(selected))
        self.assertEqual(items[0]["type"], "file")
        self.assertIn("Open selected item", str(items[0]["title"]))

    def test_empty_query_lists_multiple_selected_items(self) -> None:
        selected = [Path("/tmp/example/README.md"), Path("/tmp/example/src")]
        items = build_items("", root=Path("/tmp/example"), selection=selected)

        self.assertEqual([item["arg"] for item in items], [str(path) for path in selected])
        self.assertEqual([item["title"] for item in items], ["README.md", "src"])

    def test_query_searches_single_selected_folder(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            selected_folder = root / "selected"
            selected_folder.mkdir()
            (selected_folder / "config.yaml").write_text("", encoding="utf-8")
            (root / "config-root.yaml").write_text("", encoding="utf-8")

            items = build_items("config", root=root, selection=[selected_folder])

        self.assertEqual(items[0]["arg"], str(selected_folder / "config.yaml"))
        self.assertEqual(items[0]["subtitle"], "config.yaml")

    def test_query_with_selected_file_uses_current_root(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            selected_file = root / "selected.txt"
            selected_file.write_text("", encoding="utf-8")
            (root / "config-root.yaml").write_text("", encoding="utf-8")

            items = build_items("config", root=root, selection=[selected_file])

        self.assertEqual(items[0]["arg"], str(root / "config-root.yaml"))

    def test_path_query_takes_priority_over_selected_folder(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            selected_folder = root / "selected"
            selected_folder.mkdir()

            items = build_items("~/Desktop", root=root, selection=[selected_folder])

        self.assertEqual(items[0]["arg"], str(Path.home() / "Desktop"))


if __name__ == "__main__":
    unittest.main()
