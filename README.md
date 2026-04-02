# Animated Poster Generation

Generate seamlessly looping animated movie posters using Kling AI image-to-video via [PiAPI](https://piapi.ai/kling-api).

Handles the full pipeline: image preparation at the correct 27x40 inch movie poster aspect ratio, image upload, AI video generation via Kling, and post-processing for seamless looping.

## How It Works

The Kling AI image-to-video API derives the **output video aspect ratio from the input image**. This means we can produce video at the exact 27:40 movie poster ratio (~2:3) by feeding in a properly sized poster image — no need to conform to standard video ratios like 16:9 or 9:16.

Since Kling AI does not natively produce looping video, the pipeline applies post-processing to create seamless loops via either cross-fade blending or boomerang (forward-reverse) playback.

## Project Structure

```
animated_poster_generation/
├── animate_poster.py          # CLI entry point
├── example_usage.py           # Programmatic usage examples
├── requirements.txt           # Python dependencies
├── .env.example               # API key template
├── .gitignore
├── input/                     # Place poster images here
├── output/                    # Generated videos land here
└── poster_animator/           # Core library package
    ├── __init__.py
    ├── config.py              # Configuration and constants
    ├── client.py              # PiAPI client (upload, submit, poll, download)
    ├── image_prep.py          # Poster image resizing/padding
    ├── loop_processor.py      # Seamless loop post-processing
    ├── animator.py            # High-level orchestrator
    └── cli.py                 # Command-line interface
```

## Setup

### 1. Install Dependencies

```bash
cd animated_poster_generation
pip install -r requirements.txt
```

Requires Python 3.10+ and FFmpeg (used by moviepy for video encoding):

```bash
# Windows (winget)
winget install FFmpeg

# Windows (choco)
choco install ffmpeg

# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt install ffmpeg
```

### 2. Configure API Key

Sign up at [PiAPI](https://piapi.ai) and get your API key. You need at least the **Creator plan** for image upload support.

```bash
cp .env.example .env
# Edit .env with your API key
```

```
PIAPI_API_KEY=your_api_key_here
```

Optional environment variables:

| Variable | Default | Description |
|---|---|---|
| `KLING_VERSION` | `2.6` | Model version (`1.5`, `1.6`, `2.1`, `2.1-master`, `2.5`, `2.6`) |
| `KLING_MODE` | `std` | Quality mode (`std` or `pro`) |
| `KLING_DURATION` | `5` | Video duration in seconds (`5` or `10`) |
| `KLING_CFG_SCALE` | `0.5` | Prompt adherence strength (`0` to `1`) |

## CLI Usage

The CLI has five subcommands: `animate`, `loop`, `prep`, `fetch`, and `extend`.

### Full Pipeline (`animate`)

Generate a looping animated poster from a still image:

```bash
# Basic usage
python animate_poster.py animate input/my_poster.jpg

# With motion prompt and options
python animate_poster.py animate input/my_poster.jpg \
    -p "subtle floating particles, gentle light flickers, cinematic atmosphere" \
    --mode pro \
    --duration 10 \
    --loop-mode crossfade \
    --crossfade 1.5

# Boomerang loop (forward-reverse playback)
python animate_poster.py animate input/my_poster.jpg \
    -p "slow dramatic zoom" \
    --loop-mode boomerang

# Skip image prep (if your image is already 27:40 ratio)
python animate_poster.py animate input/already_correct.jpg --skip-prep

# Custom output location and name
python animate_poster.py animate input/my_poster.jpg \
    -o output/campaign_01 \
    --name hero_poster
```

### Loop Post-Processing Only (`loop`)

Apply looping to a video you already have (e.g., from a previous generation):

```bash
# Crossfade loop
python animate_poster.py loop output/my_poster_raw.mp4

# Boomerang with 3 repetitions baked into the file
python animate_poster.py loop output/my_poster_raw.mp4 \
    --loop-mode boomerang \
    --num-loops 3 \
    -o output/final_looped.mp4
```

### Image Preparation Only (`prep`)

Resize a poster image to the correct 27:40 aspect ratio:

```bash
# Default: contain mode (letterbox with black bars if needed)
python animate_poster.py prep input/my_poster.jpg

# Cover mode (crop to fill the ratio)
python animate_poster.py prep input/my_poster.jpg --fit cover

# Custom resolution
python animate_poster.py prep input/my_poster.jpg --resolution 1080
```

### Fetch a Completed Video (`fetch`)

Download a video from a previously completed task by its ID:

```bash
python animate_poster.py fetch <task_id> -o output/my_video.mp4
```

Useful if a previous run timed out or was interrupted after the generation completed on the server side.

### Extend a Video (`extend`)

Chain additional generation onto an existing completed video:

```bash
# Extend once
python animate_poster.py extend <task_id> -p "continued motion description"

# Chain multiple extensions
python animate_poster.py extend <task_id> --times 3 -p "continued motion"
```

**Note:** The extend feature uses PiAPI's unified task API. In testing, this returned `500: failed to do kling preprocess request` errors consistently. This appears to be a PiAPI/Kling-side issue. The command is included for when the issue is resolved. In the meantime, use `--duration 10` during `animate` and/or `--num-loops` during `loop` to create longer content.

## Library Usage

Import the package directly for integration into other projects:

```python
from poster_animator.animator import PosterAnimator
from poster_animator.config import KlingConfig

config = KlingConfig.from_env()
animator = PosterAnimator(config)

result = animator.animate(
    poster_path="input/my_poster.jpg",
    prompt="subtle ambient particle effects",
    loop_mode="crossfade",
    crossfade_duration=1.0,
    mode="pro",
    duration=10,
)

print(result["looped_video"])  # Path to the final seamless loop
```

See `example_usage.py` for more patterns including batch processing.

## Loop Modes

| Mode | Description | Best For |
|---|---|---|
| `crossfade` | Blends the end of the clip back into the beginning using opacity cross-fade. Produces a true seamless loop. | Ambient effects, particles, lighting. Most poster animations. |
| `boomerang` | Plays forward then in reverse. Guarantees the last frame matches the first. | Camera movements, zoom effects, or when crossfade artifacts are visible. |
| `none` | No post-processing. Outputs the raw Kling AI video as-is. | When you want to handle looping yourself or don't need it. |

## Prompt Guide for Poster Animation

Good prompts describe **the motion you want**, matched to what's visible in the poster. Don't describe the poster content — describe what should *move*.

### Prompt by Genre

| Genre | Example Prompt |
|---|---|
| Action/Explosions | `"flames flickering, smoke slowly rising, debris floating, energy pulses glowing"` |
| Sci-fi/Space | `"stars twinkling, nebula slowly swirling, light reflections on helmet, energy beam pulsing"` |
| Horror/Dark | `"creeping fog, shadows shifting slowly, candlelight flickering"` |
| Rain/Storm | `"heavy rain falling, ocean waves crashing, stormy clouds drifting, lightning flash"` |
| Snow/Ice | `"snow and ice particles drifting in wind, blowing frost, icy reflections"` |
| Jungle/Nature | `"jungle foliage swaying gently, birds flying in distant sky, mist drifting"` |
| Urban/Neon | `"flying cars moving through the city, neon lights flickering, light streaks from vehicles"` |
| Fire/Lava | `"flames flickering and dancing, embers floating upward, firelight on surfaces"` |
| Minimal/Logo | `"subtle glow pulsing, silhouette elements swaying gently in breeze"` |
| Character Portrait | `"subtle breathing motion, hair moving slightly, flickering light on face"` |

### Tested Prompts from Production Runs

These prompts were used successfully on real movie posters:

| Poster | Prompt | Result |
|---|---|---|
| Star Wars: Phantom Menace | `"shadow slowly shifting on the wall, desert dust particles floating in sunlight, fabric gently rippling in warm breeze"` | Good subtle motion |
| Back to the Future | `"flickering fire trails dancing on the road, bright light rays pulsing from the open car door, subtle stars twinkling in the night sky, gentle clothes and hair movement from the wind"` | Fire trails animate well |
| Pacific Rim | `"heavy rain falling, ocean waves crashing and splashing, glowing lights flickering on the mech, helicopters hovering with spinning rotors, stormy clouds drifting"` | Rain and waves loop naturally |
| Predator | `"jungle foliage swaying gently, birds flying in distant sky, subtle shimmer on armor cloaking effect"` | Foliage gives good ambient motion |
| Interstellar | `"snow and ice particles drifting in wind, spacesuit visor reflecting light, icy mountains with blowing frost"` | Particle effects loop well |
| The Fifth Element | `"flying cars moving through the city, neon lights flickering and glowing, light streaks from vehicle trails"` | Neon city comes alive |
| Stargate (minimal) | `"beam of light pulsing and shifting colors, subtle energy ripple through the ring, gentle glow on pyramid"` | Works well on simple/graphic posters |
| Stargate (classic) | `"swirling energy vortex inside the stargate ring, stars twinkling, light rays pulsing from above, flames flickering near pyramid"` | Vortex effect is strong |
| Kill Bill Vol. 1 | `"gentle snow falling, subtle blood splatter dripping, hair and clothes shifting in light breeze"` | Snow provides natural loop motion |
| Jurassic Park | `"subtle red glow pulsing behind the logo, silhouette trees swaying gently in breeze"` | Logo posters animate surprisingly well |
| Avatar: Fire and Ash | `"flames flickering and dancing, embers floating upward, flying creatures soaring, glowing eyes subtly pulsing"` | Fire and embers are ideal for looping |
| Avatar: Fire and Ash (close-up) | `"floating embers and ash particles, flickering firelight on face, subtle eye glow pulsing, braids gently swaying"` | Particle effects on portraits work great |

### Tips

- **Describe motion, not content** — the poster already provides the visuals
- **Keep it subtle** — aggressive motion distorts the artwork
- **Reference specific visible elements** — "fog in the background" beats generic "atmospheric"
- **Particles, rain, fire, and snow** loop the most naturally with crossfade
- **10-second duration** gives better results than 5-second for looping (more unique content before the crossfade trim)

**Negative prompt (included by default):**
`"blurry, distorted, low quality, jittery, text changes"`

This prevents the AI from warping text/titles on the poster.

## Model Versions (via PiAPI)

| Version | Notes |
|---|---|
| `1.5` | Improved motion coherence |
| `1.6` | Better detail preservation |
| `2.1` | Major quality upgrade |
| `2.1-master` | Enhanced 2.1 variant |
| `2.5` | Turbo speed, lower cost |
| `2.6` | **(default)** Latest, best quality |

## Quality Modes & Pricing (PiAPI)

| Mode | Duration | Approx. Cost |
|---|---|---|
| `std` | 5s | ~$0.20 |
| `std` | 10s | ~$0.40 |
| `pro` | 5s | ~$0.50 |
| `pro` | 10s | ~$0.70–$0.98 |

PiAPI is pay-as-you-go — top up your balance at [piapi.ai](https://piapi.ai). You need the **Creator plan** (minimum) to use the file upload endpoint.

**Cost tip:** Iterate in `std` mode first, switch to `pro` only for final output. A typical poster costs $0.40 in `std` 10s mode, and you may need 2-3 attempts to dial in the prompt.

## Output Resolution

The API does not expose a resolution parameter. Output resolution is determined by the input image dimensions. The image preparation step resizes to **1296 x 1920 pixels** (27:40 at 1920px tall). In testing, Kling produced output at **788 x 1168 pixels** — lower than the input, but sufficient for digital display.

## Aspect Ratio Details

Standard movie posters are **27 inches wide by 40 inches tall**, giving a ratio of **27:40 (0.675:1)**. This is close to but not exactly any standard video ratio:

| Ratio | Decimal | Comparison |
|---|---|---|
| **27:40 (poster)** | **0.675** | **Target** |
| 2:3 | 0.667 | Very close (1.2% narrower) |
| 9:16 | 0.563 | Much narrower |
| 3:4 | 0.750 | Wider |

## Supported Image Formats

jpg, jpeg, png, webp are uploaded natively. Other formats (including **avif**) are automatically converted to JPEG before upload.

## Known Issues & Limitations

- **No native loop support** — Kling AI does not produce looping video. Looping is achieved through post-processing (crossfade blending or boomerang). The crossfade trims ~1 second from the unique content to create the blend.

- **Video extend is unreliable** — The `extend` command (chaining video generation) consistently returns `500: failed to do kling preprocess request` via PiAPI. This appears to be a PiAPI/Kling-side issue. Use `--duration 10` and `--num-loops` as alternatives for longer content.

- **Some posters fail generation** — Certain images consistently fail with `task failed` errors on Kling's side. In testing, The Avengers poster failed across multiple model versions (2.5, 2.6) and durations (5s, 10s). This may be related to content filtering of recognizable copyrighted characters. 11 out of 12 tested posters succeeded. If a poster fails, try:
  - A different version (`--version 2.5`)
  - A shorter duration (`--duration 5`)
  - A different poster image for the same film

- **Output resolution is lower than input** — Despite sending 1296x1920 images, Kling outputs at approximately 788x1168. There is no API parameter to control output resolution.

- **PiAPI Creator plan required** — The free PiAPI tier does not support file uploads. You need at least the Creator plan to upload poster images.

- **Generation takes ~2 minutes** — Typical turnaround from submission to completed video is 90-120 seconds. The loop post-processing adds another 30-60 seconds locally.

- **Ephemeral uploads expire in 24 hours** — Images uploaded to PiAPI's storage are automatically deleted after 24 hours. This does not affect completed videos.

## Integration Into Other Projects

The `poster_animator` package is designed for reuse. To integrate:

1. Copy the `poster_animator/` directory into your project
2. Install the dependencies from `requirements.txt`
3. Import and use `KlingConfig`, `KlingClient`, or `PosterAnimator` as needed

```python
# Minimal integration — just the API client
from poster_animator.client import KlingClient
from poster_animator.config import KlingConfig

config = KlingConfig(api_key="...")
client = KlingClient(config)
image_url = client.upload_image("poster.jpg")
task_id = client.submit_image_to_video(image_url=image_url, prompt="...")
task_data = client.wait_for_completion(task_id)
video_url = KlingClient.extract_video_url(task_data)
client.download_video(video_url, "output.mp4")

# Just the loop processor
from poster_animator.loop_processor import create_seamless_loop
create_seamless_loop("input.mp4", "output_loop.mp4", crossfade_duration=1.5)

# Just image prep
from poster_animator.image_prep import prepare_poster_image
prepare_poster_image("poster.png", "poster_27x40.jpg", fit_mode="cover")
```

Each module is independent — use only what you need.
