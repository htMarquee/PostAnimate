# Troubleshooting

**`PIAPI_API_KEY must be set`**
Copy `.env.example` to `.env` and fill in your key, or export `PIAPI_API_KEY` in your shell.

**`API error 401` / `403`**
Your PiAPI key is wrong, expired, or on a plan that doesn't allow image uploads. Image uploads require at least the PiAPI **Creator** plan.

**`ffmpeg: command not found`**
FFmpeg isn't on your `PATH`. Install it with `winget install FFmpeg` / `brew install ffmpeg` / `sudo apt install ffmpeg` and restart your shell.

**`Task failed` / `500` errors on `extend`**
The Kling `extend_video` endpoint is unreliable on PiAPI and often returns `500`. Workarounds:
- Use `--duration 10` instead.
- Use `--num-loops 2` to bake repetitions into the final file.
- Use `framepack --duration 30` for long clips.

**Certain posters fail on Kling**
Kling applies its own content moderation. Retry with a different `--version`, or switch to `--model luma` / `hailuo` / `veo3`.

**Output resolution is lower than input**
All models downsample. Kling typically outputs ~788 × 1168 from a 1296 × 1920 input. Use `--mode pro` (Kling) or `--model veo3` for the highest native resolution.

**Title / logo text warps in the output**
Tighten the Kling `--negative-prompt`: `"text changes, letters warping, title morphing, distortion"`. Lower `--cfg-scale` to `0.3`–`0.4`. Switching to `--loop-mode boomerang` also avoids the crossfade blend on titles entirely (at the cost of the one-way-motion tradeoff).

**Uploaded images expire after 24 hours**
PiAPI's upload storage is ephemeral. If you want to re-submit the same image later, keep the local file and re-upload — the library handles this automatically.

---

[← back to README](../README.md) &bull; [CLI reference](cli.md) &bull; [Models](models.md)
