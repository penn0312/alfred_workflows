from __future__ import annotations

import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from ipaddress import ip_address
from typing import Any, Dict, List, Optional


DEFAULT_SERVICE = "https://icanhazip.com"
EXTERNAL_IPV4_TIMEOUT = "2"
EXTERNAL_IPV6_CONNECT_TIMEOUT = "0.3"
EXTERNAL_IPV6_TIMEOUT = "0.8"
SUBTITLE = "Press enter to paste or \u2318C to copy"


def detect_local_addresses(ifconfig_output: str) -> Dict[str, str]:
    return {
        "local_ipv4": _first_local_ipv4(ifconfig_output),
        "local_ipv6": _first_local_ipv6(ifconfig_output),
    }


def collect_addresses(service: Optional[str] = None) -> Dict[str, str]:
    service_url = (service or DEFAULT_SERVICE).strip() or DEFAULT_SERVICE
    local = detect_local_addresses(_run(["/sbin/ifconfig"]))
    with ThreadPoolExecutor(max_workers=2) as executor:
        external_ipv4_future = executor.submit(
            _run,
            ["/usr/bin/curl", "-4", "-s", "-m", EXTERNAL_IPV4_TIMEOUT, service_url],
        )
        external_ipv6_future = executor.submit(
            _run,
            [
                "/usr/bin/curl",
                "-6",
                "-s",
                "--connect-timeout",
                EXTERNAL_IPV6_CONNECT_TIMEOUT,
                "-m",
                EXTERNAL_IPV6_TIMEOUT,
                service_url,
            ],
            1,
        )

    external_ipv4 = external_ipv4_future.result()
    external_ipv6 = external_ipv6_future.result()

    return {
        "local_ipv4": local["local_ipv4"],
        "external_ipv4": external_ipv4,
        "local_ipv6": local["local_ipv6"],
        "external_ipv6": external_ipv6,
    }


def build_items(addresses: Dict[str, str]) -> List[Dict[str, Any]]:
    external_ipv4 = _display_value(addresses.get("external_ipv4", ""))
    external_ipv6 = addresses.get("external_ipv6", "").strip()

    entries = [
        ("Local IPv4", addresses.get("local_ipv4", "")),
        ("External IPv4", external_ipv4),
        ("Local IPv6", addresses.get("local_ipv6", "")),
    ]
    if _is_ipv6(external_ipv6) and external_ipv6 != addresses.get("external_ipv4", "").strip():
        entries.append(("External IPv6", external_ipv6))
    return [_copy_item(label, _display_value(value)) for label, value in entries]


def _copy_item(label: str, value: str) -> Dict[str, Any]:
    return {
        "title": f"{label}: {value}",
        "subtitle": SUBTITLE,
        "arg": value,
        "text": {"copy": value, "largetype": value},
        "icon": {"path": "icon.png"},
    }


def _display_value(value: str) -> str:
    return value.strip() if value and value.strip() else "n/a"


def _is_ipv6(value: str) -> bool:
    try:
        return ip_address(value).version == 6
    except ValueError:
        return False


def _first_local_ipv4(ifconfig_output: str) -> str:
    for match in re.finditer(r"^\s*inet\s+(\d+\.\d+\.\d+\.\d+)\b", ifconfig_output, re.MULTILINE):
        address = match.group(1)
        if not address.startswith("127."):
            return address
    return ""


def _first_local_ipv6(ifconfig_output: str) -> str:
    for match in re.finditer(r"^\s*inet6\s+([0-9a-fA-F:]+)(?:%[^\s]+)?\b", ifconfig_output, re.MULTILINE):
        address = match.group(1)
        if address != "::1":
            return address
    return ""


def _run(command: List[str], timeout: float = 6) -> str:
    try:
        completed = subprocess.run(
            command,
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=timeout,
        )
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return completed.stdout.strip()
