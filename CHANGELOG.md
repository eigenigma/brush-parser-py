# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project
follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html) with the
0.x caveat below.

Version policy: this package mirrors one exact `brush-parser` release
(`BRUSH_PARSER_VERSION`). An upstream release that changes the AST shape
becomes a minor bump here while the package is 0.x; a bump that only changes
the binding keeps the upstream pin and is a patch release.

## [Unreleased]

### Changed

- The upstream pin is `brush-parser` 0.5.0, and `BRUSH_PARSER_VERSION` is
  `"0.5.0"`.
- `[[ ... ]]` parses to `Command.Compound` holding
  `CompoundCommand.ExtendedTest`, with its redirections in
  `Command.Compound.redirects`. `Command.ExtendedTest` is removed. In a
  `match`, the case `Command.Compound(command=CompoundCommand.ExtendedTest())`
  must come before a generic `Command.Compound()` case.
- `BraceExpressionMember.NumberSequence` takes `zero_padded_width` as a fourth
  constructor argument.
- Positions are still char indices into the `str` given to the parse
  function. Upstream moved to UTF-8 byte offsets in 0.5.0; the binding
  converts them, and raises `RuntimeError` for an offset that is not a char
  boundary of the input.
- Pickles written by 0.1.0 that contain `Command.ExtendedTest` or
  `BraceExpressionMember.NumberSequence` do not load. Parse the source again.
- Upstream behaviour that changed between 0.4.0 and 0.5.0, as observed
  through this binding:
  - `for ((;;)); do ...; done` parses to an `ArithmeticForClause` with three
    empty expressions; 0.4.0 rejected it.
  - `IfClauseCommand.loc` ends after `fi`; in 0.4.0 it covered only the
    opening `if`.
  - A function body can be an extended test: `f() [[ -n x ]]` parses; 0.4.0
    rejected it.
  - `( ( echo nested ) )` parses to a `Subshell` holding a `Subshell`; 0.4.0
    read it as an arithmetic command.
  - Here-document error messages changed. For `cat <<EOF` with no closing
    `EOF` line, the message starts with
    ``unterminated here document; tag(s) `EOF` declared at 1,10``; for
    `cat <<` followed by a blank, it starts with
    `missing here-document tag at end of input`.
  - The tokenizer rejects more than 32 nested bracket-delimited expansions:
    33 nested `$(` given to `parse_program` raise `ParseError`.
- Parsed unit-enum values are the original class members, so identity checks
  such as `separator is SeparatorOperator.Async` now succeed.

### Fixed

- Type stubs mark variant bases as disjoint, improving type narrowing for
  pattern matching.

### Added

- Docstrings on the module, every parse function, every class and every enum
  variant, readable through `help()` and shown by editors from the type
  stubs, which carry the same text, including what each parser option
  changes.
- `BraceExpressionMember.NumberSequence.zero_padded_width`: the width each
  member is zero-padded to, or `None`. Upstream sets it when either bound is
  written with a leading zero, to the length of the longer bound as written.
  A `-` sign counts toward the width, and a zero after a `+` sign does not ask
  for padding: `{-01..3}` gives 3, `{+01..3}` gives `None`.

## [0.1.0] - 2026-09-10

### Added

- `parse_program`, `parse_word`, `parse_heredoc`, `parse_parameter` and
  `parse_brace_expansions` over `brush-parser` 0.4.0, each taking the five
  upstream `ParserOptions` booleans as keyword-only arguments.
- One frozen, structurally comparable class per upstream AST and word type;
  enum variants are nested `@final` subclasses usable in `match`. Nodes,
  enum members and errors support `pickle` and `copy`.
- `ParseError` with `.position` and `WordParseError` with `.input`, both
  `ValueError` subclasses carrying the upstream `Display` message.
- Hand-written type stubs checked by `mypy.stubtest`.
- `abi3-py312` wheels for macOS arm64 and manylinux x86_64 / aarch64, plus an
  sdist.

[Unreleased]: https://github.com/eigenigma/brush-parser-py/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/eigenigma/brush-parser-py/releases/tag/v0.1.0
