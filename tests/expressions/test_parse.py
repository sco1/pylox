import pytest
import pytest_check as check

from pylox import grammar
from pylox.ast_printer import AstPrinter
from pylox.lox import Lox
from pylox.parser import Parser
from pylox.scanner import Scanner


def _parse_single(src: str) -> grammar.Stmt:
    """Parse the provided source, which is expected to contain exactly one statement."""
    interpreter = Lox()
    tokens = Scanner(src, interpreter).scan_tokens()
    statements = Parser(tokens, interpreter).parse()

    assert not interpreter.had_error
    assert len(statements) == 1

    return statements[0]


EXPRESSION_PARSING_CASES = [
    # Base case from https://github.com/munificent/craftinginterpreters/blob/master/test/expressions/parse.lox
    ("(5 - (3 - 1)) + -1", "(+ (group (- 5 (group (- 3 1)))) (- 1))"),
    # Literals
    ("1.5", "1.5"),
    ("nil", "nil"),
    ("true", "true"),
    ("false", "false"),
    ('"hello world"', "hello world"),
    # Precedence & associativity
    ("1 + 2 * 3", "(+ 1 (* 2 3))"),
    ("(1 + 2) * 3", "(* (group (+ 1 2)) 3)"),
    ("1 - 2 - 3", "(- (- 1 2) 3)"),
    ("1 < 2 == 3 >= 4", "(== (< 1 2) (>= 3 4))"),
    ("-!x", "(- (! x))"),
    ("a and b or c", "(or (and a b) c)"),
    ("a or b and c", "(or a (and b c))"),
    # Variables & assignment
    ("x", "x"),
    ("a = 1", "(= a 1)"),
    ("a = b = c", "(= a (= b c))"),
    # Calls
    ("f()", "(call f)"),
    ("f(1, g(2), 3)", "(call f 1 (call g 2) 3)"),
    ("f()()", "(call (call f))"),
    # Properties
    ("a.b.c", "(. (. a b) c)"),
    ("a.b = 3", "(= a b 3)"),
    ("a.b().c", "(. (call (. a b)) c)"),
    ("this.x", "(. this x)"),
    ("super.m()", "(call (super m))"),
]


@pytest.mark.parametrize(("in_src", "truth_ast"), EXPRESSION_PARSING_CASES)
def test_expression_parsing(in_src: str, truth_ast: str) -> None:
    stmt = _parse_single(f"{in_src};")

    assert isinstance(stmt, grammar.Expression)
    check.equal(AstPrinter().dump(stmt.expr_expression), truth_ast)


STATEMENT_PARSING_CASES = [
    # Expression statements & print
    ("1 + 2;", "(; (+ 1 2))"),
    ("print nil;", "(print nil)"),
    # Variable declaration
    ("var x;", "(var x)"),
    ("var x = 1 + 2;", "(var x = (+ 1 2))"),
    # Blocks
    ("{}", "(block)"),
    ("{ var a = 1; print a; }", "(block (var a = 1) (print a))"),
    # Control flow
    ("if (a) print 1;", "(if a (print 1))"),
    ("if (a) print 1; else print 2;", "(if-else a (print 1) (print 2))"),
    ("if (a) if (b) print 1; else print 2;", "(if a (if-else b (print 1) (print 2)))"),
    ("while (x) { break; continue; }", "(while x (block (break) (continue)))"),
    (
        "for (var i = 0; i < 3; i = i + 1) print i;",
        "(block (var i = 0) (while (< i 3) (block (print i) (; (= i (+ i 1))))))",
    ),
    ("for (;;) break;", "(while true (break))"),
    # Functions
    ("fun f() {}", "(fun f())"),
    ("fun f(a, b) { print a; }", "(fun f(a b) (print a))"),
    ("fun f() { return; }", "(fun f() (return))"),
    ("fun f(a) { return a + 1; }", "(fun f(a) (return (+ a 1)))"),
    # Classes
    ("class A {}", "(class A)"),
    ("class A < B {}", "(class A < B)"),
    (
        "class A < B { init(x) { this.x = x; } m() { return super.m(); } }",
        "(class A < B (fun init(x) (; (= this x x))) (fun m() (return (call (super m)))))",
    ),
]


@pytest.mark.parametrize(("in_src", "truth_ast"), STATEMENT_PARSING_CASES)
def test_statement_parsing(in_src: str, truth_ast: str) -> None:
    stmt = _parse_single(in_src)
    check.equal(AstPrinter().dump(stmt), truth_ast)
