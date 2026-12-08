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
        """`predicate operand`."""

        __match_args__ = ("predicate", "operand")
        def __new__(cls, predicate: UnaryPredicate, operand: Word) -> Self: ...
        @property
        def predicate(self) -> UnaryPredicate: ...
        @property
        def operand(self) -> Word: ...

    @final
    class BinaryTest(ExtendedTestExpr):
        """`left predicate right`."""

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
