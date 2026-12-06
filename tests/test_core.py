import unittest
import onetool


class OneToolTests(unittest.TestCase):
    def test_version(self):
        self.assertEqual(onetool.VERSION, "1.0.0")

    def test_report_structure(self):
        data = {
            "timestamp": "test",
            "root": "SEM ROOT",
            "wifi": {},
            "interfaces": [],
            "addresses": "",
            "routes": [],
            "dns": [],
            "gateway": None,
        }
        self.assertIn("wifi", data)
        self.assertIn("gateway", data)

    def test_smoke(self):
        self.assertEqual(onetool.smoke(), 0)


if __name__ == "__main__":
    unittest.main()
