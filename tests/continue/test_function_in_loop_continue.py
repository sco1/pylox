from textwrap import dedent

import pytest

from pylox.lox import Lox

TEST_SRC = dedent(
    """\
    var a = 0;
    while (a < 1) {
        a = a + 1;
        fun f() {
            continue;  // Expect resolver error: Can't use 'continue' outside of a for or while loop.
        }
        f();
    }
    """
)

EXPECTED_STDOUTS = ["5:9: LoxResolverError: Can't use 'continue' outside of a for or while loop."]


def test_function_in_loop_continue(capsys: pytest.CaptureFixture) -> None:
    interpreter = Lox()
    interpreter.run(TEST_SRC)

    assert interpreter.had_error
    assert not interpreter.had_runtime_error

    all_out = capsys.readouterr().out.splitlines()
    assert all_out == EXPECTED_STDOUTS
