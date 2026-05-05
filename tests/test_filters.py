"""
Ported from DefaultValues.test.ts — core filter, sort, include, fields, page
behavior including groups and the full "Nova's Ark" integration test.
"""
import pytest
from drupal_jsonapi_params import DrupalJsonApiParams


def test_empty_default_values():
    api = DrupalJsonApiParams()
    assert api.get_query_string() == ""


def test_filter_status_eq_1():
    api = DrupalJsonApiParams()
    api.add_filter("status", "1")
    assert api.get_query_string(encode=False) == "filter[status]=1"


def test_filter_status_eq_1_twice():
    api = DrupalJsonApiParams()
    api.add_filter("status", "1")
    api.add_filter("status", "1")
    assert api.get_query_string(encode=False) == (
        "filter[1][condition][path]=status"
        "&filter[1][condition][value]=1"
        "&filter[status]=1"
    )


def test_filter_status_eq_1_without_shortcuts():
    api = DrupalJsonApiParams({}, {"use_shortcut_for_query_generation": False})
    api.add_filter("status", "1")
    api.add_filter("status", "1")
    assert api.get_query_string(encode=False) == (
        "filter[1][condition][path]=status"
        "&filter[1][condition][value]=1"
        "&filter[1][condition][operator]=="
        "&filter[status][condition][path]=status"
        "&filter[status][condition][value]=1"
        "&filter[status][condition][operator]=="
    )


def test_filter_status_eq_1_with_field_names_for_keys_and_no_shortcuts():
    api = DrupalJsonApiParams(
        "filter[status][condition][path]=status"
        "&filter[status][condition][value]=1"
        "&filter[status][condition][operator]=="
        "&filter[status--2][condition][path]=status"
        "&filter[status--2][condition][value]=1"
        "&filter[status--2][condition][operator]==",
        {
            "use_shortcut_for_query_generation": False,
            "always_use_field_name_for_keys": True,
        },
    )
    api.add_filter("status", "1")
    api.add_filter("status", "1")
    assert api.get_query_string(encode=False) == (
        "filter[status][condition][path]=status"
        "&filter[status][condition][value]=1"
        "&filter[status][condition][operator]=="
        "&filter[status--2][condition][path]=status"
        "&filter[status--2][condition][value]=1"
        "&filter[status--2][condition][operator]=="
        "&filter[status--1][condition][path]=status"
        "&filter[status--1][condition][value]=1"
        "&filter[status--1][condition][operator]=="
        "&filter[status--3][condition][path]=status"
        "&filter[status--3][condition][value]=1"
        "&filter[status--3][condition][operator]=="
    )


def test_filter_status_1_and_2():
    api = DrupalJsonApiParams()
    api.add_filter("status", "1").add_filter("status", "2")
    assert api.get_query_string(encode=False) == (
        "filter[1][condition][path]=status"
        "&filter[1][condition][value]=2"
        "&filter[status]=1"
    )


def test_filter_status_null_raises():
    api = DrupalJsonApiParams()
    with pytest.raises(TypeError):
        api.add_filter("status", None)


def test_filter_status_array_without_operator_raises():
    api = DrupalJsonApiParams()
    with pytest.raises(TypeError):
        api.add_filter("status", ["1", "20"])


def test_filter_status_is_null():
    api = DrupalJsonApiParams()
    api.add_filter("status", None, "IS NULL")
    assert api.get_query_string(encode=False) == (
        "filter[status][condition][path]=status"
        "&filter[status][condition][operator]=IS NULL"
    )


def test_filter_status_is_null_with_non_null_value():
    api = DrupalJsonApiParams()
    api.add_filter("status", ["random"], "IS NULL")
    assert api.get_query_string(encode=False) == (
        "filter[status][condition][path]=status"
        "&filter[status][condition][operator]=IS NULL"
    )
    api2 = DrupalJsonApiParams()
    api2.add_filter("status", "", "IS NULL")
    assert api2.get_query_string(encode=False) == (
        "filter[status][condition][path]=status"
        "&filter[status][condition][operator]=IS NULL"
    )


