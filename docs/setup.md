# Setup

## 1. Install dependencies

Python **3.10+** and **FFmpeg** (on `PATH`) are required. `moviepy` shells out to FFmpeg for all video post-processing.

```bash
pip install -r requirements.txt
```

```bash
# FFmpeg install
winget install FFmpeg       # Windows
brew install ffmpeg         # macOS
sudo apt install ffmpeg     # Ubuntu/Debian
```

## 2. Configure your PiAPI key

Sign up at [piapi.ai](https://piapi.ai) and grab your API key. Image uploads require at least the **Creator** plan.

```bash
cp .env.example .env
# edit .env with your key
```

## 3. Environment variables

Only `PIAPI_API_KEY` is required. Everything else has a sensible default and can be overridden per-run with CLI flags.

| Variable | Default | Description |
|---|---|---|
| `PIAPI_API_KEY` | *(required)* | Your PiAPI key. |
| `PIAPI_MODEL` | `kling` | Default model when `--model` is not passed. |
| `KLING_VERSION` | `2.6` | Kling model version (`1.5`, `1.6`, `2.1`, `2.1-master`, `2.5`, `2.6`). |
| `KLING_MODE` | `std` | Kling quality mode — `std` or `pro`. |
| `KLING_DURATION` | `5` | Kling duration in seconds — `5` or `10`. |
| `KLING_CFG_SCALE` | `0.5` | Kling prompt adherence, `0.0`–`1.0`. |

## 4. Verify

Run the `models` command — if it prints the model table, you're ready to go:

```bash
python postanimate_cli.py models
```

Then run your first animation:

```bash
python postanimate_cli.py animate input/poster.jpg \
    -p "subtle floating particles, gentle light flickers"
```

Output lands in `output/`:
- `<name>_prepared.jpg` — resized poster sent to the API
- `<name>_raw.mp4` — the model's raw output
- `<name>_loop.mp4` — the final seamlessly looping clip

---

[← back to README](../README.md)
