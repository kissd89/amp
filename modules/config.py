import os


def require_env(name: str) -> str:
    """Return a required environment variable or raise if missing."""
    value = os.environ.get(name)
    if not value:
        raise ValueError(f"Missing required env var: {name}")
    return value
