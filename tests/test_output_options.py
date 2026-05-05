"""
Ported from Qs.test.ts — set_output_options / get_output_options and
encode / add_query_prefix behavior.

Note: "Implement placeholder using FilterFunc in qs" is not ported — it tests
a qs-library-specific value-transform callback with no urllib.parse equivalent.
"""
from drupal_jsonapi_params import DrupalJsonApiParams


def test_getter_and_setter():
    api = DrupalJsonApiParams()
    api.set_output_options(encode=False, add_query_prefix=False)
    opts = api.get_output_options()
    assert opts == {"encode": False, "add_query_prefix": False}


def test_get_query_string_encode_option():
    api = DrupalJsonApiParams()
    api.add_filter("status", "1")
    assert api.get_query_string(encode=False) == "filter[status]=1"
    api.set_output_options(encode=False, add_query_prefix=True)
    assert api.get_query_string() == "?filter[status]=1"
    # Passing explicit values for both overrides stored options entirely
    # (equivalent to JS getQueryString({}) which resets to qs defaults)
    assert api.get_query_string(encode=True, add_query_prefix=False) == "filter%5Bstatus%5D=1"
    # Stored option still in effect when no override
    assert api.get_query_string() == "?filter[status]=1"


def test_initialize_with_query_string_ignore_prefix():
    api = DrupalJsonApiParams()
    api.initialize_with_query_string("?a=b&c=d", ignore_query_prefix=True)
    assert api.get_query_string(encode=False) == "a=b&c=d"


def test_initialize_with_query_string_no_ignore_prefix():
    api = DrupalJsonApiParams()
    # Without ignore_query_prefix, the '?' becomes part of the first key
    api.set_output_options(encode=False)
    api.initialize_with_query_string("?a=b&c=d")
    # The leading '?' is treated as part of the key; round-trip is lossy here
    # but the stored option (encode=False) is still honoured
    result = api.get_query_string()
    assert "a=b" in result
    assert "c=d" in result
