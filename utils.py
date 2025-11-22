import datetime
from typing import Any


def log(message: str, level: str = "INFO") -> None:
    """
    Very small logger used throughout the app.

    Example:
        log("Loading session", level="DEBUG")
    """
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] [{level}] {message}")


def pretty_print_dict(title: str, data: Any) -> None:
    """
    Helper to print a title and a nested dict / list in a readable way.
    """
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)
    _pretty_print(data)
    print("=" * 60 + "\n")


def _pretty_print(data: Any, indent: int = 0) -> None:
    spacer = "  " * indent
    if isinstance(data, dict):
        for key, value in data.items():
            print(f"{spacer}- {key}:")
            _pretty_print(value, indent + 1)
    elif isinstance(data, list):
        for idx, item in enumerate(data, start=1):
            print(f"{spacer}- [{idx}]")
            _pretty_print(item, indent + 1)
    else:
        print(f"{spacer}{data}")
