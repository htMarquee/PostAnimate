"""Post-processing to create seamlessly looping videos from Kling AI output.

Kling AI does not natively produce looping video. This module applies
cross-fade blending to create a seamless loop from the generated clip.
"""

import logging
from pathlib import Path

from moviepy import (
    CompositeVideoClip,
    VideoFileClip,
    concatenate_videoclips,
    vfx,
)

logger = logging.getLogger(__name__)

# Default cross-fade duration in seconds for the loop blend
DEFAULT_CROSSFADE_SECONDS = 1.0


def create_seamless_loop(
    input_video: str | Path,
    output_video: str | Path | None = None,
    crossfade_duration: float = DEFAULT_CROSSFADE_SECONDS,
    num_loops: int = 1,
    output_fps: int | None = None,
) -> Path:
    """Create a seamlessly looping video using cross-fade blending.

    Takes the generated video and blends the end back into the beginning to
    create a smooth, continuous loop. The technique overlaps the last N seconds
    of the clip with the first N seconds using opacity cross-fade.

    Args:
        input_video: Path to the source video from Kling AI.
        output_video: Output path. If None, appends '_loop' to the input name.
        crossfade_duration: Seconds of cross-fade overlap for the loop point.
            Longer values create smoother transitions but reduce unique content.
        num_loops: Number of times to repeat the loop in the output file.
            Use 1 for a single loop-ready clip, higher for pre-looped output.
        output_fps: Output frame rate. If None, matches the source.

    Returns:
        Path to the seamlessly looping video file.
    """
    input_video = Path(input_video)
    if output_video is None:
        output_video = input_video.with_stem(f"{input_video.stem}_loop")
    output_video = Path(output_video)

    logger.info(
        "Creating seamless loop: %s (crossfade=%.1fs, loops=%d)",
        input_video.name, crossfade_duration, num_loops,
    )

    clip = VideoFileClip(str(input_video))
    fps = output_fps or clip.fps
    duration = clip.duration

    if crossfade_duration >= duration / 2:
        logger.warning(
            "Crossfade duration (%.1fs) is >= half the clip length (%.1fs). "
            "Reducing to %.1fs.",
            crossfade_duration, duration, duration / 4,
        )
        crossfade_duration = duration / 4

    # Split the clip into the main body and the crossfade tail
    body_end = duration - crossfade_duration
    body = clip.subclipped(0, body_end)
    tail = clip.subclipped(body_end, duration)
    head = clip.subclipped(0, crossfade_duration)

    # Create the blend: tail fades out while head fades in
    tail_fading = tail.with_effects([vfx.CrossFadeOut(crossfade_duration)])
    head_fading = head.with_effects([vfx.CrossFadeIn(crossfade_duration)])
    blended = CompositeVideoClip([tail_fading, head_fading])

    # Assemble: body + blended transition
    single_loop = concatenate_videoclips([body, blended], method="compose")

    # Stack multiple loops if requested
    if num_loops > 1:
        loops = [single_loop] * num_loops
        final = concatenate_videoclips(loops, method="compose")
    else:
        final = single_loop

    output_video.parent.mkdir(parents=True, exist_ok=True)
    final.write_videofile(
        str(output_video),
        fps=fps,
        codec="libx264",
        audio=False,
        preset="medium",
        logger=None,
    )

    clip.close()
    final.close()

    logger.info("Seamless loop saved: %s (%.1fs)", output_video, final.duration)
    return output_video


def create_boomerang_loop(
    input_video: str | Path,
    output_video: str | Path | None = None,
    num_loops: int = 1,
    output_fps: int | None = None,
) -> Path:
    """Create a boomerang-style loop (forward then reverse).

    A simpler alternative to cross-fade looping. Plays the clip forward
    then backward, guaranteeing the end frame matches the start frame.

    Args:
        input_video: Path to the source video.
        output_video: Output path. If None, appends '_boomerang' to input name.
        num_loops: Number of forward+reverse cycles.
        output_fps: Output frame rate. If None, matches source.

    Returns:
        Path to the boomerang loop video file.
    """
    input_video = Path(input_video)
    if output_video is None:
        output_video = input_video.with_stem(f"{input_video.stem}_boomerang")
    output_video = Path(output_video)

    logger.info("Creating boomerang loop: %s (loops=%d)", input_video.name, num_loops)

    clip = VideoFileClip(str(input_video))
    fps = output_fps or clip.fps

    reversed_clip = clip.with_effects([vfx.TimeReverse()])
    single_cycle = concatenate_videoclips([clip, reversed_clip], method="compose")

    if num_loops > 1:
        final = concatenate_videoclips([single_cycle] * num_loops, method="compose")
    else:
        final = single_cycle

    output_video.parent.mkdir(parents=True, exist_ok=True)
    final.write_videofile(
        str(output_video),
        fps=fps,
        codec="libx264",
        audio=False,
        preset="medium",
        logger=None,
    )

    clip.close()
    final.close()

    logger.info("Boomerang loop saved: %s (%.1fs)", output_video, final.duration)
    return output_video
