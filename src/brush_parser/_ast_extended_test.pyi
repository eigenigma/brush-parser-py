from typing import ClassVar, Self, final

from typing_extensions import disjoint_base

from ._ast_words import Word
from ._node import _Node
from ._source import SourceSpan

@final
class ExtendedTestExprCommand(_Node):
    """`[[ expr ]]`."""

    __match_args__ = ("expr", "loc")
    def __new__(cls, expr: ExtendedTestExpr, loc: SourceSpan) -> Self: ...
    @property
    def expr(self) -> ExtendedTestExpr: ...
    @property
    def loc(self) -> SourceSpan: ...

@disjoint_base
class ExtendedTestExpr(_Node):
    """An expression inside `[[ ]]`.

    `!` binds tighter than `&&`, and `&&` tighter than `||`; `&&` and `||`
    group to the left.
    """
    @final
    class And(ExtendedTestExpr):
        """`left && right`."""

        __match_args__ = ("left", "right")
        def __new__(cls, left: ExtendedTestExpr, right: ExtendedTestExpr) -> Self: ...
        @property
        def left(self) -> ExtendedTestExpr: ...
        @property
        def right(self) -> ExtendedTestExpr: ...

    @final
    class Or(ExtendedTestExpr):
        """`left || right`."""

        __match_args__ = ("left", "right")
        def __new__(cls, left: ExtendedTestExpr, right: ExtendedTestExpr) -> Self: ...
        @property
        def left(self) -> ExtendedTestExpr: ...
        @property
        def right(self) -> ExtendedTestExpr: ...

    @final
    class Not(ExtendedTestExpr):
        """`! expr`."""

        __match_args__ = ("expr",)
        def __new__(cls, expr: ExtendedTestExpr) -> Self: ...
        @property
        def expr(self) -> ExtendedTestExpr: ...

    @final
    class Parenthesized(ExtendedTestExpr):
        """`( expr )`."""

        __match_args__ = ("expr",)
        def __new__(cls, expr: ExtendedTestExpr) -> Self: ...
        @property
        def expr(self) -> ExtendedTestExpr: ...

    @final
    class UnaryTest(ExtendedTestExpr):
        """`predicate operand`, or a bare `operand` with `StringHasNonZeroLength`."""

        __match_args__ = ("predicate", "operand")
        def __new__(cls, predicate: UnaryPredicate, operand: Word) -> Self: ...
        @property
        def predicate(self) -> UnaryPredicate: ...
        @property
        def operand(self) -> Word: ...

    @final
    class BinaryTest(ExtendedTestExpr):
        """`left predicate right`.

        For `=~`, `right` has no location, and whitespace between its
        tokens collapses to one space: `(x  y)|z` becomes `(x y)|z`.
        """

        __match_args__ = ("predicate", "left", "right")
        def __new__(
            cls, predicate: BinaryPredicate, left: Word, right: Word
        ) -> Self: ...
        @property
        def predicate(self) -> BinaryPredicate: ...
        @property
        def left(self) -> Word: ...
        @property
        def right(self) -> Word: ...

