"""Shared builders and narrowing helpers for hand-written expected trees."""

import inspect
from pathlib import Path

from brush_parser import _core as core

INSTALLED_STUB_DIR = Path(core.__file__).parent
E_ACUTE = "\u00e9"


def installed_stubs() -> dict[str, str]:
    return {
        path.name: path.read_text() for path in sorted(INSTALLED_STUB_DIR.glob("*.pyi"))
    }


def span(start: int, end: int) -> core.SourceSpan:
    """Span on line 1 from char index `start` to `end` (exclusive)."""
    return core.SourceSpan(
        core.SourcePosition(start, 1, start + 1),
        core.SourcePosition(end, 1, end + 1),
    )


def span_between(
    start: tuple[int, int, int], end: tuple[int, int, int]
) -> core.SourceSpan:
    """Span between two `(index, line, column)` positions."""
    return core.SourceSpan(core.SourcePosition(*start), core.SourcePosition(*end))


def unlocated(value: str) -> core.Word:
    """Word `value` with no location, as the parser builds it."""
    return core.Word(value, None)


def word(value: str, start: int) -> core.Word:
    """Word `value` located at char index `start` on line 1."""
    return core.Word(value, span(start, start + len(value)))


def prefixed(*items: core.CommandPrefixOrSuffixItem) -> core.Command:
    """`Command.Simple` with only the given prefix items."""
    return core.Command.Simple(
        core.SimpleCommand(core.CommandPrefix(items), None, None)
    )


def word_item(value: str, start: int) -> core.CommandPrefixOrSuffixItem:
    return core.CommandPrefixOrSuffixItem.Word(word(value, start))


def redirect_item(redirect: core.IoRedirect) -> core.CommandPrefixOrSuffixItem:
    return core.CommandPrefixOrSuffixItem.IoRedirect(redirect)


def simple(name: core.Word, *args: core.CommandPrefixOrSuffixItem) -> core.Command:
    """`Command.Simple` with no prefix and the given suffix items."""
    suffix = core.CommandSuffix(args) if args else None
    return core.Command.Simple(core.SimpleCommand(None, name, suffix))


def compound_command(command: core.CompoundCommand) -> core.Command:
    """`Command.Compound` with no redirections."""
    return core.Command.Compound(command, None)


def pipeline(*commands: core.Command) -> core.Pipeline:
    return core.Pipeline(None, bang=False, seq=commands)


def list_item(
    first: core.Pipeline,
    *additional: core.AndOr,
    separator: core.SeparatorOperator = core.SeparatorOperator.Sequence,
) -> core.CompoundListItem:
    return core.CompoundListItem(core.AndOrList(first, additional), separator)


def compound_list(*commands: core.Command) -> core.CompoundList:
    """One `Sequence` item per command, each a pipeline of that command alone."""
    return core.CompoundList(
        tuple(list_item(pipeline(command)) for command in commands)
    )


def brace_group(start: int, end: int, *commands: core.Command) -> core.CompoundCommand:
    """`{ ...; }` on line 1 spanning `start` to `end`, holding `commands`."""
    return core.CompoundCommand.BraceGroup(
        core.BraceGroupCommand(compound_list(*commands), span(start, end))
    )


def file_write(fd: int | None, target: core.Word) -> core.IoRedirect:
    """`[fd]> target`."""
    return core.IoRedirect.File(
        fd, core.IoFileRedirectKind.Write, core.IoFileRedirectTarget.Filename(target)
    )


def program(*items: core.CompoundListItem) -> core.Program:
    """Program of one complete command holding `items`."""
    return core.Program((core.CompoundList(items),))


def narrow[T](node: object, cls: type[T]) -> T:
    assert isinstance(node, cls), f"expected {cls.__qualname__}, got {node!r}"
    return node


def first_command(text: str, **options: bool) -> core.Command:
    """The first command of the first pipeline of `text`."""
    return (
        core.parse_program(text, **options)
        .complete_commands[0]
        .items[0]
        .list.first.seq[0]
    )


def compound[T](text: str, variant: type[T]) -> T:
    """The payload of the first command, a compound of class `variant`."""
    command = narrow(first_command(text), core.Command.Compound)
    return narrow(command.command, variant)


def extended_test(text: str) -> core.ExtendedTestExprCommand:
    return compound(text, core.CompoundCommand.ExtendedTest).command


def simple_command(text: str) -> core.SimpleCommand:
    return narrow(first_command(text), core.Command.Simple).command


def prefix_items(text: str) -> tuple[core.CommandPrefixOrSuffixItem, ...]:
    prefix = simple_command(text).prefix
    assert prefix is not None
    return prefix.items


def suffix_items(text: str) -> tuple[core.CommandPrefixOrSuffixItem, ...]:
    suffix = simple_command(text).suffix
    assert suffix is not None
    return suffix.items


def piece(text: str, **options: bool) -> core.WordPieceWithSource:
    pieces = core.parse_word(text, **options)
    assert len(pieces) == 1
    return pieces[0]


def text_piece(text: str, start: int) -> core.WordPieceWithSource:
    """`Text` piece `text` at char index `start` of the parsed word."""
    return core.WordPieceWithSource(core.WordPiece.Text(text), start, start + len(text))


def named(name: str) -> core.WordPiece:
    """The piece for `$name` or `${name}`."""
    return core.WordPiece.ParameterExpansion(
        core.ParameterExpr.Parameter(core.Parameter.Named(name), indirect=False)
    )


def expansion(text: str) -> core.ParameterExpr:
    return narrow(piece(text).piece, core.WordPiece.ParameterExpansion).expr


def exported_classes() -> list[type]:
    return [cls for name in core.__all__ if inspect.isclass(cls := getattr(core, name))]


def variant_classes(cls: type) -> list[type]:
    return [
        attribute
        for attribute in vars(cls).values()
        if inspect.isclass(attribute) and issubclass(attribute, cls)
    ]
