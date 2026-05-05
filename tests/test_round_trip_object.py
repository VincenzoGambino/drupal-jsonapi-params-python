"""
Ported from PackUnpackObject.test.ts — get_query_object / initialize_with_query_object
round-trips, and the initialize() overload dispatcher.
"""
from drupal_jsonapi_params import DrupalJsonApiParams


def test_empty_default_values():
    api = DrupalJsonApiParams()
    obj = api.get_query_object()
    assert api.get_query_string() == ""
    api.clear()
    assert api.get_query_string() == ""
    api.initialize_with_query_object(obj)
    assert api.get_query_string() == ""
    api.initialize_with_query_object({})
    assert api.get_query_string() == ""


def test_get_drupal_jsonapi_params_factory():
    def make(input=None):
        return DrupalJsonApiParams().initialize(input)

    assert isinstance(make(), DrupalJsonApiParams)
    assert isinstance(make(""), DrupalJsonApiParams)
    assert isinstance(make({}), DrupalJsonApiParams)
    assert isinstance(make(DrupalJsonApiParams().get_query_string()), DrupalJsonApiParams)
    assert isinstance(make(DrupalJsonApiParams().get_query_object()), DrupalJsonApiParams)
    bad_object = {"include": [], "sort": []}
    assert isinstance(make(bad_object), DrupalJsonApiParams)


def test_filter_status_round_trip_object():
    api = DrupalJsonApiParams()
    api.add_filter("status", "1")
    obj = api.get_query_object()
    assert api.get_query_string(encode=False) == "filter[status]=1"
    api.clear()
    assert api.get_query_string() == ""
    api.initialize_with_query_object(obj)
    assert api.get_query_string(encode=False) == "filter[status]=1"


def test_novas_ark_round_trip_object():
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
    obj = api.get_query_object()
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
    api.initialize_with_query_object(obj)
    assert api.get_query_string(encode=False) == expected
