"""Command-line interface for animated poster generation."""

import argparse
import logging
import sys
from pathlib import Path

from poster_animator.animator import PosterAnimator
from poster_animator.client import KlingClient
from poster_animator.config import KlingConfig
from poster_animator.loop_processor import create_boomerang_loop, create_seamless_loop


def setup_logging(verbose: bool = False) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )


def cmd_animate(args: argparse.Namespace) -> None:
    """Run the full animation pipeline."""
    config = KlingConfig.from_env(env_path=args.env)
    if args.output_dir:
        config.output_dir = Path(args.output_dir)

    animator = PosterAnimator(config)
    result = animator.animate(
        poster_path=args.image,
        prompt=args.prompt,
        negative_prompt=args.negative_prompt,
        loop_mode=args.loop_mode,
        crossfade_duration=args.crossfade,
        num_loops=args.num_loops,
        version=args.version,
        mode=args.mode,
        duration=args.duration,
        cfg_scale=args.cfg_scale,
        skip_image_prep=args.skip_prep,
        output_name=args.name,
    )

    print(f"\nTask ID:        {result['task_id']}")
    print(f"Prepared image: {result['prepared_image']}")
    print(f"Raw video:      {result['raw_video']}")
    print(f"Looped video:   {result['looped_video']}")


def cmd_loop(args: argparse.Namespace) -> None:
    """Apply loop post-processing to an existing video."""
    input_path = Path(args.video)
    output_path = Path(args.output) if args.output else None

    if args.loop_mode == "boomerang":
        result = create_boomerang_loop(
            input_path,
            output_video=output_path,
            num_loops=args.num_loops,
        )
    else:
        result = create_seamless_loop(
            input_path,
            output_video=output_path,
            crossfade_duration=args.crossfade,
            num_loops=args.num_loops,
        )

    print(f"Looped video: {result}")


def cmd_fetch(args: argparse.Namespace) -> None:
    """Fetch a completed task's video by task ID."""
    config = KlingConfig.from_env(env_path=args.env)
    client = KlingClient(config)

    data = client.get_task_status(args.task_id)
    status = data.get("status", "").lower()
    print(f"Task status: {status}")

    if status != "completed":
        print("Task is not completed yet.")
        return

    video_url = KlingClient.extract_video_url(data)
    output_path = Path(args.output) if args.output else Path(f"output/{args.task_id}.mp4")
    client.download_video(video_url, output_path)
    print(f"Downloaded: {output_path}")


def cmd_extend(args: argparse.Namespace) -> None:
    """Extend an existing video by chaining generation tasks."""
    config = KlingConfig.from_env(env_path=args.env)
    client = KlingClient(config)

    current_task_id = args.task_id
    for i in range(args.times):
        print(f"\nExtension {i + 1}/{args.times} (from task {current_task_id})")
        new_task_id = client.submit_extend_video(
            origin_task_id=current_task_id,
            prompt=args.prompt,
        )
        task_data = client.wait_for_completion(new_task_id)
        current_task_id = new_task_id
        print(f"  Completed: task_id={new_task_id}")

    # Download the final extended video
    video_url = KlingClient.extract_video_url(task_data)
    output_path = Path(args.output) if args.output else Path(f"output/{current_task_id}_extended.mp4")
    client.download_video(video_url, output_path)
    print(f"\nFinal extended video: {output_path}")
    print(f"Final task ID: {current_task_id}")


