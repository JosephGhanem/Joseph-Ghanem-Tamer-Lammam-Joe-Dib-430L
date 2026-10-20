"""Behavior checks for the learning example, independent of any database."""
import unittest

from fastapi.testclient import TestClient

from services.threat_intelligence.practice import PREFIX, app


class IPPracticeTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.url = PREFIX + '/practice/ip-indicators/validate'

    def test_ipv4_and_ipv6_are_canonicalized(self):
        for value, expected in [('192.0.2.10', '192.0.2.10'),
                                (' 2001:0db8:0000:0000:0000:0000:0000:0001 ', '2001:db8::1')]:
            with self.subTest(value=value):
                response = self.client.post(self.url, json={'value': value})
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json(), {'value': expected})

    def test_rejects_invalid_formats_and_unexpected_input(self):
        for payload in [{'value': '999.1.1.1'}, {'value': 'example.com'},
                        {'value': '192.0.2.0/24'}, {'value': '   '}, {},
                        {'value': None}, {'value': 123},
                        {'value': '192.0.2.1', 'role': 'Security Administrator'}]:
            with self.subTest(payload=payload):
                response = self.client.post(self.url, json=payload)
                self.assertEqual(response.status_code, 422)
                self.assertEqual(response.json()['status'], 'error')


if __name__ == '__main__':
    unittest.main()
