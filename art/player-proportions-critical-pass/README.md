# Player source-proportion correction candidates

These are unapproved local authoring candidates. No runtime default, release, art pin, or immutable cache is changed by this directory.

The owner rejected the first uniform-calibration pass because characters still visibly grew. Fresh screen-projected measurements showed that Reaver's selected Strike opening could not match both the ready helmet and greave/boot dimensions with the original uniform value. The exact source evidence is retained externally in `player-scale/critical-pass/reaver-strike-opening-critical.json` in this chat's evidence directory.

`reaver-strike-opening-proportion-v2-candidate.png` was created with the built-in Image Gen tool. It uses the pinned ready sprite as an identity/build reference and the pinned pilot Smash/Strike-opening sprite as the edit target. Original rasters are preserved. This candidate is a source redraw rather than a nonuniform runtime stretch. It still requires independent feature measurement and actual-card authoring preview before selection.

Reference paths in the unchanged v31 common pack:

- `assets-display/alternative/card-reaver-ready.webp`
- `assets-display/alternative/reaver-greatsword-pilot-smash.webp`

Actual output: 1254 by 1254 RGBA. SHA-256: `69af786c9430b335673fae318e66359b0f7cfb450d21fb7c9ac6d5ec1851235b`.

## Generation prompt

Edit target: SECOND reference image, the knight with sword raised overhead. FIRST reference is the exact character identity and physical-build reference from the game's ready pose. Create ONE full-body transparent game sprite in the exact raised-sword crouched pose of the second reference, preserving the sword angle, two raised hands, red cape motion, helmet orientation and camera perspective. Correct the second image's disproportionately bulky lower legs, huge boots and shoulder armor to the slender ordinary-sized armored anatomy of the FIRST reference. This is a proportion correction, not an overall resize: preserve the target helmet shell and apparent head size; redraw the visible greave about 25% narrower and moderately shorter, foreground boot about 30% shorter toe-to-heel and 20% lower, shoulder plate less swollen; make the thighs and torso harmonize with the ready character's slender build. Keep realistic joints and the action stance with both soles planted, feet on one ground line. Preserve the armor material, helmet design, red cape, brown steel palette, fine painted detail, clean silhouette. Do not stretch, squash, or crop the image. Do not add a shield, new weapon, ornaments, floor shadow, ground, scenery, labels, UI, or effects. Leave transparent padding around the complete sword, cape and both feet. Return only the isolated corrected sprite, no comparison panels.


## Later local source trials and publication boundary

The coherent Strike456 and Smash whole-strip trials are preserved with their exact generation prompts, fixed-cell extraction recipes, source annotations and source/export SHA-256 records. The generated Ready cells are analysis references only and are never selected. Full exports preserve the chosen cell RGBA and transparent padding; mobile twins uniformly resample the whole square through premultiplied RGBA, without body-bounds fitting or independent anatomy changes.

The Reaver V4 greatsword raw master (`reaver-smash-strip-v4-greatsword-raw.png`) was generated with the built-in Image Gen tool using the V3 strip and isolated original weapon reference. `weapon-correction-provenance.json` retains the exact prompt and references. Only takeoff and airborne cells are exported by `exports-smash-strip-v4-greatsword.json`; the V3 impact is retained. Their executable annotations and premultiplied 256-square twins are recorded in `annotationcandidate-smash-strip-v4-greatsword.json` and `exports-mobile-smash-strip-v4-greatsword.json`. Body registration compensates measured generator translation; this is still an unapproved actual-playback trial.

The later `herald-smash-held-v3-weapon-candidate.png` and `herald-weapon-correction-prompt.txt` are preserved but rejected/unselected because of weapon shaft/layout changes; no runtime export was created. `herald-impact-weapon-edit-blocked.json` records an HTTP400 generation rejection and no produced output. That failed call does not resolve the existing Herald impact source conflict.

All new runtime IDs are additive local authoring assets. Game calibration entries and Studio previews do not constitute default selection, art release/pin advancement, publication or visual acceptance. The original masters, earlier candidates, reference attribution and raw evidence are preserved.


## Bounded reaction and FX follow-up trials

The later Rogue FX-restoration source and exact generation prompt/reference record are preserved in `rogue-smash-impact-v3-fx-candidate.png` and `rogue-impact-fx-provenance.json`. Its full1333-square export only adds transparent top/bottom padding76/77 to the unchanged1333×1180 master. `exports-rogue-smash-impact-v3-fx.json`, `annotation-export-rogue-smash-impact-v3-fx.json` and `exports-mobile-rogue-smash-impact-v3-fx.json` record full decoded source equality, fresh annotated root/head registration, and the uniform premultiplied256-square twin. The.84 trial scale is retained; FX restoration does not prove that earlier anatomical mismatches are solved.

The separate `reaver-defense-strip-v1/` folder preserves the whole generated strip, exact prompt, reference, pixel-invariant extraction record and three bounded V/G/H impact exports. The generated Ready cell remains an analysis reference and is not exported as selected gameplay art. Parent-approved local trials and calibration metadata remain distinct from publication, production default selection and visual acceptance.
