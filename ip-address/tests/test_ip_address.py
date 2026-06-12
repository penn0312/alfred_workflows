import json
import unittest

from ip_address import build_items, detect_local_addresses


IFCONFIG_OUTPUT = """
lo0: flags=8049<UP,LOOPBACK,RUNNING,MULTICAST> mtu 16384
	inet 127.0.0.1 netmask 0xff000000
	inet6 ::1 prefixlen 128
en0: flags=8863<UP,BROADCAST,SMART,RUNNING,SIMPLEX,MULTICAST> mtu 1500
	inet6 fe80::abcd:1234:5678:9abc%en0 prefixlen 64 secured scopeid 0xb
	inet 192.168.50.23 netmask 0xffffff00 broadcast 192.168.50.255
"""


class IPAddressTests(unittest.TestCase):
    def test_detects_local_ipv4_and_ipv6_from_ifconfig(self):
        addresses = detect_local_addresses(IFCONFIG_OUTPUT)

        self.assertEqual(addresses["local_ipv4"], "192.168.50.23")
        self.assertEqual(addresses["local_ipv6"], "fe80::abcd:1234:5678:9abc")

    def test_build_items_formats_missing_addresses_as_na(self):
        items = build_items(
            {
                "local_ipv4": "192.168.50.23",
                "external_ipv4": "",
                "local_ipv6": "",
                "external_ipv6": "",
            }
        )

        self.assertEqual(items[0]["title"], "Local IPv4: 192.168.50.23")
        self.assertEqual(items[0]["arg"], "192.168.50.23")
        self.assertEqual(items[1]["title"], "External IPv4: n/a")
        self.assertEqual(items[2]["title"], "Local IPv6: n/a")
        self.assertEqual(len(items), 3)

    def test_build_items_shows_valid_external_ipv6(self):
        items = build_items(
            {
                "local_ipv4": "192.168.50.23",
                "external_ipv4": "203.0.113.10",
                "local_ipv6": "fe80::abcd",
                "external_ipv6": "2001:db8::1",
            }
        )

        self.assertEqual(items[3]["title"], "External IPv6: 2001:db8::1")

    def test_build_items_hides_non_ipv6_external_ipv6(self):
        items = build_items(
            {
                "local_ipv4": "192.168.50.23",
                "external_ipv4": "203.0.113.10",
                "local_ipv6": "fe80::abcd",
                "external_ipv6": "203.0.113.10",
            }
        )

        self.assertEqual(len(items), 3)

    def test_script_filter_payload_is_json_serializable(self):
        payload = {
            "items": build_items(
                {
                    "local_ipv4": "192.168.50.23",
                    "external_ipv4": "203.0.113.10",
                    "local_ipv6": "fe80::abcd",
                    "external_ipv6": "2001:db8::1",
                }
            )
        }

        encoded = json.dumps(payload)

        self.assertIn("Local IPv6: fe80::abcd", encoded)
        self.assertIn("External IPv6: 2001:db8::1", encoded)


if __name__ == "__main__":
    unittest.main()
