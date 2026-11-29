import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

os.environ.setdefault("GROQ_API_KEY", "gsk_test_placeholder")
os.environ.setdefault("SUPABASE_URL", "https://example.supabase.co")
os.environ.setdefault("SUPABASE_KEY", "test-anon-key")

from fastapi.testclient import TestClient

import main


class MockResponse:
    def __init__(self, status_code, payload):
        self.status_code = status_code
        self.payload = payload

    def json(self):
        return self.payload

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError("request failed")


class AuthTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(main.app)

    def test_outreach_history_requires_authentication(self):
        response = self.client.get("/outreaches")
        self.assertEqual(response.status_code, 401)

    def test_outreach_history_is_scoped_to_verified_user(self):
        with patch.object(
            main.httpx,
            "get",
            side_effect=[
                MockResponse(200, {"id": "user-1"}),
                MockResponse(200, []),
            ],
        ) as get:
            response = self.client.get(
                "/outreaches", headers={"Authorization": "Bearer verified-token"}
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(get.call_args_list[1].kwargs["params"]["user_id"], "eq.user-1")
        self.assertEqual(
            get.call_args_list[1].kwargs["headers"]["Authorization"],
            "Bearer verified-token",
        )


if __name__ == "__main__":
    unittest.main()
