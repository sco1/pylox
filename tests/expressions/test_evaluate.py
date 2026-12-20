import pytest

from pylox.lox import Lox

# Base test cases from https://github.com/munificent/craftinginterpreters/blob/master/test/expressions/evaluate.lox
EVALUATION_CASES = [
    ("(5 - (3 - 1)) + -1", "2"),
]


@pytest.mark.parametrize(("in_src", "truth_out"), EVALUATION_CASES)
def test_expression_evaluation(in_src: str, truth_out: str, capsys: pytest.CaptureFixture) -> None:
    interpreter = Lox()
    interpreter.run(f"print {in_src};")

    assert not interpreter.had_error
    assert not interpreter.had_runtime_error

    all_out = capsys.readouterr().out.strip()
    assert all_out == truth_out
