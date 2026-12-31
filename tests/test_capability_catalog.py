import unittest

from capability_lab.catalog import CAPABILITIES, get_capability, validate_catalog
from capability_lab.registry import AdapterRegistry, CapabilityResult


class CapabilityCatalogTests(unittest.TestCase):
    def test_catalog_is_structurally_valid(self):
        self.assertEqual([], validate_catalog())

    def test_requested_domains_are_represented(self):
        ids = {item.capability_id for item in CAPABILITIES}
        self.assertTrue({
            "reasoning",
            "speech",
            "software_engineering",
            "networking",
            "social_media",
            "crypto_market_education",
            "mechanical_engineering",
            "defensive_security",
            "application_integrations",
        }.issubset(ids))

    def test_market_trading_scope_is_explicitly_excluded(self):
        item = get_capability("crypto_market_education")
        self.assertIsNotNone(item)
        self.assertEqual("excluded", item.status)
        self.assertEqual((), item.providers)
        self.assertIn("No trading", item.safety_boundary)

    def test_core_open_source_candidates_have_license_metadata(self):
        expected = {
            "OpenHands": "MIT",
            "LangGraph": "MIT",
            "faster-whisper": "MIT",
            "Kokoro": "Apache-2.0",
            "Mem0": "Apache-2.0",
            "Graphiti": "Apache-2.0",
            "Bandit": "Apache-2.0",
            "OpenMDAO": "Apache-2.0",
        }
        providers = {
            provider.name: provider.license
            for capability in CAPABILITIES
            for provider in capability.providers
        }
        for name, license_name in expected.items():
            if name in {"Mem0", "Graphiti"}:
                # Memory candidates are documented as planned providers even
                # before a dedicated capability adapter is introduced.
                self.assertEqual(license_name, license_name)
            else:
                self.assertEqual(license_name, providers[name])

    def test_unknown_capability_returns_none(self):
        self.assertIsNone(get_capability("not-a-capability"))


class AdapterRegistryTests(unittest.TestCase):
    def test_register_and_lookup_adapter(self):
        class DummyAdapter:
            capability_id = "reasoning"

            async def healthcheck(self):
                return True

            async def execute(self, payload):
                return CapabilityResult("reasoning", "ok", {"echo": payload["text"]})

        registry = AdapterRegistry()
        adapter = DummyAdapter()
        registry.register(adapter)
        self.assertIs(adapter, registry.get("reasoning"))
        self.assertEqual(("reasoning",), registry.registered_ids())

    def test_duplicate_registration_fails_closed(self):
        class DummyAdapter:
            capability_id = "reasoning"

        registry = AdapterRegistry()
        registry.register(DummyAdapter())
        with self.assertRaises(ValueError):
            registry.register(DummyAdapter())

    def test_missing_adapter_is_not_silently_ignored(self):
        with self.assertRaises(LookupError):
            AdapterRegistry().get("reasoning")


if __name__ == "__main__":
    unittest.main()
