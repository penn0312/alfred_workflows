# Alfred Workflows

Source code for personal Alfred workflows.

## Workflows

- `timestamp-converter`: Alfred keyword `ts` for Unix timestamp and date/time
  conversion.

## Development

Run the timestamp converter tests:

```bash
cd timestamp-converter
PYTHONPATH=. python3 -m unittest discover -s tests -v
```

Validate the workflow metadata:

```bash
plutil -lint timestamp-converter/workflow/info.plist
```

Validate Script Filter output:

```bash
cd timestamp-converter
./script_filter.py 1718179200 | python3 -m json.tool
```

## Install

From the repository root:

```bash
./install.sh timestamp-converter
```
