import pytest

from solution import is_prime


@pytest.mark.parametrize(
    "number, expected",
    [
        (2, True),
        (3, True),
        (7, True),
        (11, True),
        (97, True),
        (4, False),
        (10, False),
        (49, False),
        (1, False),
        (0, False),
        (-5, False),
    ]
)
def test_is_prime(number, expected):

    assert is_prime(number) is expected