def test_filter_status_is_null_in_valid_group():
    api = DrupalJsonApiParams()
    api.add_filter("status", None, "IS NULL", "valid")
    assert api.get_query_string(encode=False) == (
        "filter[status][condition][path]=status"
        "&filter[status][condition][operator]=IS NULL"
        "&filter[status][condition][memberOf]=valid"
    )


def test_filter_status_is_not_null():
    api = DrupalJsonApiParams()
    api.add_filter("status", None, "IS NOT NULL")
    assert api.get_query_string(encode=False) == (
        "filter[status][condition][path]=status"
        "&filter[status][condition][operator]=IS NOT NULL"
    )


def test_filter_changed_between():
    api = DrupalJsonApiParams()
    api.add_filter("changed", ["0", "123456789"], "BETWEEN")
    assert api.get_query_string(encode=False) == (
        "filter[changed][condition][path]=changed"
        "&filter[changed][condition][value][0]=0"
        "&filter[changed][condition][value][1]=123456789"
        "&filter[changed][condition][operator]=BETWEEN"
    )


def test_filter_changed_between_in_group():
    api = DrupalJsonApiParams()
    api.add_filter("changed", ["0", "123456789"], "BETWEEN", "range")
    assert api.get_query_string(encode=False) == (
        "filter[changed][condition][path]=changed"
        "&filter[changed][condition][value][0]=0"
        "&filter[changed][condition][value][1]=123456789"
        "&filter[changed][condition][operator]=BETWEEN"
        "&filter[changed][condition][memberOf]=range"
    )


def test_filter_changed_between_three_values_raises():
    api = DrupalJsonApiParams()
    with pytest.raises(TypeError):
        api.add_filter("changed", ["0", "1", "2"], "BETWEEN", "range")


def test_filter_changed_between_one_value_raises():
    api = DrupalJsonApiParams()
    with pytest.raises(TypeError):
        api.add_filter("changed", ["0"], "BETWEEN", "range")


def test_filter_changed_not_between():
    api = DrupalJsonApiParams()
    api.add_filter("changed", ["0", "123456789"], "NOT BETWEEN")
    assert api.get_query_string(encode=False) == (
        "filter[changed][condition][path]=changed"
        "&filter[changed][condition][value][0]=0"
        "&filter[changed][condition][value][1]=123456789"
        "&filter[changed][condition][operator]=NOT BETWEEN"
    )


def test_filter_id_in():
    api = DrupalJsonApiParams()
    api.add_filter("id", ["1", "2", "3"], "IN")
    assert api.get_query_string(encode=False) == (
        "filter[id][condition][path]=id"
        "&filter[id][condition][value][0]=1"
        "&filter[id][condition][value][1]=2"
        "&filter[id][condition][value][2]=3"
        "&filter[id][condition][operator]=IN"
    )


def test_filter_in_group():
    api = DrupalJsonApiParams()
    api.add_group("publish_status").add_filter("status", "1", "=", "publish_status").add_filter(
        "status", "2", "<>", "publish_status"
    )
    assert api.get_query_string(encode=False) == (
        "filter[2][condition][path]=status"
        "&filter[2][condition][value]=2"
        "&filter[2][condition][operator]=<>"
        "&filter[2][condition][memberOf]=publish_status"
        "&filter[publish_status][group][conjunction]=OR"
        "&filter[status][condition][path]=status"
        "&filter[status][condition][value]=1"
        "&filter[status][condition][memberOf]=publish_status"
    )


def test_add_group_single_filter():
    api = DrupalJsonApiParams()
    api.add_group("publish_status").add_filter("status", "1", "=", "publish_status")
    assert api.get_query_string(encode=False) == (
        "filter[publish_status][group][conjunction]=OR"
        "&filter[status][condition][path]=status"
        "&filter[status][condition][value]=1"
        "&filter[status][condition][memberOf]=publish_status"
    )


