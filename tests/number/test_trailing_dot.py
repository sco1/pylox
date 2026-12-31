from textwrap import dedent

import pytest

from pylox.lox import Lox

# Base cases from https://github.com/munificent/craftinginterpreters/blob/master/test/number/trailing_dot.lox
TEST_SRC = dedent(
    """\
    print 123.;
    print 1.+.5;
    """
)

EXPECTED_STDOUTS = ["123.0", "1.5"]


def test_trailing_dot(capsys: pytest.CaptureFixture) -> None:
    interpreter = Lox()
    interpreter.run(TEST_SRC)

    assert not interpreter.had_error
    assert not interpreter.had_runtime_error

    all_out = capsys.readouterr().out.splitlines()
    assert all_out == EXPECTED_STDOUTS
