"""
Ported from CustomParam.test.ts — add_custom_param and the large
"Nova's Ark with custom params" round-trip test.
"""
from drupal_jsonapi_params import DrupalJsonApiParams


def test_custom_parameters():
    api = DrupalJsonApiParams()
    api.clear()
    api.add_custom_param({"foo": "bar"})
    assert api.get_query_string(encode=False) == "foo=bar"
    api.add_custom_param({"foo": {"bar": "baz"}})
    api.add_custom_param({"bar": ["a", "b", "c"]})
    assert api.get_query_string(encode=False) == "foo[bar]=baz&bar[0]=a&bar[1]=b&bar[2]=c"
    api.clear()
    assert api.get_query_string() == ""
    assert isinstance(api.add_custom_param({"foo": "bar"}), DrupalJsonApiParams)


def test_novas_ark_with_custom_params():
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
        .add_custom_param({"foo": "bar"})
    )
    query_string = api.get_query_string()
    assert api.get_query_string(encode=False) == (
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
        "&foo=bar"
    )
    api.clear()
    assert api.get_query_string() == ""
    api.initialize_with_query_string(query_string)
    assert api.get_query_string(encode=False) == (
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
        "&foo=bar"
    )
