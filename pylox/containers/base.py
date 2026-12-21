from __future__ import annotations

import typing as t
from collections import abc
from dataclasses import dataclass

from pylox.callable import LoxCallable, LoxPropertyAccess
from pylox.error import LoxRuntimeError
from pylox.protocols.interpreter import SourceInterpreterProtocol
from pylox.tokens import Token


@dataclass
class _ContainerSetter(LoxCallable):
    parent: LoxContainer
    call_token: Token

    @property
    def arity(self) -> int:
        return 2

    def call(self, interpreter: SourceInterpreterProtocol, arguments: list[t.Any]) -> None:
        idx, value = arguments

        try:
            self.parent.items[idx] = value
        except IndexError:
            raise LoxRuntimeError(self.call_token, "Assignment index out of range.") from None


@dataclass
class _ContainerGetter(LoxCallable):
    parent: LoxContainer
    call_token: Token

    @property
    def arity(self) -> int:
        return 1

    def call(self, interpreter: SourceInterpreterProtocol, arguments: list[t.Any]) -> t.Any:
        try:
            return self.parent.items[arguments[0]]
        except IndexError:
            raise LoxRuntimeError(self.call_token, "Index out of range.") from None


class LoxContainer[T: abc.MutableSequence[t.Any]](LoxPropertyAccess):
    """
    Base class for Lox's container types.

    Since we've defined our builtin calls as objects already, we have to get creative with method
    access. Methods are dispatched from the container's `Get` expression as instances of
    `LoxCallable`. `Set` expressions are blocked by default.

    Container contents are stored in `items`, whose type is specified by the subclass; containers of
    the same type compare equal if their contents are equal.
    """

    items: T

    __hash__ = None

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, LoxContainer) or type(self) is not type(other):
            return NotImplemented

        return self.items == other.items

    def __len__(self) -> int:
        return len(self.items)

    def __str__(self) -> str:
        return str(self.items)

    def get(self, name: Token) -> LoxCallable:
        """Define basic setting & indexing methods."""
        match name.lexeme:
            case "get":
                return _ContainerGetter(self, name)
            case "set":
                return _ContainerSetter(self, name)
            case _:
                raise LoxRuntimeError(name, f"Undefined method: '{name.lexeme}'")

    def set(self, name: Token, value: t.Any) -> None:
        """Block `Set` expression, all methods dispatched by `Get` expressions."""
        raise LoxRuntimeError(name, "Cannot add properties to containers.")