def test_add_groups_to_group():
    api = DrupalJsonApiParams()
    api.add_group("child_group_A", "OR", "parent_group").add_group(
        "child_group_B", "AND", "parent_group"
    ).add_group("parent_group", "AND")
    assert api.get_query_string(encode=False) == (
        "filter[child_group_A][group][conjunction]=OR"
        "&filter[child_group_A][group][memberOf]=parent_group"
        "&filter[child_group_B][group][conjunction]=AND"
        "&filter[child_group_B][group][memberOf]=parent_group"
        "&filter[parent_group][group][conjunction]=AND"
    )


def test_add_include():
    api = DrupalJsonApiParams()
    api.add_include(["field_a.id", "field_b.uid", "field_c.tid"])
    assert api.get_query_string(encode=False) == "include=field_a.id,field_b.uid,field_c.tid"


def test_add_fields():
    api = DrupalJsonApiParams()
    api.add_fields("node--article", ["field_a.id", "field_b.uid", "field_c.tid"]).add_fields(
        "node--blog", ["a", "b", "c"]
    )
    assert api.get_query_string(encode=False) == (
        "fields[node--article]=field_a.id,field_b.uid,field_c.tid"
        "&fields[node--blog]=a,b,c"
    )


def test_page_limit():
    api = DrupalJsonApiParams()
    api.add_page_limit(5)
    assert api.get_query_string(encode=False) == "page[limit]=5"


def test_page_offset():
    api = DrupalJsonApiParams()
    api.add_page_offset(3)
    assert api.get_query_string(encode=False) == "page[offset]=3"


def test_page_limit_and_offset():
    api = DrupalJsonApiParams()
    api.add_page_limit(5)
    api.add_page_offset(10)
    assert api.get_query_string(encode=False) == "page[limit]=5&page[offset]=10"


def test_page_offset_then_limit():
    api = DrupalJsonApiParams()
    api.add_page_offset(10)
    api.add_page_limit(5)
    assert api.get_query_string(encode=False) == "page[offset]=10&page[limit]=5"


def test_sort_asc():
    api = DrupalJsonApiParams()
    api.add_sort("status")
    assert api.get_query_string(encode=False) == "sort=status"


def test_sort_desc():
    api = DrupalJsonApiParams()
    api.add_sort("status", "DESC")
    assert api.get_query_string(encode=False) == "sort=-status"


def test_sort_multiple():
    api = DrupalJsonApiParams()
    api.add_sort("id", "DESC").add_sort("uid").add_sort("status")
    assert api.get_query_string(encode=False) == "sort=-id,uid,status"


def test_sort_lowercase_direction_accepted():
    api = DrupalJsonApiParams()
    api.add_sort("status", "desc")
    assert api.get_query_string(encode=False) == "sort=-status"
    api.clear()
    api.add_sort("status", "asc")
    assert api.get_query_string(encode=False) == "sort=status"


def test_sort_invalid_direction_raises():
    api = DrupalJsonApiParams()
    with pytest.raises(ValueError):
        api.add_sort("status", "INVALID")


def test_novas_ark():
    api = DrupalJsonApiParams()
    (
        api.add_group("publish_status", "OR", "parent_group")
        .add_group("child_group_B", "AND", "parent_group")
        .add_group("parent_group", "AND")
        .add_filter("status", "1")
        .add_filter("status", "2", "<>", "publish_status")
        .add_page_limit(5)
        .add_page_offset(3)
        .add_fields("node--article", ["field_a.id", "field_b.uid", "field_c.tid"])
        .add_include(["field_a.id", "field_b.uid", "field_c.tid"])
        .add_sort("id", "DESC")
        .add_sort("uid")
        .add_sort("status")
    )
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
        "&page[offset]=3"
        "&sort=-id,uid,status"
        "&fields[node--article]=field_a.id,field_b.uid,field_c.tid"
    )
