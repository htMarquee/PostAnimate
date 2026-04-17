# Library Usage

The CLI is a thin wrapper around the `postanimate` package. Use the library directly when you want to embed generation into another pipeline.

## Contents

- [Full pipeline](#full-pipeline)
- [Individual components](#individual-components)
- [Batch processing](#batch-processing)

## Full pipeline

```python
from postanimate.animator import PosterAnimator
from postanimate.config import Config

config = Config.from_env()
config.model = "kling"                         # or any supported model
animator = PosterAnimator(config)

result = animator.animate(
    poster_path="input/poster.jpg",
    prompt="subtle ambient particle effects",
    negative_prompt="blurry, distorted, low quality",
    loop_mode="crossfade",                     # crossfade | boomerang | none
    crossfade_duration=1.0,
    num_loops=1,
    mode="pro",                                # Kling: std | pro
    duration=10,                               # model-dependent
    cfg_scale=0.4,                             # Kling only
)

print(result["task_id"])
print(result["prepared_image"])
print(result["raw_video"])
print(result["looped_video"])
```

## Individual components

```python
# --- 1. Just the API client ---
from postanimate.client import PiAPIClient
from postanimate.config import Config

config = Config(api_key="sk-...")
client = PiAPIClient(config)

url = client.upload_image("poster.jpg")
task_id = client.submit_image_to_video(
    image_url=url,
    prompt="gentle drifting fog",
    mode="pro",
    duration=10,
)
data = client.wait_for_completion(task_id)
client.download_video(PiAPIClient.extract_video_url(data), "out.mp4")

# --- 2. Generic model dispatch (any model in the registry) ---
task_id = client.submit_generic_image_to_video(
    model_name="hailuo",
    image_url=url,
    prompt="gentle atmospheric effects",
    duration=6,
)

# --- 3. Just the seamless-loop post-processor ---
from postanimate.loop_processor import create_seamless_loop, create_boomerang_loop

create_seamless_loop("input.mp4", "out_loop.mp4", crossfade_duration=1.5)
create_boomerang_loop("input.mp4", "out_boomerang.mp4", num_loops=2)

# --- 4. Just the image-prep utility ---
from postanimate.image_prep import prepare_poster_image

prepare_poster_image(
    "poster.png",
    "poster_27x40.jpg",
    long_side=1920,
    fit_mode="cover",      # contain | cover | stretch
)
```

## Batch processing

```python
from pathlib import Path
from postanimate.animator import PosterAnimator
from postanimate.config import Config

config = Config.from_env()
config.output_dir = Path("output/batch")
animator = PosterAnimator(config)

posters = [
    ("input/action.jpg",  "flickering flames, embers floating"),
    ("input/horror.jpg",  "creeping fog, shifting shadows"),
    ("input/romance.jpg", "floating petals, soft bokeh"),
]

for poster_path, prompt in posters:
    try:
        result = animator.animate(
            poster_path=poster_path,
            prompt=prompt,
            output_name=Path(poster_path).stem,
        )
        print(f"OK  {poster_path} -> {result['looped_video']}")
    except Exception as e:
        print(f"FAIL {poster_path}: {e}")
```

See [`example_usage.py`](../example_usage.py) at the project root for a runnable version of these snippets.

---

[← back to README](../README.md) &bull; [CLI reference](cli.md) &bull; [Internals](internals.md)
