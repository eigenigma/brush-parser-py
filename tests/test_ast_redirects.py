import pytest

from brush_parser import _core as core
from tests._helpers import (
    brace_group,
    compound_list,
    file_write,
    list_item,
    narrow,
    pipeline,
    prefixed,
    program,
    redirect_item,
    simple,
    span,
    suffix_items,
    word,
)


def redirect(text: str) -> core.IoRedirect:
    """The only suffix item of the first command, a redirection."""
    (item,) = suffix_items(text)
    return narrow(item, core.CommandPrefixOrSuffixItem.IoRedirect).redirect


def heredoc_body(value: str, start: int, end: int) -> core.Word:
    """A one-line here-document body; its span runs through the delimiter line."""
    return core.Word(
        value,
        core.SourceSpan(
            core.SourcePosition(start, 2, 1), core.SourcePosition(end, 4, 1)
        ),
    )


@pytest.mark.parametrize(
    ("operator", "kind"),
    [
        ("<", core.IoFileRedirectKind.Read),
        (">", core.IoFileRedirectKind.Write),
        (">>", core.IoFileRedirectKind.Append),
        ("<>", core.IoFileRedirectKind.ReadAndWrite),
        (">|", core.IoFileRedirectKind.Clobber),
    ],
)
def test_file_redirect_kinds(operator, kind):
    text = f"cat {operator} f"
    assert redirect(text) == core.IoRedirect.File(
        None, kind, core.IoFileRedirectTarget.Filename(word("f", len(text) - 1))
    )


@pytest.mark.parametrize(
    ("text", "fd", "kind", "target"),
    [
        ("cat <&3", None, core.IoFileRedirectKind.DuplicateInput, "3"),
        ("cat 3<&0", 3, core.IoFileRedirectKind.DuplicateInput, "0"),
        ("cat 2>&1", 2, core.IoFileRedirectKind.DuplicateOutput, "1"),
        ("cat >&f", None, core.IoFileRedirectKind.DuplicateOutput, "f"),
        ("cat 3>&-", 3, core.IoFileRedirectKind.DuplicateOutput, "-"),
        ("cat 3>&4-", 3, core.IoFileRedirectKind.DuplicateOutput, "4-"),
    ],
)
def test_duplicate_redirects(text, fd, kind, target):
    assert redirect(text) == core.IoRedirect.File(
        fd,
        kind,
        core.IoFileRedirectTarget.Duplicate(word(target, len(text) - len(target))),
    )


@pytest.mark.parametrize(
    ("text", "kind", "substitution"),
    [
        (
            "cat < <(x)",
            core.IoFileRedirectKind.Read,
            core.ProcessSubstitutionKind.Read,
        ),
        (
            "cat < >(x)",
            core.IoFileRedirectKind.Read,
            core.ProcessSubstitutionKind.Write,
        ),
    ],
)
def test_process_substitution_target(text, kind, substitution):
    body = core.SubshellCommand(compound_list(simple(word("x", 8))), span(7, 10))
    assert redirect(text) == core.IoRedirect.File(
        None, kind, core.IoFileRedirectTarget.ProcessSubstitution(substitution, body)
    )


def stderr_to_stdout() -> core.IoRedirect:
    return core.IoRedirect.File(
        2, core.IoFileRedirectKind.DuplicateOutput, core.IoFileRedirectTarget.Fd(1)
    )


def test_pipe_with_stderr_adds_a_descriptor_redirect_to_the_left_command():
    left = simple(word("a", 0), redirect_item(stderr_to_stdout()))
    assert core.parse_program("a |& b") == program(
        list_item(pipeline(left, simple(word("b", 5))))
    )


def test_pipe_with_stderr_after_a_compound_command_appends_to_its_redirects():
    left = core.Command.Compound(
        brace_group(0, 6, simple(word("a", 2))),
        core.RedirectList((file_write(None, word("f", 8)), stderr_to_stdout())),
    )
    assert core.parse_program("{ a; } >f |& b") == program(
        list_item(pipeline(left, simple(word("b", 13))))
    )


