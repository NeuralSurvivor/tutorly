import os


class ConfigError(Exception):
    """Raised when required configuration is missing."""


def require_env(*names: str) -> None:
    missing = [n for n in names if not os.environ.get(n)]
    if missing:
        raise ConfigError(
            "Missing required environment variable(s): "
            + ", ".join(missing)
            + ". (For a local server that needs no key, set TUTORLY_API_KEY to any value.)"
        )


def require_api_key() -> None:
    if not (os.environ.get("TUTORLY_API_KEY") or os.environ.get("OPENAI_API_KEY")):
        require_env("TUTORLY_API_KEY")
