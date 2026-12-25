# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-25

The first public release.

### Added

- `engine_refusal_text(body, default="")`: the sentence for a person, from `message`, then `detail`, then `error`.
- `engine_reason(body)`: the stable code a caller branches on, from `reason` only.
- `response_body(resp)` and `describe_engine_refusal(resp, limit=300)` for any response with `status_code`, `text` and `json()`.

[Unreleased]: https://github.com/kionowo/lisaba-envelope/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/kionowo/lisaba-envelope/releases/tag/v0.1.0
