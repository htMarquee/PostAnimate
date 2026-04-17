# Internals

How PostAnimate works under the hood — pipeline walkthrough, loop modes, project layout, and how to wire up a new model when PiAPI adds one.

## Contents

- [How it works](#how-it-works)
- [Loop modes](#loop-modes)
- [Project structure](#project-structure)
- [Adding new models](#adding-new-models)

## How it works

1. **Image prep** — Resize (and letterbox / crop / stretch) the poster to 1296 × 1920 at the 27:40 ratio.
2. **Upload** — Push the image to PiAPI's ephemeral storage (24 h TTL) to get a public URL.
3. **Submit** — Build the model-specific request payload and submit a generation task to PiAPI.
4. **Poll** — Check task status every 10 s (configurable) until `completed` or timeout (10 min default).
5. **Download** — Fetch the raw video.
6. **Loop** — Apply crossfade blend or boomerang reverse via FFmpeg (`moviepy`) for seamless playback. Skipped when the model produced a native loop.

## Loop modes

| Mode | How it works | Best for |
|---|---|---|
| `crossfade` | Overlaps the last N seconds with the first N seconds using an opacity blend. Produces a soft loop point at the cost of trimming ~N seconds of unique content. | Particles, rain, fire, smoke, fog, atmospheric effects. |
| `boomerang` | Plays forward, then in reverse. The end frame is guaranteed to match the start frame, so the loop is mathematically perfect. | Camera pushes/zooms, slow pans, otherwise "one-way" motion. Avoid for animations with clear directionality (e.g. falling rain reversing looks weird). |
| `none` | Skips post-processing entirely. The raw AI output is returned. | When you want to hand-edit the clip yourself, or when using `--luma-loop`. |

## Project structure

```
animated_poster_generation/
├── postanimate_cli.py            # CLI entry point
├── example_usage.py              # Library usage examples
├── requirements.txt
├── .env.example
├── docs/                         # README demo assets + this documentation
├── input/                        # Put source posters here
├── output/                       # Generated files land here (gitignored)
└── postanimate/                  # Core package
    ├── __init__.py
    ├── config.py                 # Config, MODEL_REGISTRY, constants
    ├── client.py                 # PiAPI HTTP client
    ├── animator.py               # High-level pipeline orchestrator
    ├── cli.py                    # argparse subcommands
    ├── image_prep.py             # Poster resize / pad / crop
    └── loop_processor.py         # Crossfade + boomerang post-processing
```

## Adding new models

When PiAPI adds a new image-to-video model, wiring it up is a single line in `postanimate/config.py`:

```python
MODEL_REGISTRY["newmodel"] = ModelSpec(
    api_model="api-model-string",         # "model" field in the API payload
    task_type="task_type_string",         # "task_type" field in the payload
    image_field="image_url",              # field name for the image inside "input"
    image_is_array=False,                 # True for models that take a list of images
)
```

The generic submission path (`PiAPIClient.submit_generic_image_to_video`) handles the rest — the new model is immediately available via `--model newmodel`. If you want it in the `models` subcommand's deep-dive output, add a matching entry to `MODEL_DETAILS` in `postanimate/cli.py`.

---

[← back to README](../README.md) &bull; [CLI reference](cli.md) &bull; [Library usage](library.md)
