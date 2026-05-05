from __future__ import annotations

import copy
from dataclasses import dataclass
from typing import Any, Union
from urllib.parse import quote, urlencode, parse_qsl

from .operators import FilterOperator


@dataclass
class DrupalJsonApiParamsConfig:
    use_shortcut_for_query_generation: bool = True
    always_use_field_name_for_keys: bool = False


def _config_from_dict(d: dict) -> DrupalJsonApiParamsConfig:
    return DrupalJsonApiParamsConfig(
        use_shortcut_for_query_generation=d.get("use_shortcut_for_query_generation", True),
        always_use_field_name_for_keys=d.get("always_use_field_name_for_keys", False),
    )


# ---------------------------------------------------------------------------
# Bracket-notation serializer
# ---------------------------------------------------------------------------

def _js_ordered_items(d: dict) -> list[tuple[str, Any]]:
    """Return dict items in JavaScript OrdinaryOwnPropertyKeys order.

    Integer-index keys (non-negative canonical integers) come first sorted
    numerically; all other string keys follow in their original insertion order.
    This matches how JS object property enumeration works and is what the qs
    library observes when serializing filter dicts that contain numeric keys.
    """
    int_items: list[tuple[str, Any, int]] = []
    str_items: list[tuple[str, Any]] = []
    for k, v in d.items():
        try:
            n = int(k)
            if n >= 0 and str(n) == k:
                int_items.append((k, v, n))
                continue
        except (ValueError, TypeError):
            pass
        str_items.append((k, v))
    int_items.sort(key=lambda x: x[2])
    return [(k, v) for k, v, _ in int_items] + str_items


def _flatten(obj: Any, prefix: str = "") -> list[tuple[str, str]]:
    """Recursively flatten a nested dict/list into (bracket-key, value) pairs."""
    pairs: list[tuple[str, str]] = []
    if isinstance(obj, dict):
        for k, v in _js_ordered_items(obj):
            new_key = f"{prefix}[{k}]" if prefix else str(k)
            pairs.extend(_flatten(v, new_key))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            pairs.extend(_flatten(v, f"{prefix}[{i}]"))
    else:
        pairs.append((prefix, "" if obj is None else str(obj)))
    return pairs


def _serialize(data: dict, encode: bool, add_query_prefix: bool) -> str:
    pairs = _flatten(data)
    if not pairs:
        return ""
    if encode:
        qs = urlencode(pairs, quote_via=quote)
    else:
        # join manually without percent-encoding
        qs = "&".join(f"{k}={v}" for k, v in pairs)
    return ("?" + qs) if add_query_prefix else qs


# ---------------------------------------------------------------------------
# Bracket-notation parser
# ---------------------------------------------------------------------------

def _parse_bracket_key(raw_key: str) -> list[str]:
    """'filter[4][condition][path]' → ['filter', '4', 'condition', 'path']"""
    bracket = raw_key.find("[")
    if bracket == -1:
        return [raw_key]
    parts = [raw_key[:bracket]]
    rest = raw_key[bracket:]
    while rest:
        end = rest.find("]")
        parts.append(rest[1:end])
        rest = rest[end + 1:]
    return parts


def _set_nested(obj: dict, keys: list[str], value: str) -> None:
    cur = obj
    for k in keys[:-1]:
        if k not in cur or not isinstance(cur[k], dict):
            cur[k] = {}
        cur = cur[k]
    cur[keys[-1]] = value


def _finalize(obj: Any) -> Any:
    """Convert dicts whose keys are consecutive integer strings to lists."""
    if not isinstance(obj, dict):
        return obj
    finalized = {k: _finalize(v) for k, v in obj.items()}
    keys = list(finalized.keys())
    if keys and all(k.isdigit() for k in keys):
        indices = sorted(int(k) for k in keys)
        if indices == list(range(len(indices))):
            return [finalized[str(i)] for i in indices]
    return finalized


def _parse_query_string(qs: str, ignore_query_prefix: bool = False) -> dict:
    if ignore_query_prefix:
        qs = qs.lstrip("?")
    if not qs:
        return {}
    pairs = parse_qsl(qs, keep_blank_values=True)
    raw: dict = {}
    for raw_key, value in pairs:
        keys = _parse_bracket_key(raw_key)
        _set_nested(raw, keys, value)
    return _finalize(raw)


# ---------------------------------------------------------------------------
# Public type alias
# ---------------------------------------------------------------------------

ParamsInput = Union[str, dict, "DrupalJsonApiParams", None]


# ---------------------------------------------------------------------------
# Main class
# ---------------------------------------------------------------------------

