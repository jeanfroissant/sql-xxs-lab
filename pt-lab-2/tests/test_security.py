"""
запуск после патчей:
    python -m unittest discover -s tests -v
запуск на локалхосте. localhost:5000.
"""
import unittest
import requests

BASE_URL = "http://127.0.0.1:5000"

class SecurityRegressionTests(unittest.TestCase):
    def test_sql_injection_does_not_authenticate(self):
        client = requests.Session()
        response = client.post(
            f"{BASE_URL}/login",
            data={"username": "' OR '1'='1' -- ", "password": "wrong"},
            allow_redirects=True,
            timeout=5,
        )
        self.assertNotIn("Вы вошли как", response.text)

    def test_xss_payload_is_escaped(self):
        client = requests.Session()
        payload = "<script>alert('patched')</script>"
        client.post(f"{BASE_URL}/comments", data={"body": payload}, timeout=5)
        response = client.get(f"{BASE_URL}/comments", timeout=5)
        self.assertNotIn(payload, response.text)
        self.assertIn("&lt;script&gt;", response.text)

if __name__ == "__main__":
    unittest.main()
