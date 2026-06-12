# Alfred Workflows

This repository stores source code for local Alfred workflows. Each top-level
workflow directory should be self-contained and map to one installed Alfred
workflow.

## Repository Purpose

- Keep Alfred workflow source code versioned and reviewable.
- Treat this repository as the source of truth.
- Treat Alfred's preferences directory as the install/deploy target.

The default Alfred install target on this machine is:

```text
/Users/pengqiang/Library/Application Support/Alfred/Alfred.alfredpreferences/workflows
```

## Structure

```text
workflow-name/
  info.plist or workflow/info.plist
  script_filter.py
  tests/
```

Prefer one directory per workflow. Keep workflow-specific tests and helper
scripts next to that workflow.

## Constraints

- Prefer Alfred keywords over global hotkeys. Global hotkeys can conflict with
  Alfred, iTerm, and macOS system shortcuts.
- Keep workflows lightweight. Prefer macOS built-in `python3` and the Python
  standard library unless a dependency is clearly worth it.
- Script Filter output must be valid Alfred JSON and must parse with
  `python3 -m json.tool`.
- Preserve user data and unrelated Alfred workflows. Do not modify other
  installed workflows unless explicitly asked.
- Before changing an installed workflow's `info.plist` or executable scripts,
  create a timestamped backup when practical.
- Use absolute paths when testing installed workflows from scripts.
- Avoid storing secrets, tokens, private API keys, or personal credentials in
  this repository.

## Common Workflow

1. Edit source files in the workflow directory.
2. Run that workflow's tests.
3. Validate Script Filter JSON output.
4. Validate `info.plist` with `plutil -lint`.
5. Sync the workflow into Alfred's preferences directory.
6. If Alfred does not pick up the change, restart Alfred or ask the user to
   reload it.

## Timestamp Converter

`timestamp-converter` provides the `ts` keyword:

```text
ts
ts now
ts 1718179200
ts 1718179200000
ts 2026-06-12 10:30
```

It converts between Unix timestamps, local date/time strings, ISO 8601, and UTC.

## Translator

`translator` provides the `tr` keyword and calls Xiaomi MiMo's
OpenAI-compatible Chat Completions API. Keep API keys in Alfred workflow
environment variables, not in git. Keep the translation prompt short, return
only the translation, and preserve the output token limit so Alfred stays
responsive.
