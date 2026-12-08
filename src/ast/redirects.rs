use brush_parser::ast as upstream;
use pyo3::prelude::*;

use crate::ast::commands::ProcessSubstitutionKind;
use crate::ast::compound::SubshellCommand;
use crate::ast::words::Word;
use crate::convert::{from_rust_enum, from_rust_struct};
use crate::node::{node_enum, node_struct, unit_enum};
use crate::seq::Seq;

node_struct! {
    /// Redirections in source order.
    RedirectList { items: Seq<Py<IoRedirect>> }
}

node_enum! {
    /// One redirection.
    ///
    /// `fd` is `None` unless the source spells a descriptor out; `|&` adds
    /// `2>&1` with `fd=2` to the command on its left. Upstream records no
    /// location for redirections.
    IoRedirect {
        /// `[fd]` followed by an `IoFileRedirectKind` operator and its target.
        File {
            fd: Option<i32>,
            kind: Py<IoFileRedirectKind>,
            target: Py<IoFileRedirectTarget>
        },
        /// `[fd]<<` or `[fd]<<-` followed by a here-document.
        HereDocument {
            fd: Option<i32>,
            document: Py<IoHereDocument>
        },
        /// `[fd]<<< word`; `sh_mode=True` rejects it.
        HereString {
            fd: Option<i32>,
            word: Py<Word>
        },
        /// `&> target`, or `&>> target` when `append` is true.
        ///
        /// With `sh_mode=True`, `&` ends the command instead.
        OutputAndError {
            target: Py<Word>,
            append: bool
        },
    }
}

unit_enum! {
    /// The operator of a file redirection.
    ///
    /// `Read` is `<`, `Write` is `>`, `Append` is `>>`, `ReadAndWrite` is `<>`,
    /// `Clobber` is `>|`, `DuplicateInput` is `<&`, and `DuplicateOutput` is
    /// `>&`.
    upstream::IoFileRedirectKind => IoFileRedirectKind {
        Read,
        Write,
        Append,
        ReadAndWrite,
        Clobber,
        DuplicateInput,
        DuplicateOutput,
    }
}

node_enum! {
    /// What a file redirection reads from or writes to.
    IoFileRedirectTarget {
        /// A filename.
        Filename {
            word: Py<Word>
        },
        /// A literal descriptor; only the `2>&1` that `|&` adds holds one.
        Fd {
            fd: i32
        },
        /// `<(list)` or `>(list)`; `sh_mode=True` rejects it.
        ProcessSubstitution {
            kind: Py<ProcessSubstitutionKind>,
            command: Py<SubshellCommand>
        },
        /// The word after `<&` or `>&`.
        ///
        /// It expands to a filename, a descriptor, `-` to close `fd`, or a
        /// descriptor followed by `-` to move it.
        Duplicate {
            word: Py<Word>
        },
    }
}

node_struct! {
    /// A here-document body and its delimiter.
    ///
    /// `remove_tabs` is true for `<<-`. `requires_expansion` is true when no
    /// part of `here_end` is quoted or escaped, so the body undergoes
    /// expansion. `doc.loc` runs through the delimiter line.
    IoHereDocument {
        remove_tabs: bool,
        requires_expansion: bool,
        here_end: Py<Word>,
        doc: Py<Word>,
    }
}

from_rust_struct!(upstream::RedirectList => RedirectList(items));

from_rust_enum!(upstream::IoRedirect => IoRedirect {
    File(fd, kind, target),
    HereDocument(fd, document),
    HereString(fd, word),
    OutputAndError(target, append),
});

from_rust_enum!(upstream::IoFileRedirectTarget => IoFileRedirectTarget {
    Filename(word),
    Fd(fd),
    ProcessSubstitution(kind, command),
    Duplicate(word),
});

from_rust_struct!(upstream::IoHereDocument => IoHereDocument { remove_tabs, requires_expansion, here_end, doc });
