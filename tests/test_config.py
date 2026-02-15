
import pytest

from modules.config import require_env


def test_require_env_returns_value(monkeypatch):
    monkeypatch.setenv("MY_TEST_VAR", "value")
    assert require_env("MY_TEST_VAR") == "value"


def test_require_env_raises_if_missing(monkeypatch):
    monkeypatch.delenv("MISSING_VAR", raising=False)
    with pytest.raises(ValueError):
        require_env("MISSING_VAR")
