import unittest
from app import classify, select_records, format_guidance, classify_intent, four_g_information, trio_packages, voice_call_charge_rows

class KnowledgeGuidanceTests(unittest.TestCase):
    def test_fibre_broadband_package_queries_are_not_los_faults(self):
        for query in ("fiber packages", "fibre broadband packages", "FTTH internet plans", "ෆයිබර් පැකේජ"):
            self.assertEqual(classify_intent(query)[0], 'ftth_broadband_packages', query)

    def test_fibre_fault_has_priority_when_los_is_explicit(self):
        self.assertEqual(classify_intent("fiber LOS red light broadband down")[0], 'fiber_los')

    def test_fibre_call_charge_queries_do_not_route_to_los(self):
        for query in ("fiber call charges", "fibre calling charges", "FTTH voice call rates", "ෆයිබර් call charges"):
            self.assertEqual(classify_intent(query)[0], 'ftth_call_charges', query)

    def test_fibre_old_call_charges_have_separate_intent(self):
        self.assertEqual(classify_intent("old fiber call charges")[0], 'ftth_old_call_charges')

    def test_los_fault_still_works(self):
        self.assertEqual(classify_intent("My fiber LOS light is red")[0], 'fiber_los')

    def test_voice_tariffs_exclude_telemetry_and_preserve_rates(self):
        payload = {'success':True,'telemetry':{'databaseName':'KNOWLEDGEHUB'},
                   'catalog':{'callCharges':{
                     'onNet':{'doublePlay':{'residential':{'active':1.7,'leisure':1.5},'business':{'firstThreeMinutes':1.7,'afterThreeMinutes':1.5}},
                              'triplePlay':{'residential':{'active':1.5,'leisure':1.5},'business':{'firstThreeMinutes':1.5,'afterThreeMinutes':1.5}}},
                     'offNet':{'doublePlay':{'residential':{'active':2.7,'leisure':2.0},'business':{'firstThreeMinutes':2.7,'afterThreeMinutes':2.0}},
                               'triplePlay':{'residential':{'active':2.5,'leisure':2.0},'business':{'firstThreeMinutes':2.5,'afterThreeMinutes':2.0}}}}}}
        rows=voice_call_charge_rows(payload)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]['residential']['active_on'], 1.7)
        self.assertEqual(rows[0]['business']['after_off'], 2.0)
        self.assertEqual(voice_call_charge_rows({'telemetry': {'status':'active'}}), [])

    def test_generic_response_is_not_a_rule(self):
        envelope = {'success': True, 'telemetry': {'databaseName': 'KNOWLEDGEHUB'}, 'collections': {'rules': []}}
        self.assertEqual(select_records(envelope, 'general'), [])

    def test_4g_intent_variants(self):
        for term in ('4G', '4 g', 'four g', 'LTE', '4G postpaid plans'):
            self.assertEqual(classify_intent(term)[0], '4g')

    def test_dedicated_4g_endpoint_payload(self):
        from app import four_g_packages
        payload = {'success': True,
          'prepaid': [{'name': 'HBB Anytime - 899','type':'prepaid','priceLkr':899,
                       'dataQuota':'35 GB','validity':'30 Days','status':'Active'}],
          'postpaid': [{'name':'HBB Anytime 50GB','type':'postpaid',
                        'priceLkr':1593.15,'dataQuota':'50 GB','status':'Not specified'}]}
        plans = four_g_packages(payload)
        self.assertEqual(len(plans),2)
        self.assertEqual(plans[0]['price_lkr'],899)
        self.assertEqual(plans[0]['quota'],'35 GB')
        self.assertEqual(plans[1]['type'],'postpaid')
        self.assertEqual(plans[1]['price_lkr'],1593.15)

    def test_prepaid_postpaid_packages(self):
        from app import four_g_packages
        payload = {'collections': {'four_g': {
            'prepaid': [{'name':'Test prepaid', 'priceLkr': 100, 'quotaGb': 5, 'validityDays': 7}],
            'postpaid': [{'name':'Test postpaid', 'monthlyRentalLkr': 750, 'quotaGb': 30}]
        }}}
        plans = four_g_packages(payload)
        self.assertEqual(len(plans), 2)
        self.assertEqual({p['type'] for p in plans},{'prepaid','postpaid'})
        self.assertEqual(plans[0]['price_lkr'],100)

    def test_trio_is_not_4g_package(self):
        from app import four_g_packages
        self.assertEqual(four_g_packages({'collections':{'trio':{'packages':[{'name':'Trio Shine','pricing':{'priceWithTaxLkr':6372.47}}]}}}),[])

    def test_los_is_detected(self):
        self.assertEqual(classify("My LOS light is red")[0], "fiber_los")

    def test_unrelated_fiber_rule_is_not_los_guidance(self):
        self.assertEqual(select_records({"rules": [{"title": "Fiber speed complaint"}]}, "fiber_los"), [])

    def test_guidance_preserves_source_values(self):
        record = {"ruleName": "LOS Red", "troubleshootingSteps": ["Check cable"], "ttRouting": "Optical team"}
        result = format_guidance(record)
        self.assertEqual(result["steps"], ["Check cable"])
        self.assertEqual(result["routing"], ["Optical team"])

    def test_missing_sections_are_empty_not_invented(self):
        result = format_guidance({"title": "LOS signal issue"})
        self.assertEqual(result["questions"], [])
        self.assertEqual(result["routing"], [])

    def test_4g_search_is_not_generic(self):
        self.assertEqual(classify_intent("4G")[0], "4g")

    def test_4g_recharge_rules_are_structured(self):
        data = {"success": True, "telemetry": {"databaseName": "TEST"}, "collections": {"rules": [
            {"rule_code": "RULE_4G_RELOAD_DIRECT_CHANNELS", "rule_name": "4G recharge",
             "action_type": "DIRECT_TT", "target_group": "BSS-OPR-OCR",
             "advice_instructions": "Verify reload transaction."},
            {"rule_code": "RULE_LOS_RED", "rule_name": "Fiber LOS"}]}}
        result = four_g_information(data)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["target_group"], "BSS-OPR-OCR")

    def test_trio_prices_use_only_source_values(self):
        data = {"collections": {"trio": {"packages": [{
            "name": "Trio Shine", "pricing": {"priceWithTaxLkr": 6372.47}
        }]}}}
        self.assertEqual(trio_packages(data)[0]["total_price_lkr"], 6372.47)

