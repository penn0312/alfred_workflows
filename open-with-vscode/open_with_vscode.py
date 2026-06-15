from __future__ import annotations

import os
import subprocess
from dataclasses import dataclass
from pathlib import Path


DEFAULT_LIMIT = 80
SKIP_DIRS = {
    ".cache",
    ".git",
    ".idea",
    ".venv",
    ".vscode",
    "__pycache__",
    "build",
    "dist",
    "node_modules",
    "target",
    "venv",
}


@dataclass(frozen=True)
class SearchResult:
    path: Path
    relative_path: str
    is_dir: bool


def get_finder_current_folder() -> Path | None:
    script = 'tell application "Finder" to POSIX path of (target of front window as alias)'
    try:
        result = subprocess.run(
            ["osascript", "-e", script],
            check=True,
            capture_output=True,
            text=True,
            timeout=2,
        )
    except (subprocess.SubprocessError, FileNotFoundError):
        return None

    folder = result.stdout.strip()
    return Path(folder).expanduser() if folder else None


def get_finder_selection() -> list[Path]:
    script = """
tell application "Finder"
    set selectedItems to selection as alias list
    set output to ""
    repeat with selectedItem in selectedItems
        set output to output & POSIX path of selectedItem & linefeed
    end repeat
    return output
end tell
"""
    try:
        result = subprocess.run(
            ["osascript", "-e", script],
            check=True,
            capture_output=True,
            text=True,
            timeout=2,
        )
    except (subprocess.SubprocessError, FileNotFoundError):
        return []

    return [Path(line).expanduser() for line in result.stdout.splitlines() if line.strip()]


def is_path_query(query: str, root: Path | None = None) -> bool:
    query = query.strip()
    if not query:
        return False

    if query.startswith(("/", "~/")) or query == "~":
        return True

    if query.startswith(("./", "../")):
        return True

    expanded = Path(os.path.expanduser(query))
    if expanded.is_absolute() and expanded.exists():
        return True

    return root is not None and (root / query).expanduser().exists()


def resolve_path_query(query: str, root: Path | None = None) -> Path:
    query = query.strip()
    path = Path(os.path.expanduser(query))
    if not path.is_absolute() and root is not None:
        path = root / path
    return path


def is_rootless_path_query(query: str) -> bool:
    query = query.strip()
    return query.startswith(("/", "~/")) or query == "~"


def path_matches(relative_path: str, terms: list[str]) -> bool:
    haystack = relative_path.lower()
    return all(term in haystack for term in terms)


def search_files(
    root: Path,
    query: str,
    limit: int = DEFAULT_LIMIT,
    skip_dirs: set[str] | None = None,
) -> list[SearchResult]:
    root = root.expanduser()
    terms = [term.lower() for term in query.strip().split() if term.strip()]
    if not terms or not root.is_dir():
        return []

    skip_dirs = skip_dirs or SKIP_DIRS
    results: list[SearchResult] = []

    for current_root, dirnames, filenames in os.walk(root):
        dirnames[:] = [dirname for dirname in dirnames if dirname not in skip_dirs]
        current = Path(current_root)

        entries: list[tuple[str, bool]] = [(dirname, True) for dirname in dirnames]
        entries.extend((filename, False) for filename in filenames)

        for name, is_dir in entries:
            path = current / name
            try:
                relative = path.relative_to(root).as_posix()
            except ValueError:
                continue
            if path_matches(relative, terms):
                results.append(SearchResult(path=path, relative_path=relative, is_dir=is_dir))

        if len(results) >= limit * 3:
            break

    query_lower = query.strip().lower()
    results.sort(
        key=lambda result: (
            not result.is_dir,
            query_lower not in Path(result.relative_path).name.lower(),
            len(result.relative_path),
            result.relative_path.lower(),
        )
    )
    return results[:limit]


def build_selection_items(selection: list[Path]) -> list[dict[str, object]]:
    if len(selection) == 1:
        selected = selection[0].expanduser()
        return [
            {
                "title": "Open selected item in VS Code",
                "subtitle": str(selected),
                "arg": str(selected),
                "type": "file",
                "icon": {"type": "fileicon", "path": str(selected)},
            }
        ]

    return [
        {
            "title": selected.name or str(selected),
            "subtitle": str(selected),
            "arg": str(selected),
            "type": "file",
            "icon": {"type": "fileicon", "path": str(selected)},
        }
        for selected in selection
    ]


def get_search_root(root: Path, selection: list[Path]) -> Path:
    if len(selection) == 1 and selection[0].expanduser().is_dir():
        return selection[0].expanduser()
    return root


def build_items(
    query: str,
    root: Path | None = None,
    selection: list[Path] | None = None,
    limit: int = DEFAULT_LIMIT,
) -> list[dict[str, object]]:
    query = query.strip()
    root = root.expanduser() if root is not None else get_finder_current_folder()
    selection = get_finder_selection() if selection is None else [path.expanduser() for path in selection]

    if root is None:
        if query and is_rootless_path_query(query):
            path = resolve_path_query(query)
            return [
                {
                    "title": f"Open {query} in VS Code",
                    "subtitle": str(path),
                    "arg": str(path),
                    "icon": {"path": "icon.png"},
                }
            ]
        if not query and selection:
            return build_selection_items(selection)
        return [
            {
                "title": "Cannot read Finder folder",
                "subtitle": "Open a Finder window or grant Alfred permission to control Finder",
                "valid": False,
                "icon": {"path": "icon.png"},
            }
        ]

    if not query:
        if selection:
            return build_selection_items(selection)
        return [
            {
                "title": "Open current Finder folder in VS Code",
                "subtitle": str(root),
                "arg": str(root),
                "icon": {"path": "icon.png"},
            }
        ]

    if is_path_query(query, root):
        path = resolve_path_query(query, root)
        return [
            {
                "title": f"Open {query} in VS Code",
                "subtitle": str(path),
                "arg": str(path),
                "icon": {"path": "icon.png"},
            }
        ]

    search_root = get_search_root(root, selection)
    results = search_files(search_root, query, limit=limit)
    if not results:
        return [
            {
                "title": "No matching files",
                "subtitle": f"Search root: {search_root}",
                "valid": False,
                "icon": {"path": "icon.png"},
            }
        ]

    return [
        {
            "title": result.path.name,
            "subtitle": result.relative_path,
            "arg": str(result.path),
            "type": "file",
            "icon": {"type": "fileicon", "path": str(result.path)},
        }
        for result in results
    ]
