import typing as t
from collections import abc

from pylox import grammar
from pylox.interpreter import stringify
from pylox.tokens import Token

type ASTPart = grammar.Expr | grammar.Stmt | Token | str | abc.Sequence[ASTPart]


class AstPrinter:
    """The pylox AST prettyprinter!"""

    def _transform(self, parts: abc.Iterable[ASTPart]) -> abc.Iterator[str]:
        for p in parts:
            match p:
                case grammar.Expr() | grammar.Stmt():
                    yield p.accept(self)
                case Token():
                    yield p.lexeme
                # str is a sequence, so match it first
                case str():
                    yield p
                case abc.Sequence():
                    yield from self._transform(p)
                case _:
                    t.assert_never(p)

    def _parenthesize(self, name: str, *parts: ASTPart) -> str:
        return f"({' '.join([name, *self._transform(parts)])})"

    def dump(self, node: grammar.Expr | grammar.Stmt) -> str:
        """Return a formatted dump of the tree in `node`."""
        return node.accept(self)

    def visit_Assign(self, expr: grammar.Assign) -> str:
        return self._parenthesize("=", expr.name, expr.value)

    def visit_Binary(self, expr: grammar.Binary) -> str:
        return self._parenthesize(expr.token_operator.lexeme, expr.expr_left, expr.expr_right)

    def visit_Call(self, expr: grammar.Call) -> str:
        return self._parenthesize("call", expr.callee, expr.arguments)

    def visit_Get(self, expr: grammar.Get) -> str:
        return self._parenthesize(".", expr.object_, expr.name)

    def visit_Grouping(self, expr: grammar.Grouping) -> str:
        return self._parenthesize("group", expr.expr_expression)

    def visit_Literal(self, expr: grammar.Literal) -> str:
        return stringify(expr.object_value)

    def visit_Logical(self, expr: grammar.Logical) -> str:
        return self._parenthesize(expr.token_operator.lexeme, expr.expr_left, expr.expr_right)

    def visit_Set(self, expr: grammar.Set) -> str:
        return self._parenthesize("=", expr.object_, expr.name, expr.value)

    def visit_Super(self, expr: grammar.Super) -> str:
        return self._parenthesize(expr.keyword.lexeme, expr.method)

    def visit_This(self, expr: grammar.This) -> str:
        return expr.keyword.lexeme

    def visit_Unary(self, expr: grammar.Unary) -> str:
        return self._parenthesize(expr.token_operator.lexeme, expr.expr_right)

    def visit_Variable(self, expr: grammar.Variable) -> str:
        return expr.name.lexeme

    def visit_Block(self, stmt: grammar.Block) -> str:
        return self._parenthesize("block", stmt.statements)

    def visit_Class(self, stmt: grammar.Class) -> str:
        base = f"class {stmt.name.lexeme}"
        if stmt.superclass is not None:
            base = f"{base} < {stmt.superclass.name.lexeme}"

        return self._parenthesize(base, stmt.methods)

    def visit_Expression(self, stmt: grammar.Expression) -> str:
        return self._parenthesize(";", stmt.expr_expression)

    def visit_Function(self, stmt: grammar.Function) -> str:
        base = f"fun {stmt.name.lexeme}({' '.join(p.lexeme for p in stmt.params)})"
        return self._parenthesize(base, stmt.body)

    def visit_If(self, stmt: grammar.If) -> str:
        if stmt.else_branch is None:
            return self._parenthesize("if", stmt.condition, stmt.then_branch)

        return self._parenthesize("if-else", stmt.condition, stmt.then_branch, stmt.else_branch)

    def visit_Var(self, stmt: grammar.Var) -> str:
        if stmt.initializer is None:
            return self._parenthesize("var", stmt.name)

        return self._parenthesize("var", stmt.name, "=", stmt.initializer)

    def visit_Return(self, stmt: grammar.Return) -> str:
        if stmt.value is None:
            return self._parenthesize(stmt.keyword.lexeme)

        return self._parenthesize(stmt.keyword.lexeme, stmt.value)

    def visit_Print(self, stmt: grammar.Print) -> str:
        return self._parenthesize("print", stmt.expr_expression)

    def visit_While(self, stmt: grammar.While) -> str:
        if stmt.increment is None:
            return self._parenthesize("while", stmt.condition, stmt.body)

        return self._parenthesize("while-inc", stmt.condition, stmt.body, stmt.increment)

    def visit_Break(self, stmt: grammar.Break) -> str:
        return self._parenthesize(stmt.keyword.lexeme)

    def visit_Continue(self, stmt: grammar.Continue) -> str:
        return self._parenthesize(stmt.keyword.lexeme)
