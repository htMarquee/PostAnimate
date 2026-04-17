"""Command-line interface for PostAnimate."""

import argparse
import logging
import sys
from pathlib import Path

from postanimate.animator import PosterAnimator
from postanimate.client import PiAPIClient
from postanimate.config import Config, SUPPORTED_MODELS

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Model details for the "models" subcommand.
# ---------------------------------------------------------------------------

MODEL_DETAILS = {
    "kling": {
        "name": "Kling AI",
        "provider": "Kuaishou",
        "poster_rating": "Best",
        "cost": "~$0.20-$0.98",
        "duration": "5s or 10s",
        "description": (
            "The best model for animated poster generation. Kling derives the\n"
            "  output aspect ratio from the input image, so it preserves the exact\n"
            "  27:40 poster ratio without cropping. Excellent motion quality and\n"
            "  prompt adherence. Supports negative prompts to prevent text warping,\n"
            "  cfg_scale for fine-tuning, and std/pro quality modes."
        ),
        "poster_features": [
            "Preserves exact input aspect ratio (27:40 poster ratio)",
            "Negative prompt prevents text/title warping",
            "cfg_scale controls prompt adherence (lower = more subtle)",
            "std mode for iteration, pro mode for final output",
            "tail-image for pseudo-looping (use same image as start)",
            "Multiple model versions (2.5 turbo for speed, 2.6 for quality)",
        ],
        "cli_example": 'animate poster.jpg --model kling -p "subtle particles" --mode pro --duration 10',
    },
    "luma": {
        "name": "Luma Dream Machine",
        "provider": "Luma AI",
        "poster_rating": "Great",
        "cost": "~$0.30-$0.60",
        "duration": "5s or 9s",
        "description": (
            "Strong alternative to Kling with native seamless loop support.\n"
            "  When --luma-loop is enabled, the model produces inherently looping\n"
            "  video, eliminating the need for crossfade post-processing and\n"
            "  preserving 100% of the generated content."
        ),
        "poster_features": [
            "Native seamless loop (--luma-loop) — no crossfade trim needed",
            "Good motion quality, especially for atmospheric effects",
            "Multiple aspect ratios including 3:4 (close to poster ratio)",
            "End-image support for controlled transitions",
        ],
        "cli_example": 'animate poster.jpg --model luma -p "gentle particles" --luma-loop',
    },
    "hunyuan": {
        "name": "Hunyuan Video",
        "provider": "Tencent",
        "poster_rating": "Good",
        "cost": "~$0.15-$0.30",
        "duration": "~5s",
        "description": (
            "Budget-friendly option with two generation modes. The 'replace' mode\n"
            "  follows the source image closely (better for poster preservation),\n"
            "  while 'concat' allows more creative motion."
        ),
        "poster_features": [
            "img2video-replace mode preserves poster composition",
            "img2video-concat mode for more dramatic motion",
            "Lower cost per generation",
            "LoRA support for style control",
        ],
        "cli_example": 'animate poster.jpg --model hunyuan -p "atmospheric motion" --hunyuan-mode replace',
    },
    "hailuo": {
        "name": "Hailuo (MiniMax)",
        "provider": "MiniMax",
        "poster_rating": "Great",
        "cost": "~$0.20-$0.40",
        "duration": "6s or 10s",
        "description": (
            "High-quality video generation with optional 1080p output.\n"
            "  Known for natural motion and good prompt following. The v2.3\n"
            "  model produces clean, stable results well-suited for subtle\n"
            "  poster animations."
        ),
        "poster_features": [
            "1080p output resolution option (--resolution 1080 via API)",
            "Natural, stable motion — good for subtle poster effects",
            "6s default duration works well for looping",
        ],
        "cli_example": 'animate poster.jpg --model hailuo -p "gentle atmospheric effects"',
    },
    "wan": {
        "name": "Wan (WanX)",
        "provider": "Alibaba",
        "poster_rating": "Good",
        "cost": "~$0.10-$0.20",
        "duration": "~5s",
        "description": (
            "Cost-effective model with camera control and LoRA support.\n"
            "  Camera controls can add subtle zoom or pan effects to posters.\n"
            "  Good for experimentation at low cost."
        ),
        "poster_features": [
            "Camera control (zoom, pan, tilt) for cinematic poster effects",
            "LoRA support for style customization",
            "Very affordable for batch processing",
        ],
        "cli_example": 'animate poster.jpg --model wan -p "slow cinematic zoom"',
    },
    "wan2.6": {
        "name": "Wan 2.6",
        "provider": "Alibaba",
        "poster_rating": "Good",
        "cost": "~$0.15-$0.30",
        "duration": "5s, 10s, or 15s",
        "description": (
            "Latest Wan model with up to 1080p output and 15-second duration.\n"
            "  Longer durations give more content for crossfade looping."
        ),
        "poster_features": [
            "Up to 15-second duration — great for longer loops",
            "1080p resolution option",
            "Audio generation support",
            "Multiple aspect ratios including 3:4",
        ],
        "cli_example": 'animate poster.jpg --model wan2.6 -p "atmospheric effects" --duration 10',
    },
    "veo3": {
        "name": "Veo 3",
        "provider": "Google DeepMind",
        "poster_rating": "Great",
        "cost": "~$0.50-$1.00",
        "duration": "4s, 6s, or 8s",
        "description": (
            "Google's flagship video model. Excellent visual quality and\n"
            "  prompt understanding. Premium pricing but top-tier results.\n"
            "  Good for high-quality final renders of hero posters."
        ),
        "poster_features": [
            "Top-tier visual quality and detail preservation",
            "Strong prompt understanding for precise motion control",
            "720p/1080p resolution options",
            "Optional audio generation",
        ],
        "cli_example": 'animate poster.jpg --model veo3 -p "cinematic particle effects"',
    },
    "veo3.1": {
        "name": "Veo 3.1",
        "provider": "Google DeepMind",
        "poster_rating": "Great",
        "cost": "~$0.50-$1.00",
        "duration": "4s, 6s, or 8s",
        "description": (
            "Latest Veo model with tail-image and reference-image support.\n"
            "  Tail-image can be set to the same poster for improved looping.\n"
            "  Reference images help maintain visual consistency."
        ),
        "poster_features": [
            "Tail-image support — use same poster image for better loops",
            "Reference images for style/character consistency",
            "Improved motion quality over Veo 3",
        ],
        "cli_example": 'animate poster.jpg --model veo3.1 -p "subtle motion effects"',
    },
    "skyreels": {
        "name": "SkyReels",
        "provider": "Qubico",
        "poster_rating": "Decent",
        "cost": "~$0.15",
        "duration": "~5s",
        "description": (
            "Affordable model with guidance_scale control. Good for quick\n"
            "  previews and batch experimentation before committing to a\n"
            "  higher-quality model."
        ),
        "poster_features": [
            "Very low cost per generation",
            "guidance_scale parameter for prompt strength control",
            "Negative prompt support",
            "Good for rapid prototyping",
        ],
        "cli_example": 'animate poster.jpg --model skyreels -p "flowing particles"',
    },
    "framepack": {
        "name": "FramePack",
        "provider": "Qubico",
        "poster_rating": "Good",
        "cost": "~$0.03/sec",
        "duration": "10-30s",
        "description": (
            "Unique model with very long duration support (up to 30s) and\n"
            "  end-image capability. Setting end_image to the same poster\n"
            "  creates a natural return-to-start loop without post-processing.\n"
            "  Extremely cost-effective at $0.03/second."
        ),
        "poster_features": [
            "Up to 30-second generation — longest available",
            "End-image for natural poster loops (use same image)",
            "Best cost-per-second of any model",
            "30 FPS output",
        ],
        "cli_example": 'animate poster.jpg --model framepack -p "slow ambient motion" --duration 15',
    },
    "seedance": {
        "name": "Seedance 2",
        "provider": "ByteDance",
        "poster_rating": "Good",
        "cost": "~$0.30-$0.50",
        "duration": "5s, 10s, or 15s",
        "description": (
            "ByteDance's dance/motion-focused model. Supports multi-image\n"
            "  input for character/style reference. Good for posters with\n"
            "  characters where you want natural human motion."
        ),
        "poster_features": [
            "Multi-image reference support (up to 9 images)",
            "Good for character-heavy posters",
            "Up to 15-second duration",
            "Fast preview variant available",
        ],
        "cli_example": 'animate poster.jpg --model seedance -p "character motion"',
    },
}


