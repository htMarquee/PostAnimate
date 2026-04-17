"""Configuration for PiAPI image-to-video API access.

Supports multiple models via PiAPI's unified API.
"""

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

# Luma aspect ratios
LUMA_ASPECT_RATIOS = ["16:9", "9:16", "1:1", "3:4", "4:3", "21:9"]

# Hunyuan task types for image-to-video
HUNYUAN_TASK_TYPES = ["img2video-concat", "img2video-replace"]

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


# ---------------------------------------------------------------------------
# Model registry — maps user-facing model names to PiAPI API details.
# Each entry defines how to build the image-to-video request payload.
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ModelSpec:
    """API shape for a PiAPI image-to-video model."""

    api_model: str       # "model" field in the API payload
    task_type: str       # "task_type" field in the API payload
    image_field: str     # field name for the image URL inside "input"
    image_is_array: bool = False  # True for models that take an image list


MODEL_REGISTRY: dict[str, ModelSpec] = {
    "kling":     ModelSpec("kling",             "video_generation",     "image_url"),
    "luma":      ModelSpec("luma",              "video_generation",     "start_image"),
    "hunyuan":   ModelSpec("Qubico/hunyuan",    "img2video-replace",    "image"),
    "hailuo":    ModelSpec("hailuo",            "video_generation",     "image_url"),
    "wan":       ModelSpec("Qubico/wanx",       "img2video-14b",        "image"),
    "wan2.6":    ModelSpec("Wan",               "wan26-img2video",      "image"),
    "veo3":      ModelSpec("veo3",              "veo3-video",           "image_url"),
    "veo3.1":    ModelSpec("veo3.1",            "veo3.1-video",         "image_url"),
    "skyreels":  ModelSpec("Qubico/skyreels",   "img2video",            "image"),
    "framepack": ModelSpec("Qubico/framepack",  "img2video",            "start_image"),
    "seedance":  ModelSpec("seedance",          "seedance-2-preview",   "image_urls", image_is_array=True),
}

SUPPORTED_MODELS = list(MODEL_REGISTRY.keys())


@dataclass
class Config:
    """Configuration container for PiAPI API access."""

    # General
    api_key: str = ""
    model: str = "kling"
    base_url: str = PIAPI_BASE_URL
    upload_url: str = PIAPI_UPLOAD_URL
    poll_interval: int = POLL_INTERVAL_SECONDS
    poll_timeout: int = POLL_TIMEOUT_SECONDS
    output_dir: Path = field(default_factory=lambda: Path("output"))

    # Kling-specific
    version: str = DEFAULT_VERSION
    mode: str = DEFAULT_MODE
    duration: int = DEFAULT_DURATION
    cfg_scale: float = DEFAULT_CFG_SCALE

    # Luma-specific
    luma_loop: bool = False
    luma_aspect_ratio: str = "3:4"

    # Hunyuan-specific
    hunyuan_task_type: str = "img2video-replace"
    hunyuan_aspect_ratio: str = "3:4"

    @classmethod
    def from_env(cls, env_path: str | None = None) -> "Config":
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
            model=os.getenv("PIAPI_MODEL", "kling"),
            version=os.getenv("KLING_VERSION", DEFAULT_VERSION),
            mode=os.getenv("KLING_MODE", DEFAULT_MODE),
            duration=int(os.getenv("KLING_DURATION", str(DEFAULT_DURATION))),
            cfg_scale=float(os.getenv("KLING_CFG_SCALE", str(DEFAULT_CFG_SCALE))),
        )
