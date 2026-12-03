import unittest
from datetime import datetime, timezone
from unittest.mock import patch

from free_model_radar.catalog import fetch_catalog, freshness_hours, normalize_catalog


class CatalogTests(unittest.TestCase):
    def test_only_explicit_free_zero_price_variants_are_included(self):
        result = normalize_catalog({"data": [
            {"id": "vendor/free-chat:free", "name": "Free Chat", "context_length": 8192, "pricing": {"prompt": "0", "completion": "0"}},
            {"id": "vendor/paid-chat", "name": "Paid Chat", "context_length": 8192, "pricing": {"prompt": "0", "completion": "0"}},
            {"id": "vendor/bad-free:free", "pricing": {"prompt": "0.001", "completion": "0"}},
        ]}, checked_at="2026-12-03T00:00:00+00:00")
        self.assertEqual([m["id"] for m in result["models"]], ["vendor/free-chat:free"])
        self.assertEqual(result["record_count"], 1)
        self.assertIn("quota", result["scope_note"])

    def test_rejects_unexpected_catalog_shape(self):
        with self.assertRaisesRegex(ValueError, "data array"):
            normalize_catalog({"models": []})

    def test_freshness_uses_snapshot_timestamp(self):
        snapshot = {"checked_at_utc": "2026-12-03T00:00:00+00:00"}
        now = datetime(2026, 12, 3, 3, tzinfo=timezone.utc)
        self.assertEqual(freshness_hours(snapshot, now), 3)

    def test_fetch_uses_fixture_transport_without_network(self):
        import io
        body = b'{"data":[{"id":"sample/model:free","pricing":{"prompt":"0","completion":"0"}}]}'
        class Response(io.BytesIO):
            status = 200
            def __enter__(self): return self
            def __exit__(self, *args): self.close()
        with patch("free_model_radar.catalog.urlopen", return_value=Response(body)) as mocked:
            snapshot = fetch_catalog()
        self.assertEqual(snapshot["record_count"], 1)
        self.assertEqual(mocked.call_args.args[0].full_url, "https://openrouter.ai/api/v1/models")


if __name__ == "__main__":
    unittest.main()
