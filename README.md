# 2.5D Lottie Icons

**50 original interface icons, animated in two visual styles.**

[Русская версия](README_RU.md)

The pack contains 50 custom-designed icon concepts, each available as a Lottie animation in two treatments:

- **Silver** - metallic, dimensional surfaces with warm orange accents.
- **Crystal** - translucent glass with an orange core; designed primarily for dark backgrounds.

## Preview

### Silver

![Silver icon set](previews/silver-grid.png)

### Crystal

![Crystal icon set](previews/crystal-grid.png)

## What's included

| Asset | Contents |
| --- | --- |
| `lottie/silver/` | 50 Silver Lottie animations |
| `lottie/crystal/` | 50 Crystal Lottie animations |
| `svg/` | 56 source SVG files |
| `png/silver/` | Front-facing and 3/4-view PNG renders |
| `png/crystal/` | Front-facing and 3/4-view PNG renders |
| `png/3d_trial/` | Early 3D render explorations |
| `demo/` | Browser gallery with a Silver / Crystal switch |
| `scripts/` | Python generation, export and inspection tools |
| `glass_trial/` | Three experimental glass treatments and a comparison page |
| `video/` | Four presentation videos and their scene sources |

There are 100 primary Lottie files in total: 50 icons in each style. The `demo/icons/` directory contains a second copy of the animations used by the standalone demo page.

## Animation specifications

| Property | Value |
| --- | --- |
| Canvas | 512 × 512 px |
| Frame rate | 60 fps |
| Work area | 0-73 frames |
| Duration | Approximately 1.22 seconds |
| Playback | One-shot, not looping by default |
| Renderer | Lottie / SVG |

The main animations are built from vector shape layers. The Crystal style uses precompositions to build up its depth and glass effects. Blur and glow rendering can vary across Lottie players, especially in native mobile implementations; test the animations in the actual target runtime before shipping.

## Run the demo locally

Run a local HTTP server from the repository root:

```bash
python -m http.server 8000
```

Then open <http://localhost:8000/demo/>.

The demo loads Lottie-Web from cdnjs, so an internet connection is required unless you change the player reference to a local copy.

## Use a Lottie animation

Install a Lottie player for your platform. For web, the example below uses `lottie-web`:

```html
<div id="icon" style="width: 96px; height: 96px;"></div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/lottie-web/5.12.2/lottie.min.js"></script>
<script>
  lottie.loadAnimation({
    container: document.getElementById('icon'),
    renderer: 'svg',
    loop: false,
    autoplay: true,
    path: 'lottie/silver/check.json'
  });
</script>
```

See `THIRD_PARTY_NOTICES.md` for the Lottie-Web license.

## License

The icon artwork, Lottie animations, SVG files, and PNG renders are original works. All rights reserved. See `COPYRIGHT.md` for details.

Third-party components are listed in `THIRD_PARTY_NOTICES.md`.
