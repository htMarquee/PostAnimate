"""Configuration for PiAPI Kling image-to-video API access."""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv


# Standard movie poster dimensions (inches) and their aspect ratio
POSTER_WIDTH_INCHES = 27
POSTER_HEIGHT_INCHES = 40
POSTER_ASPECT_RATIO = POSTER_WIDTH_INCHES / POSTER_HEIGHT_INCHES  # ~0.675

# Kling model versions available via PiAPI
KLING_VERSIONS = ["1.5", "1.6", "2.1", "2.1-master", "2.5", "2.6"]

# PiAPI endpoints
PIAPI_BASE_URL = "https://api.piapi.ai"
PIAPI_UPLOAD_URL = "https://upload.theapi.app"

# Default generation settings
DEFAULT_VERSION = "2.6"
DEFAULT_MODE = "std"  # "std" (standard) or "pro" (professional)
DEFAULT_DURATION = 5  # 5 or 10 seconds
DEFAULT_CFG_SCALE = 0.5

# Polling settings
POLL_INTERVAL_SECONDS = 10
POLL_TIMEOUT_SECONDS = 600  # 10 minutes max wait


@dataclass
class KlingConfig:
    """Configuration container for PiAPI Kling API access."""

    api_key: str = ""
    base_url: str = PIAPI_BASE_URL
    upload_url: str = PIAPI_UPLOAD_URL
    version: str = DEFAULT_VERSION
    mode: str = DEFAULT_MODE
    duration: int = DEFAULT_DURATION
    cfg_scale: float = DEFAULT_CFG_SCALE
    poll_interval: int = POLL_INTERVAL_SECONDS
    poll_timeout: int = POLL_TIMEOUT_SECONDS
    output_dir: Path = field(default_factory=lambda: Path("output"))

    @classmethod
    def from_env(cls, env_path: str | None = None) -> "KlingConfig":
        """Load configuration from environment variables / .env file."""
        if env_path:
            load_dotenv(env_path)
        else:
            load_dotenv()

        api_key = os.getenv("PIAPI_API_KEY", "")

        if not api_key:
            raise ValueError(
                "PIAPI_API_KEY must be set. "
                "Copy .env.example to .env and fill in your API key."
            )

        return cls(
            api_key=api_key,
            version=os.getenv("KLING_VERSION", DEFAULT_VERSION),
            mode=os.getenv("KLING_MODE", DEFAULT_MODE),
            duration=int(os.getenv("KLING_DURATION", str(DEFAULT_DURATION))),
            cfg_scale=float(os.getenv("KLING_CFG_SCALE", str(DEFAULT_CFG_SCALE))),
        )
