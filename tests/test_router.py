import pytest
from agents.router import classify_query_intent

def test_passport_intent_classification():
    intent, entities = classify_query_intent("How much is the fee for a 10-year 64-page E-Passport in Sylhet?")
    assert intent == "Passport"
    assert entities["district"] == "Sylhet"

def test_nid_intent_classification():
    intent, entities = classify_query_intent("How to fix my father name on my NID smart card?")
    assert intent == "NID"

def test_out_of_scope_classification():
    intent, entities = classify_query_intent("How to apply for Canadian express entry visa?")
    assert intent == "Out-of-Scope"

def test_tracking_id_extraction():
    intent, entities = classify_query_intent("Check application status PASS-8829104")
    assert intent == "Passport"
    assert entities["tracking_id"] == "PASS-8829104"
