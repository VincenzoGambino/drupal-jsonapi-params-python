"""
Ported from Shortner.test.ts — the shortcut query generation examples
from Drupal's JSON:API filtering documentation.
"""
from drupal_jsonapi_params import DrupalJsonApiParams


def test_only_published_nodes():
    api = DrupalJsonApiParams()
    api.add_filter("status", "1")
    assert api.get_query_string(encode=False) == "filter[status]=1"


def test_filter_by_entity_reference():
    api = DrupalJsonApiParams()
    api.add_filter("uid.id", "BB09E2CD-9487-44BC-B219-3DC03D6820CD")
    assert api.get_query_string(encode=False) == "filter[uid.id]=BB09E2CD-9487-44BC-B219-3DC03D6820CD"
    api.clear()
    api.add_filter("field_tags.meta.drupal_internal__target_id", "1")
    assert api.get_query_string(encode=False) == "filter[field_tags.meta.drupal_internal__target_id]=1"


def test_nested_filter_created_by_admin():
    api = DrupalJsonApiParams()
    api.add_filter("uid.name", "admin")
    assert api.get_query_string(encode=False) == "filter[uid.name]=admin"


def test_filter_array_in():
    api = DrupalJsonApiParams()
    api.add_filter("uid.name", ["admin", "john"], "IN")
    assert api.get_query_string(encode=False) == (
        "filter[uid.name][condition][path]=uid.name"
        "&filter[uid.name][condition][value][0]=admin"
        "&filter[uid.name][condition][value][1]=john"
        "&filter[uid.name][condition][operator]=IN"
    )


def test_grouping_and():
    api = DrupalJsonApiParams()
    api.add_group("and-group", "AND").add_filter(
        "uid.name", "admin", "=", "and-group"
    ).add_filter("status", "1", "=", "and-group")
    assert api.get_query_string(encode=False) == (
        "filter[and-group][group][conjunction]=AND"
        "&filter[uid.name][condition][path]=uid.name"
        "&filter[uid.name][condition][value]=admin"
        "&filter[uid.name][condition][memberOf]=and-group"
        "&filter[status][condition][path]=status"
        "&filter[status][condition][value]=1"
        "&filter[status][condition][memberOf]=and-group"
    )


def test_nested_groups():
    api = DrupalJsonApiParams()
    (
        api.add_group("and-group", "AND")
        .add_group("or-group", "OR", "and-group")
        .add_filter("uid.name", "admin", "=", "and-group")
        .add_filter("sticky", "1", "=", "or-group")
        .add_filter("promote", "1", "=", "or-group")
    )
    assert api.get_query_string(encode=False) == (
        "filter[and-group][group][conjunction]=AND"
        "&filter[or-group][group][conjunction]=OR"
        "&filter[or-group][group][memberOf]=and-group"
        "&filter[uid.name][condition][path]=uid.name"
        "&filter[uid.name][condition][value]=admin"
        "&filter[uid.name][condition][memberOf]=and-group"
        "&filter[sticky][condition][path]=sticky"
        "&filter[sticky][condition][value]=1"
        "&filter[sticky][condition][memberOf]=or-group"
        "&filter[promote][condition][path]=promote"
        "&filter[promote][condition][value]=1"
        "&filter[promote][condition][memberOf]=or-group"
    )


def test_filter_contains():
    api = DrupalJsonApiParams()
    api.add_filter("title", "Foo", "CONTAINS")
    assert api.get_query_string(encode=False) == "filter[title][value]=Foo&filter[title][operator]=CONTAINS"


def test_filter_complex_address_field():
    api = DrupalJsonApiParams()
    api.add_filter("field_address.locality", "Mordor")
    assert api.get_query_string(encode=False) == "filter[field_address.locality]=Mordor"
    api.clear()
    api.add_filter("field_address.address_line1", "Rings Street")
    assert api.get_query_string(encode=False) == "filter[field_address.address_line1]=Rings Street"


def test_filter_taxonomy_in():
    api = DrupalJsonApiParams()
    api.add_filter("field_tags.name", "tagname", "IN")
    assert api.get_query_string(encode=False) == (
        "filter[field_tags.name][value]=tagname"
        "&filter[field_tags.name][operator]=IN"
    )


def test_filter_date_field():
    api = DrupalJsonApiParams()
    api.add_filter("field_test_date", "2019-06-27")
    assert api.get_query_string(encode=False) == "filter[field_test_date]=2019-06-27"

    api.clear()
    api.add_filter("field_test_date", "2019-06-27T16:00:00")
    assert api.get_query_string(encode=False) == "filter[field_test_date]=2019-06-27T16:00:00"

    api.clear()
    api.add_filter("created", "448365617")
    assert api.get_query_string(encode=False) == "filter[created]=448365617"
