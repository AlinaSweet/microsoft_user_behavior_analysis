"""Provide reusable user-behavior analysis and checkout-based reproduction."""

from pathlib import Path

from user_behavior_analysis.common.constants import PROJECT_ROOT
from user_behavior_analysis.common.local_cache import configure_sqlite_cache

if (PROJECT_ROOT / "configs/feature_system.json").is_file() and (
    PROJECT_ROOT / "src/user_behavior_analysis/__init__.py"
).resolve() == Path(__file__).resolve():
    configure_sqlite_cache()
