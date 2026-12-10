# Coherent strip trials

The owner rejected the first numeric pass, and actual postpaint normal/slow review still found heavy arm/knee volume in the retained Reaver pilot frames. Subsequent strip trials use the installed `game-studio:sprite-pipeline` workflow: an existing shipped Ready seed, one transparent reference canvas, whole-family generation, fixed cells and one shared candidate scale. Raw strips, earlier individual trials and immutable references remain preserved. No source default, pin or release is advanced here.

The reference canvas was created by the installed `build_sprite_edit_canvas.py` using the unchanged pinned `card-reaver-ready.webp`, `--frames 4 --slot-size 384 --canvas-size 1536`. This copies/upscales the existing seed according to the script; no anatomical inference is involved. The original Ready remains the actual game default. Generated copies of Ready inside strips are diagnostic references and are not selected for runtime.

The supplied `normalize_sprite_strip.py` is deliberately **not used**. Its per-cell content cropping and bottom-centering, and its maximum-bound scale inference, conflict with the owner's requirements to separate anatomy from bounds and preserve pose depth/airborne lift. Extraction instead uses fixed columns and one common row crop, without per-frame rescaling or bottom alignment. Each recipe records the exact native crop, logical dimensions, shared scale, world registration and any explicit movement/lift. Physical-feature review and actual gameplay remain mandatory.

## Sources

- `reaver-followthrough-strip-v3-raw.png`: first four-cell trial (generated Ready, follow-through4, crouch5, rise6). Native1536×1024, SHA-256 `33b5dd355a54209505ea11b525cd5d41997fcb1306b5b2e5274f305955746d6b`. Its crouch was too shallow; retained as a rejected/diagnostic variant.
- `reaver-followthrough-strip-v4-deep-crouch-raw.png`: whole-strip edit requesting deeper knee/hip/torso articulation only in cell3, preserving support and physical scale. Native1536×1024, SHA-256 `a78d4dcda76066181c2f68b0a15d58ffd4ec8dcae4b9d06d7d0ceb2842d67977`. Requires fresh verification; instruction is not proof of unchanged geometry/pixels.
- `reaver-smash-strip-v3-raw.png`: Ready-only identity/build references, textual takeoff/apex/impact intent, no old bulky pose images. Native2172×724, SHA-256 `b001ee5454fdc408fe853be20820fcd1f8fd52c996c25b157e5765c7c9037411`. Exact four horizontal cells are543px wide. Requires physical-feature and authored-lift review before use.

Raw RGB previews can show colored values beneath zero alpha. Neutral alpha composites, not RGB-only conversion, determine whether haze/fringe is visible. No source pixels are discarded by a reach-bound threshold.

All trials are unapproved. A shared cell size/scale is an authoring convention, not proof that drawn anatomy is consistent.
