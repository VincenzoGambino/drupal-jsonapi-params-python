# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-05-04

### Added

- Initial release — full Python port of [drupal-jsonapi-params](https://github.com/d34dman/drupal-jsonapi-params) (JS).
- `DrupalJsonApiParams` class with fluent API for building JSON:API query strings.
- `FilterOperator` enum with all supported operators (`=`, `<>`, `>`, `>=`, `<`, `<=`, `STARTS_WITH`, `CONTAINS`, `ENDS_WITH`, `IN`, `NOT IN`, `BETWEEN`, `NOT BETWEEN`, `IS NULL`, `IS NOT NULL`).
- Sparse fieldsets via `add_fields()`.
- Includes via `add_include()`.
- Sorting via `add_sort()`.
- Pagination via `add_page_limit()` / `add_page_offset()`.
- Filter groups via `add_group()` with `AND`/`OR` conjunctions and nesting.
- Custom parameters via `add_custom_param()`.
- Round-trip support: `get_query_string()` ↔ `initialize_with_query_string()` and `get_query_object()` ↔ `initialize_with_query_object()`.
- Output options: `encode` and `add_query_prefix` flags.
- `py.typed` marker for PEP 561 typed package support.
- 62 tests covering filters, groups, sorting, pagination, round-trips, shortcuts, and custom parameters.
