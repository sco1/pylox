from textwrap import dedent

import pytest

from pylox.lox import Lox

TEST_SRC = dedent(
    """\
    var a = 0;
    while (a < 2) {
        print a;
        var b = 10;
        while (b < 13) {
            print "inner";
            if (b == 11) {
                b = b + 1;
                continue;
            }
            else {
                print b;
                b = b + 1;
            }
        }
        a = a + 1;
    }
    // expect: 0
    // expect: inner
    // expect: 10
    // expect: inner
    // expect: inner
    // expect: 12
    // expect: 1
    // expect: inner
    // expect: 10
    // expect: inner
    // expect: inner
    // expect: 12
    """
)

EXPECTED_STDOUTS = [
    "0",
    "inner",
    "10",
    "inner",
    "inner",
    "12",
    "1",
    "inner",
    "10",
    "inner",
    "inner",
    "12",
]


def test_nested_while_continue(capsys: pytest.CaptureFixture) -> None:
    interpreter = Lox()
    interpreter.run(TEST_SRC)

    assert not interpreter.had_error
    assert not interpreter.had_runtime_error

    all_out = capsys.readouterr().out.splitlines()
    assert all_out == EXPECTED_STDOUTS
