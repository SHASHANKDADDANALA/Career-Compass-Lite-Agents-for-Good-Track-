from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Dict, Optional

# Base directory is the project root (one level above src/)
BASE_DIR = Path(__file__).resolve().parent.parent
SESSIONS_DIR = BASE_DIR / "data" / "sessions"
SESSIONS_DIR.mkdir(parents=True, exist_ok=True)


@dataclass
class SessionState:
    """
    Simple session and memory holder for a single user.

    This is intentionally small and easy to understand, to demonstrate:
    - state for a user_id
    - how agents can write to and read from shared state
    - persistence via a JSON file
    """
    user_id: str
    profile: Optional[Dict[str, Any]] = None
    job_description: Optional[str] = None
    learning_path: Optional[Dict[str, Any]] = None
    resume_outline: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert the dataclass to a plain dictionary."""
        return asdict(self)

    def save(self) -> None:
        """
        Persist the session state to disk as JSON.

        File path: data/sessions/{user_id}.json
        """
        SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
        path = SESSIONS_DIR / f"{self.user_id}.json"
        with path.open("w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SessionState":
        """
        Recreate a SessionState from a dictionary loaded from JSON.
        """
        return cls(
            user_id=data.get("user_id", ""),
            profile=data.get("profile"),
            job_description=data.get("job_description"),
            learning_path=data.get("learning_path"),
            resume_outline=data.get("resume_outline"),
        )


def load_session(user_id: str) -> SessionState:
    """
    Load an existing session from disk if it exists.

    If no file is found, return a new (empty) SessionState for this user_id.
    """
    path = SESSIONS_DIR / f"{user_id}.json"
    if path.exists():
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        return SessionState.from_dict(data)

    # No previous session: return a fresh one
    return SessionState(user_id=user_id)
