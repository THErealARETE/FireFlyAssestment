"""Cloud to IaC resources analyzer."""

__all__ = [
    "analyze",
    "run_analyzer",
    "STATE_MISSING",
    "STATE_MATCH",
    "STATE_MODIFIED",
    "KEY_CHANGELOG",
    "KEY_CLOUD_VALUE",
    "KEY_IAC_RESOURCE",
    "KEY_IAC_VALUE",
    "KEY_KEYNAME",
    "KEY_STATE",
]


def __getattr__(name: str):
    if name in __all__:
        from . import analyzer
        return getattr(analyzer, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
