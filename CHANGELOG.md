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

## [0.2.0] - 2026-12-09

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
  - Extended tests accept different input. Now rejected: `[[ x` followed
    by a newline and `]]`, and `[[ -z == x ]]`, which 0.4.0 read as a
    binary test. Now accepted: `[[ -z == ]]` as a unary test of the word
    `==`, a newline right after `!` or `(`, and `[[ x ]] |& cat`, which
    gives the test a `2>&1` redirect.
  - Here-document error messages changed. For `cat <<EOF` with no closing
    `EOF` line, the message starts with
    ``unterminated here document; tag(s) `EOF` declared at 1,10``; for
    input that ends with `cat <<` and a space, it starts with
    `missing here-document tag at end of input`.
  - A here-document tag written as `$(tag)` matches a closing `$(tag)`
    line; 0.4.0 reported the here document as unterminated.
  - A here document opened inside a nested command substitution parses when
    more commands follow it inside the outer substitution: the lines
    `echo $(echo $(cat <<EOF)`, `body`, `EOF`, `echo more` and `)` parse;
    0.4.0 raised `ParseError`.
  - A here document opened inside a command substitution stays inside it.
    For `x="$(cat <<EOF)"` followed by `body` and `EOF` lines, the
    assignment's value holds the operator, tag and body, and the command
    has no `IoRedirect.HereDocument`; 0.4.0 attached the here document to
    the outer command and left `$(cat )` in the value.
  - An empty quoted tag with nothing after it, as in `cat <<''` and a
    newline ending the input, raises `ParseError` as an unterminated here
    document; 0.4.0 returned an empty body.
  - An unterminated `$(`, `$((` or `$[` in a word raises `WordParseError`:
    `parse_word` and `parse_heredoc` raise for `a$(echo` or `$((1 +`, where
    0.4.0 returned them as text pieces.
  - `parse_brace_expansions` returns `None` when the first piece of the
    word fails on an unterminated expansion, as in `$(x` or `"a$(`, and
    raises when a complete piece parses before the failure, as the `a` in
    `a$(` does; 0.4.0 returned `a$(` and `$(x` as text.
  - A `$[` expansion runs to its matching `]`: `parse_word("$[ a[1] + 2 ]")`
    gives one `ArithmeticExpression` over the whole word, where 0.4.0
    stopped at the subscript's `]` and left `Text(" + 2 ]")`.
  - The word parsers find the end of a command substitution as the program
    parser does. For `$(echo hi # )` followed by a newline and `)`,
    `parse_word` returns one `CommandSubstitution` up to the final `)`,
    where 0.4.0 stopped at the `)` in the comment. With
    `enable_extended_globbing=False`, `parse_word("$(echo @(#))")` raises
    `WordParseError`; 0.4.0 accepted it.
  - Text inside `${...}` parses more leniently: `echo ${x:-a@(}` parses,
    where 0.4.0 raised an unterminated extglob error.
  - A tab inside `"${x:-a<tab>b}"` stays a tab in `Word.value`; 0.4.0
    turned it into a space.
  - `$$` followed by `{` is the process ID and literal text in a program:
    `echo $${u` parses, matching what `parse_word` already returned, where
    0.4.0 raised an unterminated variable expression error. An unclosed
    `${u` still raises.
  - A quoted `)` inside an extended glob parses: `echo @(a|')'|b)x` no
    longer raises an unterminated-quote error.
  - `WordPiece.BackquotedCommandSubstitution.command` unescapes `\$` to `$`
    and `\\` to `\`: `` `echo \$USER` `` gives `echo $USER`; 0.4.0 kept
    the backslash in both. A `\\` right before the closing backquote stays a
    pair.
  - The tokenizer rejects more than 32 nested bracket-delimited expansions:
    33 nested `$(` given to `parse_program` raise `ParseError`.
  - A word after a backslash-newline continuation starts at its first
    character: in `echo word \` followed by a newline and `next`, the
    `next` word's `loc` starts on line 2; 0.4.0 started it at the
    backslash.
  - A continuation inside an operator or expansion joins it: `a&`,
    backslash-newline, `&b` parses as `a && b`, and `$`, backslash-newline,
    `(x)` gives the word `$(x)`; 0.4.0 raised `ParseError` for both.
  - Numbers too large for their field no longer panic with a
    `PanicException`: `parse_brace_expansions` returns a sequence with an
    oversized increment as `Text`, `parse_program` reads an oversized
    descriptor before `>` as an ordinary word, and `parse_word` reads
    `~99999999999999999999` as `TildeExpr.UserHome`.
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

[Unreleased]: https://github.com/eigenigma/brush-parser-py/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/eigenigma/brush-parser-py/releases/tag/v0.2.0
[0.1.0]: https://github.com/eigenigma/brush-parser-py/releases/tag/v0.1.0
