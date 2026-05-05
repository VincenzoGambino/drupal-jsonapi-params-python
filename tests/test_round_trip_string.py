"""
Ported from PackUnpackString.test.ts — get_query_string / initialize_with_query_string
round-trips including URI encoding.
"""
from drupal_jsonapi_params import DrupalJsonApiParams


def test_empty_default_values():
    api = DrupalJsonApiParams()
    qs = api.get_query_string()
    assert qs == ""
    api.clear()
    assert api.get_query_string() == ""
    api.initialize_with_query_string(qs)
    assert api.get_query_string() == ""
    api.initialize_with_query_string("")
    assert api.get_query_string() == ""


def test_filter_status_round_trip_string():
    api = DrupalJsonApiParams()
    api.add_filter("status", "1")
    qs = api.get_query_string()
    assert api.get_query_string(encode=False) == "filter[status]=1"
    api.clear()
    assert api.get_query_string() == ""
    api.initialize_with_query_string(qs)
    assert api.get_query_string(encode=False) == "filter[status]=1"


def test_filter_text_uri_encoded():
    api = DrupalJsonApiParams()
    api.add_filter("text", "/ []&?")
    assert api.get_query_string() == "filter%5Btext%5D=%2F%20%5B%5D%26%3F"


def test_novas_ark_round_trip_string():
    api = DrupalJsonApiParams()
    (
        api.add_group("publish_status", "OR", "parent_group")
        .add_group("child_group_B", "AND", "parent_group")
        .add_group("parent_group", "AND")
        .add_filter("status", "1")
        .add_filter("status", "2", "<>", "publish_status")
        .add_page_limit(5)
        .add_fields("node--article", ["field_a.id", "field_b.uid", "field_c.tid"])
        .add_include(["field_a.id", "field_b.uid", "field_c.tid"])
        .add_sort("id", "DESC")
        .add_sort("uid")
        .add_sort("status")
    )
    api.clear()
    assert api.get_query_string() == ""
    (
        api.add_group("publish_status", "OR", "parent_group")
        .add_group("child_group_B", "AND", "parent_group")
        .add_group("parent_group", "AND")
        .add_filter("status", "1")
        .add_filter("status", "2", "<>", "publish_status")
        .add_page_limit(5)
        .add_fields("node--article", ["field_a.id", "field_b.uid", "field_c.tid"])
        .add_include(["field_a.id", "field_b.uid", "field_c.tid"])
        .add_sort("id", "DESC")
        .add_sort("uid")
        .add_sort("status")
    )
    qs = api.get_query_string()
    expected = (
        "filter[4][condition][path]=status"
        "&filter[4][condition][value]=2"
        "&filter[4][condition][operator]=<>"
        "&filter[4][condition][memberOf]=publish_status"
        "&filter[publish_status][group][conjunction]=OR"
        "&filter[publish_status][group][memberOf]=parent_group"
        "&filter[child_group_B][group][conjunction]=AND"
        "&filter[child_group_B][group][memberOf]=parent_group"
        "&filter[parent_group][group][conjunction]=AND"
        "&filter[status]=1"
        "&include=field_a.id,field_b.uid,field_c.tid"
        "&page[limit]=5"
        "&sort=-id,uid,status"
        "&fields[node--article]=field_a.id,field_b.uid,field_c.tid"
    )
    assert api.get_query_string(encode=False) == expected
    api.clear()
    assert api.get_query_string() == ""
    api.initialize_with_query_string(qs)
    assert api.get_query_string(encode=False) == expected