def cmd_models(args: argparse.Namespace) -> None:
    """Show detailed information about available AI models."""
    model_filter = args.name

    if model_filter:
        model_filter = model_filter.lower()
        if model_filter not in MODEL_DETAILS:
            print(f"Unknown model: {model_filter}")
            print(f"Available models: {', '.join(SUPPORTED_MODELS)}")
            return
        models = {model_filter: MODEL_DETAILS[model_filter]}
    else:
        models = MODEL_DETAILS

    # Print summary table first (unless showing a single model)
    if not model_filter:
        print("AVAILABLE MODELS FOR POSTER ANIMATION")
        print("=" * 70)
        print()
        print(f"  {'Model':<12} {'Provider':<18} {'Poster Rating':<15} {'Cost':<16} {'Duration'}")
        print(f"  {'-----':<12} {'--------':<18} {'-------------':<15} {'----':<16} {'--------'}")
        for name in SUPPORTED_MODELS:
            d = MODEL_DETAILS.get(name, {})
            print(
                f"  {name:<12} {d.get('provider', '?'):<18} "
                f"{d.get('poster_rating', '?'):<15} "
                f"{d.get('cost', '?'):<16} {d.get('duration', '?')}"
            )
        print()
        print("Use 'models <name>' for detailed info on a specific model.")
        print()

    # Print detailed info
    for name, d in models.items():
        print(f"--- {d['name']} ({name}) ---")
        print(f"  Provider:       {d['provider']}")
        print(f"  Poster Rating:  {d['poster_rating']}")
        print(f"  Cost:           {d['cost']}")
        print(f"  Duration:       {d['duration']}")
        print()
        print(f"  {d['description']}")
        print()
        print("  Features for poster animation:")
        for feat in d['poster_features']:
            print(f"    * {feat}")
        print()
        print(f"  Example:")
        print(f"    python postanimate_cli.py {d['cli_example']}")
        print()


