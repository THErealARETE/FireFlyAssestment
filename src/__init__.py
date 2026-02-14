"""Cloud to IaC resources analyzer."""

__all__ = ["analyze", "run_analyzer"]


def __getattr__(name: str):
    # Lazy import so `python -m src.analyzer` does not load the module twice
    if name in ("analyze", "run_analyzer"):
        from .analyzer import analyze, run_analyzer
        return analyze if name == "analyze" else run_analyzer
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