class PeoTvCatalogueTests(unittest.TestCase):
    def test_peo_tv_queries_route_to_catalogue(self):
        for question in (
            "Show PEO TV packages",
            "PEO Family price",
            "PEO TV channel 313",
            "Which channels are in PEO Gold?"
        ):
            self.assertEqual(classify_intent(question)[0], "peo_tv_catalog", question)

    def test_peo_context_short_followup(self):
        from app import resolve_conversation_query
        query=resolve_conversation_query("What about their prices?", "peo_tv_catalog")
        self.assertEqual(classify_intent(query)[0], "peo_tv_catalog")

    def test_trio_remains_separate(self):
        self.assertEqual(classify_intent("Trio Shine package prices")[0], "trio_packages")


class ExactPackageNameTests(unittest.TestCase):
    def test_standalone_fibre_starter_is_package_query(self):
        for term in ("Fiber Starter", "Fibre Starter", "What is Fiber Starter?"):
            self.assertEqual(classify_intent(term)[0], "ftth_broadband_packages", term)

    def test_standalone_trio_shine_is_package_query(self):
        for term in ("Trio Shine", "What is Trio Shine?", "Trio Shine package price"):
            self.assertEqual(classify_intent(term)[0], "trio_packages", term)


class ConversationContextTests(unittest.TestCase):
    def test_fibre_followup_resolves_to_package_lookup(self):
        from app import resolve_conversation_query
        resolved = resolve_conversation_query("what are their prices?", "ftth_broadband_packages")
        self.assertEqual(classify_intent(resolved)[0], "ftth_broadband_packages")

    def test_explicit_new_topic_overrides_context(self):
        from app import resolve_conversation_query
        query = resolve_conversation_query("4G prepaid packages", "ftth_broadband_packages")
        self.assertEqual(query, "4G prepaid packages")
        self.assertEqual(classify_intent(query)[0], "4g")

    def test_trio_short_followup(self):
        from app import resolve_conversation_query
        self.assertEqual(classify_intent(resolve_conversation_query("how much?", "trio_packages"))[0], "trio_packages")

    def test_unrelated_question_does_not_inherit_context(self):
        from app import resolve_conversation_query
        self.assertEqual(resolve_conversation_query("weather forecast", "trio_packages"), "weather forecast")


if __name__ == "__main__":
    unittest.main()
