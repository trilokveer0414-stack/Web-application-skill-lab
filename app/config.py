"""Environment-based configuration loader with zero external dependencies."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Dict


ROOT_DIR = Path(__file__).resolve().parent.parent


def _parse_env_file(env_path: Path) -> Dict[str, str]:
    values: Dict[str, str] = {}
    if not env_path.is_file():
        return values
    try:
        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip()
            if (val.startswith('"') and val.endswith('"')) or (
                val.startswith("'") and val.endswith("'")
            ):
                val = val[1:-1]
            if key:
                values[key] = val
    except OSError:
        return values
    return values


def _to_bool(value: str, default: bool = False) -> bool:
    if not value:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _to_int(value: str, default: int, minimum: int, maximum: int) -> int:
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        return default
    return max(minimum, min(maximum, parsed))


@dataclass(frozen=True)
class AppConfig:
    app_name: str
    host: str
    port: int
    debug: bool
    default_top_n: int
    max_top_n: int
    max_input_chars: int
    max_questions: int
    ai_api_url: str
    ai_api_key: str
    ai_model: str

    @property
    def ai_enabled(self) -> bool:
        return bool(self.ai_api_url and self.ai_api_key and self.ai_model)

    def public_dict(self) -> Dict[str, object]:
        return {
            "appName": self.app_name,
            "defaultTopN": self.default_top_n,
            "maxTopN": self.max_top_n,
            "maxInputChars": self.max_input_chars,
            "maxQuestions": self.max_questions,
            "aiEnabled": self.ai_enabled,
        }


def load_config(root_dir: Path = ROOT_DIR) -> AppConfig:
    file_vars: Dict[str, str] = {}
    file_vars.update(_parse_env_file(root_dir / ".env"))
    file_vars.update(_parse_env_file(root_dir / ".env.local"))

    def get(key: str, default: str = "") -> str:
        if key in os.environ:
            return os.environ[key]
        return file_vars.get(key, default)

    max_top_n = _to_int(get("MAX_TOP_N", "10"), default=10, minimum=5, maximum=20)
    default_top_n = _to_int(
        get("DEFAULT_TOP_N", "5"), default=5, minimum=1, maximum=max_top_n
    )

    return AppConfig(
        app_name=get("APP_NAME", "Previous Year Question Analyzer").strip()
        or "Previous Year Question Analyzer",
        host=get("HOST", "127.0.0.1").strip() or "127.0.0.1",
        port=_to_int(get("PORT", "8000"), default=8000, minimum=1, maximum=65535),
        debug=_to_bool(get("DEBUG", "false"), default=False),
        default_top_n=default_top_n,
        max_top_n=max_top_n,
        max_input_chars=_to_int(
            get("MAX_INPUT_CHARS", "100000"), default=100000, minimum=1000, maximum=1000000
        ),
        max_questions=_to_int(
            get("MAX_QUESTIONS", "500"), default=500, minimum=10, maximum=5000
        ),
        ai_api_url=get("AI_API_URL", "").strip(),
        ai_api_key=get("AI_API_KEY", "").strip(),
        ai_model=get("AI_MODEL", "").strip(),
    )
