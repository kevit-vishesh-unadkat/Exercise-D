import pytest

from solution import factorial


@pytest.mark.parametrize(
    "number, expected",
    [
        (0, 1),
        (1, 1),
        (3, 6),
        (5, 120),
        (7, 5040),
        (10, 3628800),
    ]
)
def test_factorial(number, expected):

    assert factorial(number) == expected


def test_negative_number():

    with pytest.raises(ValueError):
        factorial(-1)


def test_invalid_input():

    with pytest.raises(TypeError):
        factorial("hello")