class DrupalJsonApiParams:

    def __init__(
        self,
        source: ParamsInput = None,
        config: DrupalJsonApiParamsConfig | dict | None = None,
    ) -> None:
        if isinstance(config, dict):
            self._config = _config_from_dict(config)
        elif isinstance(config, DrupalJsonApiParamsConfig):
            self._config = config
        else:
            self._config = DrupalJsonApiParamsConfig()

        # Stored output defaults (mirrors setQsOption / getQsOption)
        self._default_encode: bool = True
        self._default_add_query_prefix: bool = False

        self._data: dict = {}
        self.initialize(source)

    # ── Output options ────────────────────────────────────────────────────────

    def __repr__(self) -> str:
        return f"DrupalJsonApiParams({self.get_query_string(encode=False)!r})"

    def set_output_options(
        self,
        encode: bool = True,
        add_query_prefix: bool = False,
    ) -> "DrupalJsonApiParams":
        """Store default serialization options used by get_query_string() (JS: setQsOption)."""
        self._default_encode = encode
        self._default_add_query_prefix = add_query_prefix
        return self

    def get_output_options(self) -> dict:
        """Return the stored default serialization options (JS: getQsOption)."""
        return {
            "encode": self._default_encode,
            "add_query_prefix": self._default_add_query_prefix,
        }

    # ── Builders ──────────────────────────────────────────────────────────────

    def add_filter(
        self,
        path: str,
        value: str | list[str] | None,
        operator: str | FilterOperator = "=",
        member_of: str | None = None,
        key: str | None = None,
    ) -> "DrupalJsonApiParams":
        """Add a JSON:API filter condition, using the shortcut form where possible (JS: addFilter)."""
        op = operator.value if isinstance(operator, FilterOperator) else str(operator)
        name = self._get_index_id(self._data["filter"], key or path, bool(key))

        # IS NULL / IS NOT NULL always coerce value to None
        if op in ("IS NULL", "IS NOT NULL"):
            value = None

        if value is None:
            if op not in ("IS NULL", "IS NOT NULL"):
                raise TypeError(f'Value cannot be null for the operator "{op}"')
            cond: dict[str, Any] = {"path": path, "operator": op}
            if member_of is not None:
                cond["memberOf"] = member_of
            self._data["filter"][name] = {"condition": cond}
            return self

        if isinstance(value, list):
            if op in ("BETWEEN", "NOT BETWEEN"):
                if len(value) != 2:
                    raise TypeError(f'Value must consists of 2 items for the "{op}"')
            elif op in ("IN", "NOT IN"):
                pass
            else:
                raise TypeError(f'Value cannot be an array for the operator "{op}"')
            cond = {"path": path, "value": value, "operator": op}
            if member_of is not None:
                cond["memberOf"] = member_of
            self._data["filter"][name] = {"condition": cond}
            return self

        # Scalar value — check shortcut eligibility
        use_shortcut = (
            self._config.use_shortcut_for_query_generation
            and member_of is None
            and path == name
            and path not in self._data["filter"]
        )
        if use_shortcut:
            if op == "=":
                self._data["filter"][name] = value
            else:
                self._data["filter"][name] = {"value": value, "operator": op}
            return self

        cond = {"path": path, "value": value}
        if self._config.use_shortcut_for_query_generation:
            if op != "=":
                cond["operator"] = op
        else:
            cond["operator"] = op
        if member_of is not None:
            cond["memberOf"] = member_of
        self._data["filter"][name] = {"condition": cond}
        return self

    def add_include(self, fields: list[str]) -> "DrupalJsonApiParams":
        """Add relationship paths to include in the response (JS: addInclude)."""
        self._data["include"].extend(fields)
        return self

    def add_fields(self, resource_type: str, fields: list[str]) -> "DrupalJsonApiParams":
        """Add a sparse fieldset — restrict which fields are returned for a resource type (JS: addFields)."""
        self._data["fields"][resource_type] = ",".join(fields)
        return self

    def add_sort(self, path: str, direction: str | None = None) -> "DrupalJsonApiParams":
        """Add a sort criterion; direction is "ASC" (default) or "DESC", case-insensitive (JS: addSort)."""
        if direction is not None:
            upper = direction.upper()
            if upper not in ("ASC", "DESC"):
                raise ValueError(f'Invalid sort direction "{direction}". Must be "ASC" or "DESC".')
            prefix = "-" if upper == "DESC" else ""
        else:
            prefix = ""
        self._data["sort"].append(prefix + path)
        return self

    def add_page_limit(self, limit: int) -> "DrupalJsonApiParams":
        """Set the maximum number of items to return per page (JS: addPageLimit)."""
        self._data["page"]["limit"] = limit
        return self

    def add_page_offset(self, offset: int) -> "DrupalJsonApiParams":
        """Set the number of items to skip from the start of the listing (JS: addPageOffset)."""
        self._data["page"]["offset"] = offset
        return self

    def add_group(
        self,
        name: str,
        conjunction: str = "OR",
        member_of: str | None = None,
    ) -> "DrupalJsonApiParams":
        """Add a filter group with an AND/OR conjunction, optionally nested inside another group (JS: addGroup)."""
        group: dict[str, Any] = {"conjunction": conjunction}
        if member_of is not None:
            group["memberOf"] = member_of
        self._data["filter"][name] = {"group": group}
        return self

    def add_custom_param(self, params: dict) -> "DrupalJsonApiParams":
        """Merge arbitrary key/value pairs into the query (JS: addCustomParam)."""
        self._data.update(params)
        return self

    # ── Output ─────────────────────────────────────────────────────────────────

    def get_query_object(self) -> dict:
        """Return the query as a nested dict, ready for bracket-notation serialization (JS: getQueryObject)."""
        obj = copy.deepcopy(self._data)

        if self._data["include"]:
            obj["include"] = ",".join(self._data["include"])
        else:
            obj.pop("include", None)

        if self._data["sort"]:
            obj["sort"] = ",".join(self._data["sort"])
        else:
            obj.pop("sort", None)

        if not obj.get("page"):
            obj.pop("page", None)

        return obj

    def get_query_string(
        self,
        encode: bool | None = None,
        add_query_prefix: bool | None = None,
    ) -> str:
        """Serialize to a URL query string; explicit kwargs override stored output options (JS: getQueryString)."""
        use_encode = self._default_encode if encode is None else encode
        use_prefix = self._default_add_query_prefix if add_query_prefix is None else add_query_prefix
        return _serialize(self.get_query_object(), encode=use_encode, add_query_prefix=use_prefix)

    # ── Lifecycle ──────────────────────────────────────────────────────────────

    def clear(self) -> "DrupalJsonApiParams":
        """Reset all accumulated parameters; does not touch output options (JS: clear)."""
        self._data = {
            "filter": {},
            "include": [],
            "page": {},
            "sort": [],
            "fields": {},
        }
        return self

    def initialize_with_query_object(self, source: dict) -> "DrupalJsonApiParams":
        """Reset and load state from a previously obtained get_query_object() dict (JS: initializeWithQueryObject)."""
        self.clear()
        for key, val in source.items():
            if key == "sort":
                if val:
                    self._data["sort"] = val.split(",")
            elif key == "include":
                if val:
                    self._data["include"] = val.split(",")
            else:
                self._data[key] = val
        return self

    def initialize_with_query_string(
        self,
        source: str,
        ignore_query_prefix: bool = False,
    ) -> "DrupalJsonApiParams":
        """Reset and load state from a URL query string, parsing bracket notation (JS: initializeWithQueryString)."""
        self.clear()
        parsed = _parse_query_string(source, ignore_query_prefix=ignore_query_prefix)
        self.initialize_with_query_object(parsed)
        return self

    def clone(self, other: "DrupalJsonApiParams") -> "DrupalJsonApiParams":
        """Reset and load state from another DrupalJsonApiParams instance without sharing mutable state."""
        data = copy.deepcopy(other.get_query_object())
        self.initialize_with_query_object(data)
        return self

    def initialize(
        self,
        source: ParamsInput = None,
    ) -> "DrupalJsonApiParams":
        """Initialize from a query string, a query object dict, or another instance (JS: initialize)."""
        if source is None:
            self.initialize_with_query_string("")
        elif isinstance(source, DrupalJsonApiParams):
            self.clone(source)
        elif isinstance(source, dict):
            try:
                self.initialize_with_query_object(source)
            except (ValueError, KeyError, TypeError, AttributeError):
                self.initialize_with_query_string("")
        else:
            self.initialize_with_query_string(str(source))
        return self

    # ── Internal helpers ───────────────────────────────────────────────────────

    def _get_index_id(self, obj: dict, proposed_key: str, enforce_key_name: bool = False) -> str:
        enforce = enforce_key_name or self._config.always_use_field_name_for_keys
        if proposed_key not in obj:
            return proposed_key
        return self._generate_key_name(obj, proposed_key, enforce)

    def _generate_key_name(self, obj: dict, proposed_key: str, enforce_key_name: bool = False) -> str:
        length = len(obj)
        if enforce_key_name:
            for ndx in range(1, length + 1):
                candidate = f"{proposed_key}--{ndx}"
                if candidate not in obj:
                    return candidate
        return str(length)
