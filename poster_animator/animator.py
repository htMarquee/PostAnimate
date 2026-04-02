"""High-level orchestrator for animated poster generation.

Ties together image preparation, PiAPI Kling generation, and loop
post-processing into a single pipeline.
"""

import logging
from pathlib import Path

from poster_animator.client import KlingClient
from poster_animator.config import KlingConfig
from poster_animator.image_prep import prepare_poster_image
from poster_animator.loop_processor import (
    create_boomerang_loop,
    create_seamless_loop,
)

logger = logging.getLogger(__name__)


class PosterAnimator:
    """End-to-end pipeline for generating looping animated movie posters.

    Usage:
        config = KlingConfig.from_env()
        animator = PosterAnimator(config)
        result = animator.animate("poster.jpg", prompt="subtle particle effects")
    """

    def __init__(self, config: KlingConfig):
        self.config = config
        self.client = KlingClient(config)

    def animate(
        self,
        poster_path: str | Path,
        prompt: str = "",
        negative_prompt: str = "blurry, distorted, low quality, jittery",
        loop_mode: str = "crossfade",
        crossfade_duration: float = 1.0,
        num_loops: int = 1,
        version: str | None = None,
        mode: str | None = None,
        duration: int | None = None,
        cfg_scale: float | None = None,
        skip_image_prep: bool = False,
        output_name: str | None = None,
    ) -> dict:
        """Generate a looping animated poster from a still image.

        Pipeline:
          1. Prepare the poster image (resize to 27:40 ratio at proper resolution)
          2. Upload image to PiAPI ephemeral storage
          3. Submit to Kling AI image-to-video via PiAPI
          4. Poll until generation completes
          5. Download the raw video
          6. Apply loop post-processing

        Args:
            poster_path: Path to the poster image file.
            prompt: Motion description (e.g., "subtle floating particles and
                gentle light flickers").
            negative_prompt: Elements to avoid in generation.
            loop_mode: Looping method - "crossfade", "boomerang", or "none".
            crossfade_duration: Seconds of blend for crossfade loops.
            num_loops: Number of loop repetitions in the output file.
            version: Override the configured Kling model version.
            mode: Override quality mode ("std" or "pro").
            duration: Override video duration (5 or 10 seconds).
            cfg_scale: Override prompt adherence (0-1).
            skip_image_prep: If True, skip resizing (use when image is already
                at the correct 27:40 ratio and resolution).
            output_name: Base name for output files. Defaults to the input
                filename stem.

        Returns:
            Dict with paths to all generated files:
                - "prepared_image": Path to the prepared poster image
                - "raw_video": Path to the raw Kling AI output
                - "looped_video": Path to the final looping video
                - "task_id": The Kling AI task ID
        """
        poster_path = Path(poster_path)
        output_dir = self.config.output_dir
        output_dir.mkdir(parents=True, exist_ok=True)
        base_name = output_name or poster_path.stem

        result = {"task_id": "", "prepared_image": None, "raw_video": None, "looped_video": None}

        # Step 1: Prepare the poster image
        if skip_image_prep:
            prepared_path = poster_path
            logger.info("Skipping image prep, using original: %s", poster_path)
        else:
            prepared_path = prepare_poster_image(
                poster_path,
                output_path=output_dir / f"{base_name}_prepared.jpg",
            )
        result["prepared_image"] = prepared_path

        # Step 2: Upload image to get a public URL
        image_url = self.client.upload_image(prepared_path)

        # Step 3: Submit to Kling AI via PiAPI
        task_id = self.client.submit_image_to_video(
            image_url=image_url,
            prompt=prompt,
            negative_prompt=negative_prompt,
            version=version,
            mode=mode,
            duration=duration,
            cfg_scale=cfg_scale,
        )
        result["task_id"] = task_id

        # Step 4: Wait for completion
        task_data = self.client.wait_for_completion(task_id)

        # Step 5: Download the raw video
        video_url = KlingClient.extract_video_url(task_data)
        raw_video_path = output_dir / f"{base_name}_raw.mp4"
        self.client.download_video(video_url, raw_video_path)
        result["raw_video"] = raw_video_path

        # Step 6: Create the seamless loop
        if loop_mode == "none":
            result["looped_video"] = raw_video_path
            logger.info("Loop mode 'none' — skipping post-processing")
        elif loop_mode == "boomerang":
            looped_path = output_dir / f"{base_name}_loop.mp4"
            create_boomerang_loop(
                raw_video_path,
                output_video=looped_path,
                num_loops=num_loops,
            )
            result["looped_video"] = looped_path
        else:  # crossfade (default)
            looped_path = output_dir / f"{base_name}_loop.mp4"
            create_seamless_loop(
                raw_video_path,
                output_video=looped_path,
                crossfade_duration=crossfade_duration,
                num_loops=num_loops,
            )
            result["looped_video"] = looped_path

        logger.info("Animation complete for '%s'", base_name)
        return result
