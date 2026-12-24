import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from slug import slugify  # noqa: E402


def test_basic():
    assert slugify("Hello, World!") == "hello-world"


def test_no_trailing_dash():
    assert not slugify("a" * 59 + " b c", max_len=60).endswith("-")
