from textwrap import dedent

import pytest_check as check

from pylox.lox import Lox
from pylox.scanner import Scanner
from pylox.tokens import Token, TokenType

# Base test cases from https://github.com/munificent/craftinginterpreters/blob/master/test/scanning/numbers.lox
TEST_SRC = dedent(
    """\
    123
    123.456
    .456
    123.
    """
)

TRUTH_TOKENS = [
    Token(token_type=TokenType.NUMBER, lexeme="123", literal=123, lineno=0, col_offset=0),
    Token(token_type=TokenType.NUMBER, lexeme="123.456", literal=123.456, lineno=1, col_offset=0),
    Token(token_type=TokenType.NUMBER, lexeme=".456", literal=0.456, lineno=2, col_offset=0),
    Token(token_type=TokenType.NUMBER, lexeme="123.", literal=123.0, lineno=3, col_offset=0),
    Token(token_type=TokenType.EOF, lexeme="", literal=None, lineno=4, col_offset=0),
]


def test_number_scanning() -> None:
    scanner = Scanner(TEST_SRC, Lox())
    tokens = scanner.scan_tokens()

    for token, truth in zip(tokens, TRUTH_TOKENS, strict=True):
        # Check literals separately so we can use approximate comparisons on the floats
        check.equal(
            (token.token_type, token.lexeme, token.lineno, token.col_offset),
            (truth.token_type, truth.lexeme, truth.lineno, truth.col_offset),
        )
        check.almost_equal(token.literal, truth.literal)
        check.equal(type(token.literal), type(truth.literal))
