import unittest
from capability_lab.catalog import CAPABILITIES, get_capability, validate_catalog
from capability_lab.registry import AdapterRegistry, CapabilityResult


class CatalogTests(unittest.TestCase):
    def test_catalog_valid(self):
        self.assertEqual([], validate_catalog())

    def test_requested_capabilities_present(self):
        ids = {x.capability_id for x in CAPABILITIES}
        self.assertTrue({"reasoning", "speech", "software_engineering", "memory",
            "networking", "social_media", "crypto_market_education",
            "mechanical_engineering", "defensive_security", "application_integrations"} <= ids)

    def test_market_analysis_not_trading(self):
        item = get_capability("crypto_market_education")
        self.assertIsNotNone(item)
        self.assertIn("No exchange login", item.safety_boundary)

    def test_provider_licenses_recorded(self):
        providers = {p.name: p.license for c in CAPABILITIES for p in c.providers}
        for name in ("OpenHands", "LangGraph", "Mem0", "Graphiti", "faster-whisper", "Kokoro"):
            self.assertTrue(providers[name])


class RegistryTests(unittest.TestCase):
    def test_register_and_lookup(self):
        class Dummy:
            capability_id = "reasoning"
            async def healthcheck(self): return True
            async def execute(self, payload): return CapabilityResult("reasoning", "ok")
        registry = AdapterRegistry()
        adapter = Dummy()
        registry.register(adapter)
        self.assertIs(adapter, registry.get("reasoning"))

    def test_duplicate_and_missing_fail_closed(self):
        class Dummy: capability_id = "x"
        registry = AdapterRegistry()
        registry.register(Dummy())
        with self.assertRaises(ValueError): registry.register(Dummy())
        with self.assertRaises(LookupError): registry.get("missing")


if __name__ == "__main__":
    unittest.main()
