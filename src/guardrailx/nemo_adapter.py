"""Optional NVIDIA NeMo Guardrails adapter; imports NeMo lazily."""
from pathlib import Path
from typing import Any


def load_nemo_rails(config_dir: str | Path) -> Any:
    """Load configured NeMo rails; requires the optional extra and provider credentials."""
    try:
        from nemoguardrails import LLMRails, RailsConfig
    except ImportError as exc:
        raise RuntimeError("Install GuardrailX with pip install -e '.[nemo]'.") from exc
    return LLMRails(RailsConfig.from_path(str(config_dir)))