@pytest.mark.parametrize("explicit", ["", ">f "])
def test_pipe_with_stderr_after_a_function_appends_to_its_body_redirects(explicit):
    text = f"f() {{ a; }} {explicit}|& b"
    written = (file_write(None, word("f", 12)),) if explicit else ()
    body = core.FunctionBody(
        brace_group(4, 10, simple(word("a", 6))),
        core.RedirectList((*written, stderr_to_stdout())),
    )
    left = core.Command.Function(core.FunctionDefinition(word("f", 0), body))
    assert core.parse_program(text) == program(
        list_item(pipeline(left, simple(word("b", len(text) - 1))))
    )


def here_document(
    fd: int | None,
    here_end: core.Word,
    doc: core.Word,
    *,
    remove_tabs: bool = False,
    requires_expansion: bool = True,
) -> core.IoRedirect:
    return core.IoRedirect.HereDocument(
        fd, core.IoHereDocument(remove_tabs, requires_expansion, here_end, doc)
    )


def test_here_document_body_span_runs_through_the_delimiter_line():
    text = "cat <<EOF\nx\nEOF\nnext\n"
    assert redirect(text) == here_document(
        None, word("EOF", 6), heredoc_body("x\n", 10, 16)
    )


def test_here_document_with_descriptor():
    text = "cat 3<<EOF\nx\nEOF\n"
    assert redirect(text) == here_document(
        3, word("EOF", 7), heredoc_body("x\n", 11, 17)
    )


def test_here_document_with_tab_removal():
    text = "cat <<-EOF\n\tx\nEOF\n"
    assert redirect(text) == here_document(
        None, word("EOF", 7), heredoc_body("x\n", 11, 18), remove_tabs=True
    )


@pytest.mark.parametrize("delimiter", ["'EOF'", '"EOF"', 'E"O"F', "\\EOF", "E\\OF"])
def test_any_quoting_in_the_delimiter_disables_expansion(delimiter):
    text = f"cat <<{delimiter}\n$x\nEOF\n"
    body = heredoc_body("$x\n", 7 + len(delimiter), len(text))
    assert redirect(text) == here_document(
        None, word(delimiter, 6), body, requires_expansion=False
    )


def test_here_string():
    assert redirect("cat <<< w") == core.IoRedirect.HereString(None, word("w", 8))
    assert redirect("cat 3<<< w") == core.IoRedirect.HereString(3, word("w", 9))


def test_output_and_error():
    assert redirect("cat &>f") == core.IoRedirect.OutputAndError(
        word("f", 6), append=False
    )
    assert redirect("cat &>>f") == core.IoRedirect.OutputAndError(
        word("f", 7), append=True
    )


def test_redirect_list_keeps_source_order():
    redirects = core.RedirectList(
        (
            file_write(None, word("f", 8)),
            core.IoRedirect.File(
                2,
                core.IoFileRedirectKind.DuplicateOutput,
                core.IoFileRedirectTarget.Duplicate(word("1", 13)),
            ),
        )
    )
    assert core.parse_program("{ a; } >f 2>&1") == program(
        list_item(
            pipeline(
                core.Command.Compound(
                    brace_group(0, 6, simple(word("a", 2))), redirects
                )
            )
        )
    )


def test_sh_mode_reads_ampersand_before_redirect_as_a_separator():
    write = file_write(None, word("f", 6))
    redirect_only = prefixed(redirect_item(write))
    assert core.parse_program("cat &>f", sh_mode=True) == program(
        list_item(
            pipeline(simple(word("cat", 0))), separator=core.SeparatorOperator.Async
        ),
        list_item(pipeline(redirect_only)),
    )


@pytest.mark.parametrize("text", ["cat <<< w", "cat < <(x)", "cat > >(x)"])
def test_sh_mode_rejects_here_strings_and_process_substitution(text):
    with pytest.raises(core.ParseError):
        core.parse_program(text, sh_mode=True)
