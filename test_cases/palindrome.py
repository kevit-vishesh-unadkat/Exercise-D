import pytest

from solution import is_palindrome


@pytest.mark.parametrize(
    "value, expected",
    [
        ("madam", True),
        ("racecar", True),
        ("hello", False),
        ("Madam", True),
        ("RaceCar", True),
        ("", True),
        ("a", True),
        ("A man a plan a canal Panama", True),
        ("Never odd or even", True),
        ("Was it a car or a cat I saw?", True),
    ]
)
def test_palindrome(value, expected):

    assert is_palindrome(value) is expected