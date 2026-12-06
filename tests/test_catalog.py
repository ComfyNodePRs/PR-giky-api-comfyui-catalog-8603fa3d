import importlib.util
import json
from pathlib import Path
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("catalog_node", Path(__file__).parents[1] / "__init__.py")
node = importlib.util.module_from_spec(spec)
spec.loader.exec_module(node)

PRICE = {"operation": "image-to-video", "resolution": "1080P", "duration": 5,
         "amount": "0.140000", "unit": "second", "when": {"audio": False}}
FIXTURE = {"currency": "USD", "models": [{
    "slug": "example-video", "name": "Example", "generationAvailable": False,
    "prices": [PRICE, {**PRICE, "duration": 10}],
}]}


class CatalogTests(unittest.TestCase):
    def test_filters_and_keeps_billing_conditions(self):
        with patch.object(node, "fetch_catalog", return_value=FIXTURE):
            output, count = node.GikyCatalogPricing().run("image-to-video", " Example-Video ", " 1080p ", 5)
        match = json.loads(output)["matches"][0]
        self.assertEqual(count, 1)
        self.assertEqual(match["priceRows"], [PRICE])
        self.assertFalse(match["generationAvailable"])

    def test_empty_results(self):
        self.assertEqual(node.filter_catalog(FIXTURE, "text-to-video", "", "", 0)["matches"], [])

    def test_explicit_snapshot_is_processed_without_a_request(self):
        with patch.object(node, "fetch_catalog") as fetch:
            output, count = node.GikyCatalogPricing().run(
                "image-to-video", "", "1080P", 5, catalog_json=json.dumps(FIXTURE)
            )
            fetch.assert_not_called()
        self.assertEqual(count, 1)
        self.assertEqual(json.loads(output)["currency"], "USD")

    def test_invalid_operation_never_reads_catalog(self):
        with patch.object(node, "fetch_catalog") as fetch:
            with self.assertRaises(ValueError):
                node.GikyCatalogPricing().run("generate", "", "", 0)
            fetch.assert_not_called()

    def test_missing_network_data_is_reported(self):
        with patch.object(node, "fetch_catalog", return_value={"currency": "USD", "models": [{}]}):
            with self.assertRaisesRegex(RuntimeError, "unexpected model"):
                node.GikyCatalogPricing().run("image-to-video", "", "", 0)


if __name__ == "__main__":
    unittest.main()
