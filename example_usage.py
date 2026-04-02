#!/usr/bin/env python3
"""Example: programmatic usage of the poster animator library.

This script demonstrates how to use the poster_animator package as a library
in your own project, rather than through the CLI.
"""

from pathlib import Path

from poster_animator.animator import PosterAnimator
from poster_animator.config import KlingConfig
from poster_animator.image_prep import prepare_poster_image
from poster_animator.loop_processor import create_seamless_loop


def example_full_pipeline():
    """Run the full pipeline: prep -> upload -> generate -> loop."""
    config = KlingConfig.from_env()
    config.output_dir = Path("output")

    animator = PosterAnimator(config)
    result = animator.animate(
        poster_path="input/my_poster.jpg",
        prompt="subtle ambient particle effects, gentle light flickers, cinematic atmosphere",
        negative_prompt="blurry, distorted, low quality, jittery, text changes",
        loop_mode="crossfade",
        crossfade_duration=1.0,
        mode="pro",        # higher quality
        duration=5,         # 5-second clip
    )

    print(f"Task ID:      {result['task_id']}")
    print(f"Raw video:    {result['raw_video']}")
    print(f"Looped video: {result['looped_video']}")


def example_image_prep_only():
    """Prepare a poster image without generating video."""
    prepared = prepare_poster_image(
        "input/my_poster.png",
        output_path="output/my_poster_27x40.jpg",
        long_side=1920,
        fit_mode="cover",  # crop to fill the 27:40 ratio
    )
    print(f"Prepared image: {prepared}")


def example_loop_existing_video():
    """Apply seamless looping to a video you already have."""
    looped = create_seamless_loop(
        "output/existing_animation.mp4",
        output_video="output/existing_animation_loop.mp4",
        crossfade_duration=1.5,
        num_loops=3,  # 3 repetitions in the output file
    )
    print(f"Looped video: {looped}")


def example_batch_processing():
    """Animate multiple posters in sequence."""
    config = KlingConfig.from_env()
    config.output_dir = Path("output/batch")
    animator = PosterAnimator(config)

    posters = [
        ("input/action_movie.jpg", "dynamic energy waves, flickering flames"),
        ("input/horror_film.jpg", "creeping fog, subtle shadow movement"),
        ("input/romance.jpg", "floating petals, soft bokeh light shifts"),
    ]

    results = []
    for poster_path, prompt in posters:
        try:
            result = animator.animate(
                poster_path=poster_path,
                prompt=prompt,
                output_name=Path(poster_path).stem,
            )
            results.append(result)
            print(f"Done: {poster_path} -> {result['looped_video']}")
        except Exception as e:
            print(f"Failed: {poster_path} - {e}")

    return results


if __name__ == "__main__":
    # Uncomment the example you want to run:
    example_full_pipeline()
    # example_image_prep_only()
    # example_loop_existing_video()
    # example_batch_processing()
