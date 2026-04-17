# Prompt Guide

Describe **the motion**, not the content. The poster already provides the visuals — your job is to tell the model what should *move*.

If you've never written an AI motion prompt before, you have three options, in increasing effort:

1. **Grab one from the [ready-made motion library](#ready-made-motion-library) below** and run it as-is.
2. **[Use an LLM to write one for you](#dont-know-what-to-write-let-an-llm-write-it-for-you)** — paste the meta-prompt, drop in a description of your poster, and get a tailored motion prompt back.
3. **Write your own** using the [anatomy](#anatomy-of-a-good-motion-prompt) and [genre starter table](#genre-starters) below.

## Contents

- [Anatomy of a good motion prompt](#anatomy-of-a-good-motion-prompt)
- [Don't know what to write? Let an LLM write it for you](#dont-know-what-to-write-let-an-llm-write-it-for-you)
- [Ready-made motion library](#ready-made-motion-library)
- [Genre starters](#genre-starters)
- [Tips](#tips)
- [Tested prompts](#tested-prompts)

## Anatomy of a good motion prompt

A reliable motion prompt is just a **comma-separated list of 2–5 short motion phrases**, each referencing something visible in the poster. Format:

```
<subtle motion>, <atmospheric element>, <light/particle effect>, <optional camera move>
```

Examples:

```text
flickering flames, rising smoke, embers drifting upward
drifting fog, swaying silhouettes, soft glow pulsing behind logo
gentle rain falling, neon signs flickering, steam rising from street vents
```

**Rules of thumb:**
- Prefer **ambient, continuous motion** (fire, fog, rain, particles, swaying, glowing) — these loop cleanly.
- Avoid **one-shot actions** (a punch, a jump, an explosion) — they don't loop and often distort artwork.
- **Name visible things**: `"the car's headlights pulsing"` beats `"cinematic lighting"`.
- **Keep it subtle.** Aggressive motion warps titles and faces.

## Don't know what to write? Let an LLM write it for you

Paste the meta-prompt below into **ChatGPT, Claude, Gemini, or any other chat LLM**, along with either (a) your poster image if the model supports vision, or (b) a short description of the poster.

```text
You are writing a short "motion prompt" for an AI image-to-video model
(Kling / Luma / Veo) that animates a movie poster into a seamlessly
looping video clip.

Your job: read the poster image (or description) I give you and output
ONE prompt, 2–5 short motion phrases, comma-separated, no more than
25 words total.

Hard rules:
- Describe MOTION, not content. The model already sees the poster.
- Prefer ambient continuous motion that loops cleanly: fire, smoke,
  fog, rain, snow, particles, flickering lights, slow drifting,
  subtle swaying, gentle pulsing, glowing edges.
- AVOID one-shot actions (punches, jumps, explosions, someone walking
  across the frame). They don't loop.
- AVOID motion on the title/logo/faces unless clearly separate from them.
- Reference things actually visible in the poster by name
  ("the sword", "the rain", "the logo"), not abstract adjectives
  ("cinematic", "atmospheric").
- Output ONLY the final prompt. No preamble, no explanation, no quotes.

Poster: <PASTE IMAGE OR DESCRIBE IT HERE — e.g. "1980s sci-fi movie poster,
a DeLorean car glowing orange on a fiery road, starry sky, the title
'Back to the Future' in yellow lettering at the top">
```

You can then drop the LLM's output straight into `-p "..."`.

Want a negative prompt too? Append this line to the meta-prompt:

```text
Then on a second line, output a negative prompt (comma-separated, 5-10
terms) covering things we DON'T want to change — typically: text
changes, title warping, letters morphing, face distortion, blurry,
jittery, low quality.
```

## Ready-made motion library

Pick a row, copy the prompt, paste it after `-p`. Each row works as-is on Kling at default settings.

### Atmosphere & weather

| Mood | Prompt |
|---|---|
| Drifting fog | `"slow drifting fog, subtle light shifts, quiet atmosphere"` |
| Dense mist | `"thick mist rolling in from the edges, faint shafts of light"` |
| Light rain | `"gentle rain falling, soft ripples on surfaces, muted reflections"` |
| Heavy storm | `"heavy rain falling diagonally, distant lightning flashes, clouds drifting"` |
| Snowfall | `"snow particles drifting slowly, gentle blowing flurries, breath-like air motion"` |
| Blizzard | `"thick snow blowing sideways, icy wind streaks, cold blue glow pulsing"` |
| Dust storm | `"sand particles drifting across the frame, heat haze shimmering"` |
| Underwater | `"slow caustic light ripples, drifting bubbles, gentle sway"` |

### Fire, smoke, embers

| Mood | Prompt |
|---|---|
| Campfire | `"flames flickering gently, embers floating upward, warm light dancing on surfaces"` |
| Inferno | `"raging flames, thick black smoke rising, sparks flying outward"` |
| Smoldering | `"wisps of smoke curling upward, glowing embers fading in and out"` |
| Explosion aftermath | `"slow drifting smoke, glowing debris embers, heat shimmer"` |
| Candlelight | `"candle flames flickering softly, wax glow pulsing, shadows shifting"` |

### Light & energy

| Mood | Prompt |
|---|---|
| Neon city | `"neon signs flickering, light streaks from passing vehicles, steam from vents"` |
| Lightning | `"distant lightning pulses, clouds slowly churning, rain trailing down"` |
| Sci-fi energy | `"energy beams pulsing, particles swirling around figures, glowing edges rippling"` |
| Magical glow | `"soft magical glow pulsing around the subject, floating sparkles, gentle aura"` |
| Lens flares | `"subtle light rays pulsing across the frame, lens flare drifting slowly"` |
| Starfield | `"stars twinkling, distant nebula swirling, faint cosmic dust drifting"` |
| Vortex / portal | `"swirling energy vortex at center, rotating light rays, particles pulled inward"` |

### Nature & organic

| Mood | Prompt |
|---|---|
| Windy forest | `"leaves swaying in the wind, branches moving gently, shafts of light shifting"` |
| Meadow breeze | `"tall grass swaying, seeds and petals drifting, warm sunlight pulsing"` |
| Ocean waves | `"ocean waves rolling gently, foam dissolving, sea spray rising"` |
| Crashing surf | `"large waves crashing against rocks, spray exploding upward, foam drifting"` |
| Falling leaves | `"autumn leaves drifting downward, gentle wind, soft golden light pulsing"` |

### Character & portrait

| Mood | Prompt |
|---|---|
| Breathing portrait | `"subtle breathing, hair moving slightly in the breeze, soft light shifting on face"` |
| Hero pose | `"cape moving slightly in the wind, dust motes drifting, weapon catching the light"` |
| Eyes alive | `"subtle blink, gentle head tilt, light reflecting in the eyes"` |
| Mysterious figure | `"cloak swaying gently, surrounding mist drifting, shadows shifting softly"` |

### Mechanical & vehicles

| Mood | Prompt |
|---|---|
| Idling car | `"engine exhaust drifting, headlight glow pulsing, slight heat shimmer"` |
| Spaceship | `"engine thrusters pulsing, distant stars drifting, hull lights flickering"` |
| Robot / mech | `"joint lights pulsing, exhaust steam venting, metallic surfaces catching light"` |
| Train / plane | `"motion blur in the background, exhaust trailing behind, signal lights flashing"` |

### Camera-only motion

When the poster is busy and you want to preserve every detail, move the *camera* instead of the *scene*. Pairs best with `--loop-mode boomerang`.

| Move | Prompt |
|---|---|
| Slow push-in | `"slow cinematic camera push in toward the subject"` |
| Slow pull-out | `"slow cinematic camera pull back, revealing more of the scene"` |
| Parallax drift | `"gentle parallax camera drift, foreground moves slower than background"` |
| Rack focus | `"slow focus shift from foreground to background"` |

## Genre starters

| Genre | Prompt |
|---|---|
| Action | `"flames flickering, smoke rising, debris floating, energy pulses"` |
| Sci-fi | `"stars twinkling, nebula swirling, light reflections, energy beams"` |
| Horror | `"creeping fog, shadows shifting, candlelight flickering"` |
| Rain / Storm | `"heavy rain falling, waves crashing, stormy clouds drifting"` |
| Snow | `"snow particles drifting, blowing frost, icy reflections"` |
| Nature | `"foliage swaying, birds flying, mist drifting"` |
| Urban | `"neon lights flickering, light streaks from passing vehicles"` |
| Fire | `"flames dancing, embers floating upward, firelight on surfaces"` |
| Minimal | `"subtle glow pulsing, silhouette elements swaying in the breeze"` |
| Portrait | `"subtle breathing, hair moving slightly, flickering light on face"` |

## Tips

- **Keep it subtle.** Aggressive motion distorts the artwork and warps titles.
- **Reference visible elements.** `"fog in the background"` beats `"atmospheric"`.
- **Particles, rain, fire, snow** loop most naturally with `crossfade`.
- **Longer `--duration`** gives the loop processor more unique content to work with before the crossfade trim.
- **Use `--negative-prompt`** (Kling) to stop titles, logos, and faces from warping. Default already includes `"blurry, distorted, low quality, jittery"` — tighten it to `"text changes, letters warping, title morphing, face distortion, blurry, jittery, low quality"` on text-heavy posters.

## Tested prompts

Real prompts that produced the demo GIFs at the top of the README.

| Poster | Prompt | Notes |
|---|---|---|
| Back to the Future | `"flickering fire trails on the road, light rays pulsing from the car door, stars twinkling"` | Fire trails animate well |
| Pacific Rim | `"heavy rain falling, ocean waves crashing, glowing lights flickering on the mech"` | Rain loops naturally |
| Jurassic Park | `"subtle red glow pulsing behind the logo, silhouette trees swaying"` | Logo posters work great |
| Avatar: Fire and Ash | `"flames flickering, embers floating upward, flying creatures soaring"` | Fire/embers ideal for looping |
| Stargate | `"swirling energy vortex in the ring, stars twinkling, light rays pulsing"` | Strong vortex effect |
| Wonder Woman | `"sword glinting, cape moving slightly in the wind, dust motes in the light"` | Works well in `pro` mode |
| The Fifth Element | `"flying cars in the city, neon lights flickering, vehicle light streaks"` | Neon city comes alive |

---

[← back to README](../README.md) &bull; [CLI reference](cli.md) &bull; [Models](models.md)