def cmd_prep(args: argparse.Namespace) -> None:
    """Prepare a poster image (resize to 27:40 ratio)."""
    from poster_animator.image_prep import prepare_poster_image

    output_path = Path(args.output) if args.output else None
    result = prepare_poster_image(
        args.image,
        output_path=output_path,
        long_side=args.resolution,
        fit_mode=args.fit,
    )
    print(f"Prepared image: {result}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="poster-animator",
        description="Generate seamlessly looping animated movie posters using Kling AI.",
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="Enable debug logging")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # --- animate ---
    p_animate = subparsers.add_parser(
        "animate",
        help="Full pipeline: prepare image, generate video, create loop",
    )
    p_animate.add_argument("image", help="Path to the poster image file")
    p_animate.add_argument(
        "-p", "--prompt", default="",
        help="Motion description (e.g., 'subtle particle effects and gentle lighting')",
    )
    p_animate.add_argument(
        "-n", "--negative-prompt",
        default="blurry, distorted, low quality, jittery",
        help="Elements to avoid in the generation",
    )
    p_animate.add_argument(
        "--loop-mode", choices=["crossfade", "boomerang", "none"],
        default="crossfade", help="Loop method (default: crossfade)",
    )
    p_animate.add_argument(
        "--crossfade", type=float, default=1.0,
        help="Cross-fade duration in seconds (default: 1.0)",
    )
    p_animate.add_argument(
        "--num-loops", type=int, default=1,
        help="Number of loop repetitions in output (default: 1)",
    )
    p_animate.add_argument(
        "--version", default=None,
        choices=["1.5", "1.6", "2.1", "2.1-master", "2.5", "2.6"],
        help="Kling model version (default: 2.6)",
    )
    p_animate.add_argument(
        "--mode", choices=["std", "pro"], default=None,
        help="Quality mode (default: std)",
    )
    p_animate.add_argument(
        "--duration", type=int, choices=[5, 10], default=None,
        help="Video duration in seconds (default: 5)",
    )
    p_animate.add_argument(
        "--cfg-scale", type=float, default=None,
        help="Prompt adherence 0-1 (default: 0.5)",
    )
    p_animate.add_argument("--skip-prep", action="store_true", help="Skip image preparation")
    p_animate.add_argument("--name", default=None, help="Base name for output files")
    p_animate.add_argument("-o", "--output-dir", default=None, help="Output directory")
    p_animate.add_argument("--env", default=None, help="Path to .env file")
    p_animate.set_defaults(func=cmd_animate)

    # --- loop ---
    p_loop = subparsers.add_parser(
        "loop",
        help="Apply loop post-processing to an existing video",
    )
    p_loop.add_argument("video", help="Path to the input video file")
    p_loop.add_argument(
        "--loop-mode", choices=["crossfade", "boomerang"],
        default="crossfade", help="Loop method (default: crossfade)",
    )
    p_loop.add_argument(
        "--crossfade", type=float, default=1.0,
        help="Cross-fade duration in seconds (default: 1.0)",
    )
    p_loop.add_argument("--num-loops", type=int, default=1, help="Loop repetitions")
    p_loop.add_argument("-o", "--output", default=None, help="Output file path")
    p_loop.set_defaults(func=cmd_loop)

    # --- prep ---
    p_prep = subparsers.add_parser(
        "prep",
        help="Prepare a poster image (resize to 27:40 movie poster ratio)",
    )
    p_prep.add_argument("image", help="Path to the poster image file")
    p_prep.add_argument("-o", "--output", default=None, help="Output file path")
    p_prep.add_argument(
        "--resolution", type=int, default=1920,
        help="Target long-side resolution in pixels (default: 1920)",
    )
    p_prep.add_argument(
        "--fit", choices=["contain", "cover", "stretch"],
        default="contain", help="Fit mode for non-poster-ratio images (default: contain)",
    )
    p_prep.set_defaults(func=cmd_prep)

    # --- fetch ---
    p_fetch = subparsers.add_parser(
        "fetch",
        help="Download a completed video by task ID",
    )
    p_fetch.add_argument("task_id", help="The PiAPI task ID")
    p_fetch.add_argument("-o", "--output", default=None, help="Output file path")
    p_fetch.add_argument("--env", default=None, help="Path to .env file")
    p_fetch.set_defaults(func=cmd_fetch)

    # --- extend ---
    p_extend = subparsers.add_parser(
        "extend",
        help="Extend a completed video (chain additional generation)",
    )
    p_extend.add_argument("task_id", help="Task ID of the completed video to extend")
    p_extend.add_argument(
        "--times", type=int, default=1,
        help="Number of extensions to chain (each adds ~5s) (default: 1)",
    )
    p_extend.add_argument(
        "-p", "--prompt", default="",
        help="Motion description for the extended portion",
    )
    p_extend.add_argument(
        "-n", "--negative-prompt",
        default="blurry, distorted, low quality, jittery",
        help="Elements to avoid",
    )
    p_extend.add_argument("--mode", choices=["std", "pro"], default=None)
    p_extend.add_argument(
        "--version", default=None,
        choices=["1.5", "1.6", "2.1", "2.1-master", "2.5", "2.6"],
    )
    p_extend.add_argument("-o", "--output", default=None, help="Output file path")
    p_extend.add_argument("--env", default=None, help="Path to .env file")
    p_extend.set_defaults(func=cmd_extend)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    setup_logging(args.verbose)

    try:
        args.func(args)
    except KeyboardInterrupt:
        print("\nInterrupted.")
        sys.exit(1)
    except Exception as e:
        logging.getLogger(__name__).error("%s", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
