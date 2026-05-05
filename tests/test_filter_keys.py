"""
Ported from Filter.test.ts — custom key parameter and alwaysUseFieldNameForKeys.

Note: the JS test "Implement placeholder using FilterFunc in qs" is not ported.
It tests a qs-library-specific feature (a transform callback passed to qs.stringify)
with no equivalent in Python's urllib.parse. The underlying BETWEEN filter behavior
is already covered in test_filters.py::test_filter_changed_between.
"""
from drupal_jsonapi_params import DrupalJsonApiParams


def test_filter_custom_key():
    api = DrupalJsonApiParams()
    api.add_filter("status", "1", "=", "", "foo")
    assert api.get_query_string(encode=False) == (
        "filter[foo][condition][path]=status"
        "&filter[foo][condition][value]=1"
        "&filter[foo][condition][memberOf]="
    )


def test_filter_custom_key_used_twice():
    api = DrupalJsonApiParams()
    api.add_filter("status", "1", "=", "", "foo")
    api.add_filter("status", "1", "=", "", "foo")
    assert api.get_query_string(encode=False) == (
        "filter[foo][condition][path]=status"
        "&filter[foo][condition][value]=1"
        "&filter[foo][condition][memberOf]="
        "&filter[foo--1][condition][path]=status"
        "&filter[foo--1][condition][value]=1"
        "&filter[foo--1][condition][memberOf]="
    )
