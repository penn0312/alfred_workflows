# IP Address

Alfred workflow for showing local and external IPv4/IPv6 addresses.

This workflow is adapted from
`alexchantastic/alfred-ip-address-workflow`, with the Script Filter logic moved
from `info.plist` into testable Python source.

## Usage

Use the Alfred keyword:

```text
ip
```

Select an address and press Enter to paste it into the frontmost application, or
use Cmd+C to copy it.

## Configuration

External IPv4 and IPv6 addresses are fetched from a plaintext IP service. The
default is:

```text
https://icanhazip.com
```

You can change it from Alfred's workflow configuration panel using the
`service` variable.

## Development

Run tests:

```bash
PYTHONPATH=. python3 -m unittest discover -s tests -v
```

Validate Script Filter JSON:

```bash
./script_filter.py | python3 -m json.tool
```
