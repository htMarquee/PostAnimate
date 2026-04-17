# Supported Models

PostAnimate ships with a single dispatcher that speaks to 11 image-to-video models through PiAPI's unified API. Each model has its own strengths, pricing, and constraints — pick based on what you're trying to achieve.

Quick runtime info:

```bash
python postanimate_cli.py models              # summary table of every model
python postanimate_cli.py models kling        # deep-dive on a single model
```

## Contents

- [Model comparison](#model-comparison)
- [Model deep-dive](#model-deep-dive)
- [Which model should I use?](#which-model-should-i-use)

## Model comparison

| Model | Provider | Poster rating | Cost | Duration | Best for |
|---|---|---|---|---|---|
| **kling** | Kuaishou | Best | ~$0.20–$0.98 | 5s / 10s | Preserving exact poster aspect ratio; highest-quality motion. |
| **luma** | Luma AI | Great | ~$0.30–$0.60 | 5s / 9s | Solid atmospheric motion; has a `--luma-loop` flag but it effectively just reverses the first half. |
| **hunyuan** | Tencent | Good | ~$0.15–$0.30 | ~5s | Budget pipelines; `replace` mode is faithful to the source. |
| **hailuo** | MiniMax | Great | ~$0.20–$0.40 | 6s / 10s | Natural, stable motion; optional 1080p output. |
| **wan** | Alibaba | Good | ~$0.10–$0.20 | ~5s | Cheapest iteration loop; camera control. |
| **wan2.6** | Alibaba | Good | ~$0.15–$0.30 | 5s / 10s / 15s | Longer clips at reasonable cost; 1080p. |
| **veo3** | Google | Great | ~$0.50–$1.00 | 4s / 6s / 8s | Premium visual fidelity for hero renders. |
| **veo3.1** | Google | Great | ~$0.50–$1.00 | 4s / 6s / 8s | Veo 3 quality plus tail-image and reference-image support. |
| **skyreels** | Qubico | Decent | ~$0.15 | ~5s | Cheapest previews; rapid prototyping. |
| **framepack** | Qubico | Good | ~$0.03/sec | 10–30s | Longest clips anywhere; end-image loop support. |
| **seedance** | ByteDance | Good | ~$0.30–$0.50 | 5s / 10s / 15s | Character/human motion; multi-image reference input. |

## Model deep-dive

### `kling` — **Kuaishou** *(default, recommended)*

The best all-around model for animated posters and the reason this project exists. Kling derives the output aspect ratio from the input image, so it preserves the exact 27:40 poster ratio **without cropping**. Motion is coherent, prompt adherence is strong, and it supports a real negative-prompt field — which is the only reliable way to keep movie titles from warping.

- Native negative-prompt support (critical for text-heavy posters)
- `cfg_scale` controls prompt strength — lower = more subtle motion, keeps artwork cleaner
- `std` for iteration, `pro` for finals (roughly 3–4× the cost)
- Tail-image for pseudo-looping (pass the same poster as `--tail-image`)
- Multiple versions: `2.5` is faster, `2.6` is highest-quality

```bash
python postanimate_cli.py animate input/poster.jpg \
    --model kling --mode pro --duration 10 --cfg-scale 0.4 \
    -p "subtle floating embers, gentle light flickers" \
    -n "blurry, distorted, low quality, jittery, text changes"
```

### `luma` — **Luma AI**

A capable alternative to Kling with good atmospheric quality. Aspect ratios are limited to a fixed set (closest to poster is `3:4`).

Luma is the only model here that exposes a native loop flag (`--luma-loop`), but in practice the feature appears to simply reverse the action in the first half of the clip — effectively a built-in boomerang rather than a true seamless loop. In most cases you'll get equivalent or better results from Kling + crossfade or `--loop-mode boomerang` on any other model. The flag is supported for completeness.

```bash
python postanimate_cli.py animate input/poster.jpg \
    --model luma --aspect-ratio 3:4 \
    -p "gentle atmospheric particles, ambient glow"
```

### `hunyuan` — **Tencent**

Budget-friendly, with two task types:
- `--hunyuan-mode replace` (default) — sticks closely to the source image. **Use this for posters.**
- `--hunyuan-mode concat` — more creative freedom, tends to drift more from the source.

```bash
python postanimate_cli.py animate input/poster.jpg \
    --model hunyuan --hunyuan-mode replace \
    -p "subtle ambient motion"
```

### `hailuo` — **MiniMax**

Clean, natural motion. Good default for posters with realistic scenes or characters. Supports 1080p output.

```bash
python postanimate_cli.py animate input/poster.jpg \
    --model hailuo --duration 6 \
    -p "gentle rain falling, drifting fog"
```

### `wan` / `wan2.6` — **Alibaba**

`wan` is the cheapest image-to-video model in the lineup. `wan2.6` is the newer, better-quality version with longer clips (up to 15 s) and 1080p. Both support camera-control parameters.

```bash
python postanimate_cli.py animate input/poster.jpg --model wan      -p "slow cinematic zoom"
python postanimate_cli.py animate input/poster.jpg --model wan2.6 --duration 10 -p "drifting fog"
```

### `veo3` / `veo3.1` — **Google DeepMind**

Google's flagship models. Excellent visual quality and prompt understanding — the go-to for a hero render you actually want to share. Premium pricing (~$0.50–$1.00 per generation). Veo 3.1 adds tail-image support (pass the same poster as the tail to improve loopability) and reference images for consistency.

```bash
python postanimate_cli.py animate input/poster.jpg \
    --model veo3 --duration 8 \
    -p "cinematic light rays, gentle dust motes"
```

### `skyreels` — **Qubico**

Cheapest model at ~$0.15 per generation. Quality is decent but not premium — use it for rapid prompt prototyping before committing to Kling/Luma/Veo.

### `framepack` — **Qubico**

The "longest and cheapest per second" option: up to **30 s** at **$0.03/sec**. Useful for slow ambient scenes where you want a long clip without chopping it. Supports an end-image parameter, which you can set to the same poster for a natural return-to-start.

```bash
python postanimate_cli.py animate input/poster.jpg \
    --model framepack --duration 20 \
    -p "slow ambient motion, drifting embers"
```

### `seedance` — **ByteDance**

Motion- and dance-focused. Strongest choice when the poster is character-heavy and you want natural human motion. Supports multi-image reference input (accepts a list of image URLs).

## Which model should I use?

| Goal | Model | Why |
|---|---|---|
| Best overall quality | `kling --mode pro --duration 10` | Preserves exact poster ratio, best motion, negative prompt support. |
| Guaranteed seamless loop | Any model + `--loop-mode boomerang` | End frame matches start frame by construction. Best for zooms/pans. |
| Best crossfade loop | `kling --duration 10` + default `crossfade` | Longer clips give the crossfade more unique content to blend. |
| Lowest cost per clip | `skyreels` or `wan` | ~$0.10–$0.15 per generation, ideal for iterating on prompts. |
| Longest clip length | `framepack --duration 30` | Up to 30 s at $0.03/sec, nothing else comes close. |
| Premium hero render | `veo3` or `veo3.1` | Google's flagship — highest fidelity, highest price. |
| Character-heavy poster | `seedance` | Best natural human motion. |
| Text-heavy poster | `kling` with negative prompt `"text changes, warping, distortion"` | Negative-prompt support is the only reliable way to stop title warping. |
| Budget with decent quality | `hunyuan --hunyuan-mode replace` | ~$0.15 and stays faithful to the source image. |

---

[← back to README](../README.md) &bull; [CLI reference](cli.md) &bull; [Prompt guide](prompts.md)
