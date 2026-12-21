from textwrap import dedent

import pytest

from pylox.lox import Lox

TEST_SRC = dedent(
    """\
    for (var a = 0; a < 2; a = a + 1) {
        print a;

        for (var b = 10; b < 13; b = b + 1) {
            if (b == 11) continue; else print b;
        }
    }
    // expect: 0
    // expect: 10
    // expect: 12
    // expect: 1
    // expect: 10
    // expect: 12
    """
)

EXPECTED_STDOUTS = ["0", "10", "12", "1", "10", "12"]


def test_nested_for_continue(capsys: pytest.CaptureFixture) -> None:
    interpreter = Lox()
    interpreter.run(TEST_SRC)

    assert not interpreter.had_error
    assert not interpreter.had_runtime_error

    all_out = capsys.readouterr().out.splitlines()
    assert all_out == EXPECTED_STDOUTS
