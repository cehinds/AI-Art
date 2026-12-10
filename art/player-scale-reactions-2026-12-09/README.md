# Player reaction candidates

These eight PNG masters and their runtime exports are **unapproved candidates**.
They have not been released, pinned, or accepted in gameplay.
The source game continues to use art release `ashenspire-hd-assets-v31`.

Generated on 9 December 2026 (user-local date) using OpenAI's built-in `image_gen` tool in chat `01a25dbd-f0dc-7380-8fca-09bec0058e77`.
The masters were copied from that chat's generated image outputs.
No third-party license is claimed or inferred for generated artwork.
The original reference and its provenance remain unchanged.

## References and prompts

Each class used its exact ready reference at `common/assets-display/alternative/card-{class}-ready.webp`.
`references.json` records those exact reference hashes and the local art base revision.

The four hurt requests preserved that character's identity, rear three-quarter view facing right, gear, colors, proportions, material treatment, and painting style.
They requested a small shoulder recoil (approximately eight degrees), subtle knee flex, grounded boots, and the same physical size.
They prohibited body or weapon clipping, glow, tint, impacts, ground shadows, text, and opaque backgrounds.

The four defeated requests used the same exact ready references.
They requested a relaxed figure lying on its right side, head toward the left and feet toward the right, on an invisible horizontal floor.
They preserved outfit, gear, anatomy, view, and natural cloth behavior.
They requested full-body framing with generous transparent square padding and prohibited gore, effects, shadows, and text.

These are prompt summaries, not an assertion that the generated pictures satisfy every requirement.
Anatomical landmarks, roots, perspective review, and actual-game acceptance remain separate work.

## Deterministic export

Run from any directory:

```powershell
python art/player-scale-reactions-2026-12-09/export.py
python art/player-scale-reactions-2026-12-09/export.py --check
```

The exporter preserves the measured complete 1254×1254 RGBA canvas and writes lossless WebP candidates under `common/assets-display/alternative/player-reactions/`.
Each candidate also has an explicit `-256.webp` sibling made by uniform Lanczos resampling.
Both represent an authored logical 512×512 canvas: native-to-logical scale is `512/1254` (approximately `0.40829346`) for the master-size export and `2` for the 256-pixel sibling.
The requested generation canvas was described as 1280 square; the delivered files are 1254 square, so the exporter records their actual dimensions instead of assuming the request was the delivered raster.
No cropping, nonuniform stretching, opaque-bounds fitting, or anatomical fitting is performed.
Alpha bounds are recorded solely as a diagnostic.

The two runtime IDs are independent authoring candidates; no automatic mobile tier substitution is configured.
`exports.json` records exact source/export SHA-256 hashes, native and logical dimensions, encoder version, and pending calibration status.
Existing differing outputs are preserved and cause an error.
`--check` writes nothing and requires all expected bytes already to exist.

Use the game server with an explicit `--asset-root` pointing at this AI-Art checkout to review unpublished IDs.
Do not edit the immutable game `.art-cache` or invent a release pin.