def setup_logging(verbose: bool = False) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )


def show_account_info(client: PiAPIClient) -> None:
    """Display PiAPI account info at the start of a run."""
    try:
        info = client.get_account_info()
        name = info.get("name", "unknown")
        plan = info.get("plan", "unknown")
        balance = info.get("equivalent_in_usd", 0)
        print(f"PiAPI account: {name} | Plan: {plan} | Balance: ${balance:.2f}")
        print()
    except Exception as e:
        logging.getLogger(__name__).warning("Could not fetch account info: %s", e)


def cmd_animate(args: argparse.Namespace) -> None:
    """Run the full animation pipeline."""
    config = Config.from_env(env_path=args.env)
    if args.model:
        config.model = args.model
    if args.output_dir:
        config.output_dir = Path(args.output_dir)

    animator = PosterAnimator(config)
    show_account_info(animator.client)

    # Build tail image URL for Kling pseudo-looping
    image_tail_url = None
    if args.tail_image and config.model == "kling":
        logger.info("Uploading tail image for pseudo-loop: %s", args.tail_image)
        image_tail_url = animator.client.upload_image(args.tail_image)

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
        image_tail_url=image_tail_url,
        luma_loop=args.luma_loop,
        aspect_ratio=args.aspect_ratio,
        hunyuan_task_type=f"img2video-{args.hunyuan_mode}" if args.hunyuan_mode else None,
    )

    print(f"\nTask ID:        {result['task_id']}")
    print(f"Prepared image: {result['prepared_image']}")
    print(f"Raw video:      {result['raw_video']}")
    print(f"Looped video:   {result['looped_video']}")


