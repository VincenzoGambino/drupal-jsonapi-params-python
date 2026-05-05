"""
Ported from OverloadedInitializer.test.ts — initialize() accepts str, dict,
or DrupalJsonApiParams and does not corrupt the source instance.
"""
from drupal_jsonapi_params import DrupalJsonApiParams


def test_initialize_function_signature():
    api = DrupalJsonApiParams()
    assert api.initialize("").get_query_string() == ""
    assert api.initialize({}).get_query_string() == ""
    assert api.initialize(api).get_query_string() == ""


def test_initialize_filter_status():
    api = DrupalJsonApiParams()
    api.add_filter("status", "1")
    assert api.get_query_string() == "filter%5Bstatus%5D=1"

    new_api = DrupalJsonApiParams()
    assert new_api.initialize("").get_query_string() == ""
    assert new_api.initialize("filter%5Bstatus%5D=1").get_query_string() == "filter%5Bstatus%5D=1"
    assert new_api.initialize({}).get_query_string() == ""
    assert new_api.initialize(api.get_query_object()).get_query_string() == "filter%5Bstatus%5D=1"
    assert new_api.initialize(api).get_query_string() == "filter%5Bstatus%5D=1"


def test_initialize_does_not_corrupt_parent():
    api = DrupalJsonApiParams()
    api.add_filter("status", "1")
    assert api.get_query_string() == "filter%5Bstatus%5D=1"

    new_api = DrupalJsonApiParams().initialize(api.get_query_string())
    api.add_filter("id", ["1", "2", "3"], "IN")

    assert new_api.get_query_string() == "filter%5Bstatus%5D=1"
    assert api.get_query_string() == (
        "filter%5Bstatus%5D=1"
        "&filter%5Bid%5D%5Bcondition%5D%5Bpath%5D=id"
        "&filter%5Bid%5D%5Bcondition%5D%5Bvalue%5D%5B0%5D=1"
        "&filter%5Bid%5D%5Bcondition%5D%5Bvalue%5D%5B1%5D=2"
        "&filter%5Bid%5D%5Bcondition%5D%5Bvalue%5D%5B2%5D=3"
        "&filter%5Bid%5D%5Bcondition%5D%5Boperator%5D=IN"
    )
