# Alfred Workflows

Source code for personal Alfred workflows.

## Workflows

- `timestamp-converter`: Alfred keyword `ts` for Unix timestamp and date/time
  conversion.
- `ip-address`: Alfred keyword `ip` for local and external IPv4/IPv6 addresses.
- `translator`: Alfred keyword `tr` for short Chinese/English translation
  through Xiaomi MiMo. Requires `MIMO_API_KEY` in Alfred workflow environment
  variables.
- `open-with-vscode`: Alfred keyword `code` for opening files or folders in
  Visual Studio Code.

## Development

Run the timestamp converter tests:

```bash
cd timestamp-converter
PYTHONPATH=. python3 -m unittest discover -s tests -v

cd ../translator
PYTHONPATH=. python3 -m unittest discover -s tests -v

cd ../open-with-vscode
PYTHONPATH=. python3 -m unittest discover -s tests -v
```

Validate the workflow metadata:

```bash
plutil -lint timestamp-converter/workflow/info.plist
plutil -lint ip-address/workflow/info.plist
plutil -lint translator/workflow/info.plist
plutil -lint open-with-vscode/workflow/info.plist
```

Validate Script Filter output:

```bash
cd timestamp-converter
./script_filter.py 1718179200 | python3 -m json.tool

cd ../ip-address
./script_filter.py | python3 -m json.tool

cd ../translator
./script_filter.py hello | python3 -m json.tool

cd ../open-with-vscode
./script_filter.py config | python3 -m json.tool
```

## Install

From the repository root:

```bash
./install.sh timestamp-converter
./install.sh ip-address
./install.sh translator
./install.sh open-with-vscode
```

Translator uses Xiaomi MiMo's OpenAI-compatible Chat Completions API. Set
`MIMO_API_KEY` in Alfred's workflow environment variables before use. Optional:
set `MIMO_MODEL`; default is `mimo-v2-flash`. The MiMo docs currently note that
`mimo-v2-flash` will be migrated to V2.5 on 2026-06-18 and retired on
2026-06-30, so revisit the default model around those dates.