@final
class UnaryPredicate(_Node):
    """A unary operator inside `[[ ]]`.

    `FileExists` is `-e` or `-a`, `FileExistsAndIsBlockSpecialFile` is
    `-b`, `FileExistsAndIsCharSpecialFile` is `-c`, `FileExistsAndIsDir` is
    `-d`, `FileExistsAndIsRegularFile` is `-f`, `FileExistsAndIsSetgid` is
    `-g`, `FileExistsAndIsSymlink` is `-h` or `-L`,
    `FileExistsAndHasStickyBit` is `-k`, `FileExistsAndIsFifo` is `-p`,
    `FileExistsAndIsReadable` is `-r`, `FileExistsAndIsNotZeroLength` is
    `-s`, `FdIsOpenTerminal` is `-t`, `FileExistsAndIsSetuid` is `-u`,
    `FileExistsAndIsWritable` is `-w`, `FileExistsAndIsExecutable` is `-x`,
    `FileExistsAndOwnedByEffectiveGroupId` is `-G`,
    `FileExistsAndModifiedSinceLastRead` is `-N`,
    `FileExistsAndOwnedByEffectiveUserId` is `-O`, `FileExistsAndIsSocket`
    is `-S`, `ShellOptionEnabled` is `-o`, `ShellVariableIsSetAndAssigned`
    is `-v`, `ShellVariableIsSetAndNameRef` is `-R`, `StringHasZeroLength`
    is `-z`, and `StringHasNonZeroLength` is `-n`.
    """

    FileExists: ClassVar[UnaryPredicate]
    FileExistsAndIsBlockSpecialFile: ClassVar[UnaryPredicate]
    FileExistsAndIsCharSpecialFile: ClassVar[UnaryPredicate]
    FileExistsAndIsDir: ClassVar[UnaryPredicate]
    FileExistsAndIsRegularFile: ClassVar[UnaryPredicate]
    FileExistsAndIsSetgid: ClassVar[UnaryPredicate]
    FileExistsAndIsSymlink: ClassVar[UnaryPredicate]
    FileExistsAndHasStickyBit: ClassVar[UnaryPredicate]
    FileExistsAndIsFifo: ClassVar[UnaryPredicate]
    FileExistsAndIsReadable: ClassVar[UnaryPredicate]
    FileExistsAndIsNotZeroLength: ClassVar[UnaryPredicate]
    FdIsOpenTerminal: ClassVar[UnaryPredicate]
    FileExistsAndIsSetuid: ClassVar[UnaryPredicate]
    FileExistsAndIsWritable: ClassVar[UnaryPredicate]
    FileExistsAndIsExecutable: ClassVar[UnaryPredicate]
    FileExistsAndOwnedByEffectiveGroupId: ClassVar[UnaryPredicate]
    FileExistsAndModifiedSinceLastRead: ClassVar[UnaryPredicate]
    FileExistsAndOwnedByEffectiveUserId: ClassVar[UnaryPredicate]
    FileExistsAndIsSocket: ClassVar[UnaryPredicate]
    ShellOptionEnabled: ClassVar[UnaryPredicate]
    ShellVariableIsSetAndAssigned: ClassVar[UnaryPredicate]
    ShellVariableIsSetAndNameRef: ClassVar[UnaryPredicate]
    StringHasZeroLength: ClassVar[UnaryPredicate]
    StringHasNonZeroLength: ClassVar[UnaryPredicate]

@final
class BinaryPredicate(_Node):
    """A binary operator inside `[[ ]]`.

    `FilesReferToSameDeviceAndInodeNumbers` is `-ef`,
    `LeftFileIsNewerOrExistsWhenRightDoesNot` is `-nt`,
    `LeftFileIsOlderOrDoesNotExistWhenRightDoes` is `-ot`,
    `StringExactlyMatchesPattern` is `==` or `=`,
    `StringDoesNotExactlyMatchPattern` is `!=`, `StringMatchesRegex` is
    `=~`, `StringContainsSubstring` is `=~` with a right operand that
    starts with `'` or `"`, `LeftSortsBeforeRight` is `<`,
    `LeftSortsAfterRight` is `>`, `ArithmeticEqualTo` is `-eq`,
    `ArithmeticNotEqualTo` is `-ne`, `ArithmeticLessThan` is `-lt`,
    `ArithmeticLessThanOrEqualTo` is `-le`, `ArithmeticGreaterThan` is
    `-gt`, and `ArithmeticGreaterThanOrEqualTo` is `-ge`.

    `StringExactlyMatchesString` (`=` or `==`) and
    `StringDoesNotExactlyMatchString` (`!=`) mirror upstream's parser for
    the `test` builtin. No entry point here produces them: `test a = b`
    parses as a simple command.
    """

    FilesReferToSameDeviceAndInodeNumbers: ClassVar[BinaryPredicate]
    LeftFileIsNewerOrExistsWhenRightDoesNot: ClassVar[BinaryPredicate]
    LeftFileIsOlderOrDoesNotExistWhenRightDoes: ClassVar[BinaryPredicate]
    StringExactlyMatchesPattern: ClassVar[BinaryPredicate]
    StringDoesNotExactlyMatchPattern: ClassVar[BinaryPredicate]
    StringMatchesRegex: ClassVar[BinaryPredicate]
    StringExactlyMatchesString: ClassVar[BinaryPredicate]
    StringDoesNotExactlyMatchString: ClassVar[BinaryPredicate]
    StringContainsSubstring: ClassVar[BinaryPredicate]
    LeftSortsBeforeRight: ClassVar[BinaryPredicate]
    LeftSortsAfterRight: ClassVar[BinaryPredicate]
    ArithmeticEqualTo: ClassVar[BinaryPredicate]
    ArithmeticNotEqualTo: ClassVar[BinaryPredicate]
    ArithmeticLessThan: ClassVar[BinaryPredicate]
    ArithmeticLessThanOrEqualTo: ClassVar[BinaryPredicate]
    ArithmeticGreaterThan: ClassVar[BinaryPredicate]
    ArithmeticGreaterThanOrEqualTo: ClassVar[BinaryPredicate]