def cmd_loop(args: argparse.Namespace) -> None:
    """Apply loop post-processing to an existing video."""
    from postanimate.loop_processor import create_boomerang_loop, create_seamless_loop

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
    config = Config.from_env(env_path=args.env)
    client = PiAPIClient(config)
    show_account_info(client)

    data = client.get_task_status(args.task_id)
    status = data.get("status", "").lower()
    print(f"Task status: {status}")

    if status != "completed":
        print("Task is not completed yet.")
        return

    video_url = PiAPIClient.extract_video_url(data)
    output_path = Path(args.output) if args.output else Path(f"output/{args.task_id}.mp4")
    client.download_video(video_url, output_path)
    print(f"Downloaded: {output_path}")


def cmd_extend(args: argparse.Namespace) -> None:
    """Extend an existing video by chaining generation tasks."""
    config = Config.from_env(env_path=args.env)
    client = PiAPIClient(config)
    show_account_info(client)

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
    video_url = PiAPIClient.extract_video_url(task_data)
    output_path = Path(args.output) if args.output else Path(f"output/{current_task_id}_extended.mp4")
    client.download_video(video_url, output_path)
    print(f"\nFinal extended video: {output_path}")
    print(f"Final task ID: {current_task_id}")


def cmd_prep(args: argparse.Namespace) -> None:
    """Prepare a poster image (resize to 27:40 ratio)."""
    from postanimate.image_prep import prepare_poster_image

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
        prog="postanimate",
        description="Generate seamlessly looping animated movie posters via PiAPI. "
                     f"Supported models: {', '.join(SUPPORTED_MODELS)}",
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="Enable debug logging")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # --- models ---
    p_models = subparsers.add_parser(
        "models",
        help="Show available AI models and poster animation recommendations",
    )
    p_models.add_argument(
        "name", nargs="?", default=None,
        help="Show detailed info for a specific model",
    )
    p_models.set_defaults(func=cmd_models)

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
        "--duration", type=int, default=None,
        help="Video duration in seconds. Valid values depend on the model: "
             "Kling 5/10, Luma 5/9, Veo3 4/6/8, Wan2.6 5/10/15, Seedance 5/10/15, "
             "FramePack 10-30. Default: 5.",
    )
    p_animate.add_argument(
        "--cfg-scale", type=float, default=None,
        help="Prompt adherence 0-1 (default: 0.5)",
    )
    p_animate.add_argument("--skip-prep", action="store_true", help="Skip image preparation")
    p_animate.add_argument("--name", default=None, help="Base name for output files")
    p_animate.add_argument("-o", "--output-dir", default=None, help="Output directory")
    p_animate.add_argument("--env", default=None, help="Path to .env file")

    # Model selection
    p_animate.add_argument(
        "--model", choices=SUPPORTED_MODELS, default=None,
        help="AI model to use (default: kling). Run 'models' for details.",
    )

    # Kling-specific
    p_animate.add_argument(
        "--tail-image", default=None,
        help="(Kling) End-frame image path for pseudo-looping",
    )

    # Luma-specific
    p_animate.add_argument(
        "--luma-loop", action="store_true", default=False,
        help="(Luma) Enable native seamless loop — skips post-processing",
    )
    p_animate.add_argument(
        "--aspect-ratio", default=None,
        choices=["16:9", "9:16", "1:1", "3:4", "4:3", "21:9"],
        help="Output aspect ratio (default: 3:4)",
    )

    # Hunyuan-specific
    p_animate.add_argument(
        "--hunyuan-mode", choices=["replace", "concat"], default=None,
        help="(Hunyuan) img2video-replace (follows source closely) or "
             "img2video-concat (more creative). Default: replace",
    )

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
