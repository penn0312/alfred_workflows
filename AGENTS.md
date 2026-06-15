# Alfred Workflows

Source repo for personal Alfred workflows. Each top-level workflow directory maps
to one installed workflow under:

```text
/Users/pengqiang/Library/Application Support/Alfred/Alfred.alfredpreferences/workflows/user.workflow.<workflow-name>
```

## Layout

- Runtime code lives at the workflow directory root, for example `script_filter.py` and helper modules.
- Alfred metadata and icons live in `workflow/info.plist` and `workflow/icon.png`.
- Workflow tests live beside the workflow in `tests/` and import with `PYTHONPATH=.`.
- `install.sh` copies only top-level files plus `workflow/info.plist` as installed `info.plist` and `workflow/icon.png` as installed `icon.png`; nested source files outside `workflow/` are not deployed.

## Workflows

- `timestamp-converter`: keyword `ts`; no external services.
- `ip-address`: keyword `ip`; reads `/sbin/ifconfig` and calls `/usr/bin/curl`; Alfred variable `service` defaults to `https://icanhazip.com`.
- `translator`: keyword `tr`; calls Xiaomi MiMo chat completions; keep `MIMO_API_KEY` in Alfred workflow variables, not git. `MIMO_MODEL` defaults to `mimo-v2-flash`; code also accepts `OPENAI_API_KEY` and `OPENAI_MODEL` fallbacks.
- `open-with-vscode`: keyword `code` plus file action; depends on Finder AppleScript permissions and `/Applications/Visual Studio Code.app`.

## Commands

Run one workflow's tests from that workflow directory:

```bash
PYTHONPATH=. python3 -m unittest discover -s tests -v
```

Validate all Alfred metadata from the repo root:

```bash
plutil -lint timestamp-converter/workflow/info.plist ip-address/workflow/info.plist translator/workflow/info.plist open-with-vscode/workflow/info.plist
```

Validate Script Filter JSON from the repo root:

```bash
(cd timestamp-converter && ./script_filter.py 1718179200 | python3 -m json.tool)
(cd ip-address && ./script_filter.py | python3 -m json.tool)
(cd translator && MIMO_API_KEY= ./script_filter.py hello | python3 -m json.tool)
(cd open-with-vscode && ./script_filter.py config | python3 -m json.tool)
```

The `translator` validation intentionally clears `MIMO_API_KEY` so it tests the missing-key Alfred item without making a network request.

Install a workflow from the repo root:

```bash
./install.sh timestamp-converter
./install.sh ip-address
./install.sh translator
./install.sh open-with-vscode
```

`install.sh` backs up an existing installed workflow to `~/Library/Application Support/Alfred/WorkflowBackups/` before replacing it.

## Conventions

- Prefer Alfred keywords over global hotkeys; hotkeys can conflict with Alfred, iTerm, and macOS shortcuts.
- Keep workflows lightweight: macOS `python3` plus the standard library unless a dependency is clearly worth deploying.
- Script Filter output must remain valid Alfred JSON and parse with `python3 -m json.tool`.
- Do not modify unrelated installed Alfred workflows; install only via this repo's workflow directories unless explicitly asked.
- Use absolute paths when testing installed workflows, because Alfred runs scripts from the installed workflow directory.
