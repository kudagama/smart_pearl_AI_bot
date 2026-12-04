import asyncio
import unittest

import httpx

from rag import docs_from_payload, rank_lexical, answer_rag, safe_value


class RagTests(unittest.TestCase):
    def test_api_telemetry_and_operational_data_are_excluded(self):
        payload = {
            "success": True,
            "telemetry": {"databaseName": "PRIVATE_DB"},
            "operationalSops": [{"target_group": "SECRET_GROUP"}],
            "packages": [{
                "name": "Unlimited Home",
                "baseRentalLkr": 5900,
                "privateCustomerPhone": "0771234567",
            }],
        }
        docs = docs_from_payload(payload, "/api/knowledge-hub/fibre",
                                 "Fibre Broadband", "https://example.org")
        self.assertEqual(len(docs), 1)
        self.assertIn("Unlimited Home", docs[0]["text"])
        self.assertNotIn("PRIVATE_DB", docs[0]["text"])
        self.assertNotIn("0771234567", docs[0]["text"])
        self.assertNotIn("SECRET_GROUP", docs[0]["text"])

    def test_fibre_tariffs_retrievable_by_keywords(self):
        docs = [
            {"title": "Unlimited Home", "category": "Fibre Broadband",
             "keywords": "fiber fibre ftth internet packages", "text": "5900"},
            {"title": "FTTH Voice callCharges", "category": "FTTH Voice",
             "keywords": "fiber fibre calling charges on-net off-net", "text": "1.70"},
        ]
        self.assertEqual(rank_lexical("fibre calling charges", docs)[0]["category"],
                         "FTTH Voice")
        self.assertEqual(rank_lexical("fiber packages", docs)[0]["category"],
                         "Fibre Broadband")

    def test_voice_rate_context_is_bounded_to_catalog(self):
        payload = {"success": True, "catalog": {
            "callCharges": {"onNet": {"doublePlay": {
                "residential": {"active": 1.7, "leisure": 1.5}}}},
            "unrelated_private_field": "DO NOT SHARE",
        }}
        docs = docs_from_payload(payload, "/api/knowledge-hub/voice",
                                 "FTTH Voice", "https://example.org")
        self.assertTrue(docs)
        self.assertIn("callCharges", docs[0]["title"])
        self.assertIn("1.7", docs[0]["text"])
        self.assertNotIn("DO NOT SHARE", docs[0]["text"])

    def test_without_key_clearly_reports_retrieval_only(self):
        def handler(request):
            if request.url.path.endswith("/api/knowledge-hub/fibre"):
                return httpx.Response(200, json={"packages": [
                    {"name": "Unlimited Home", "baseRentalLkr": 5900}
                ]})
            return httpx.Response(200, json={"success": True})
        async def run():
            async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
                return await answer_rag("fiber packages", "https://example.org",
                                        client=client, api_key="")
        result = asyncio.run(run())
        self.assertEqual(result["mode"], "RETRIEVAL_ONLY")
        self.assertIsNone(result["model"])
        self.assertTrue(result["sources"])
        self.assertEqual(result["sources"][0]["url"],
                         "https://example.org/api/knowledge-hub/fibre")

    def test_no_documents_refuses_to_invent_prices(self):
        async def run():
            async with httpx.AsyncClient(transport=httpx.MockTransport(
                    lambda request: httpx.Response(200, json={"success": True}))) as client:
                return await answer_rag("price of unsupported offer", "https://example.org",
                                        client=client, api_key="")
        result = asyncio.run(run())
        self.assertEqual(result["mode"], "NO_EVIDENCE")
        self.assertEqual(result["sources"], [])


if __name__ == "__main__":
    unittest.main()
