# Reaver windup source-correction trials

Unapproved local candidates, built-in Image Gen. Original pinned rasters and every generated variant are retained. No publication, art pin, or production default changed.

References, in order: pinned `card-reaver-ready.webp`; the local `reaver-strike-opening-proportion-v2-candidate.png`; pinned `reaver-greatsword-pilot-attack-{2|3}.webp` as edit target. Exact reference/output hashes and measured dimensions are in `additional-source-provenance.json`.

## Shared prompt

Edit THIRD reference image, Reaver Strike windup phase {N}. FIRST reference is exact character identity/ordinary slender build from Ready. SECOND is its corrected raised-sword opening; match that corrected leg/boot build. Preserve the THIRD image's specific action pose: {DESCRIPTION}. Preserve helmet/head apparent size, sword length/design/orientation, hand positions, torso rotation, red cape motion and camera view. Redraw the third image's disproportionately large lower-leg armor and huge boots so they match the slender Ready character and corrected opening: about30% narrower/slimmer/shor­ter lower-leg armor (redraw natural joints, not a stretch), and boots about25% shorter toe-to-heel and20% lower. Thighs and shoulder plates should harmonize with the same ordinary physique; do not bulk up the character for the action or shrink the entire drawing until the helmet is tiny. Keep weathered brown steel, closed metal helmet, red cape, chainmail skirt, exact equipment and clean detailed dark fantasy painting. Full character, cape and complete sword with transparent padding. True transparent background. No ground, shadows, particles, text, labels, UI, extra objects, or comparison panels. Return ONE corrected isolated sprite; preserve the distinct phase, do not return the opening pose.

Phase 2 description: wide windup: sword almost horizontal above the head, arms raised, foreground leg bent and planted, rear leg stretched diagonally left with rear boot grounded

Phase 3 description: transition after wide windup: sword diagonally up-left above the head, both hands high, weight on rear foot with foreground heel lifted and foreground knee bent

## Transparency-preview correction

Phase 2's first raw RGB preview appeared to contain a red glow. That rejection was premature: alpha samples in the apparent haze were zero. The neutral composite and alpha heatmap in external `critical-pass/strike2-alpha-composite-check.png` show no visible haze. `reaver-strike-2-proportion-v2-rejected-haze.png` is retained as the incorrectly labelled audit alias; `reaver-strike-2-proportion-v2-candidate.png` is byte-identical and is the candidate annotation target. A subsequent cleanup variant is also retained, unselected. Do not infer visible contamination from RGB beneath zero alpha.

Cleanup variant prompt, using phase 2 first source as its only edit target:

Remove the entire red/brown atmospheric glow, fog, haze, bloom, shadows and vignette outside the actual knight, sword, boots and cape. This must be a genuinely transparent sprite cutout with alpha ZERO everywhere outside the hard painted character/equipment/cape silhouette. Keep the exact existing knight drawing, physical proportions, windup pose, sword, helmet, hands, red cape, armor detail, foot placement and composition. The red cape itself remains painted red; remove ONLY the unwanted soft background haze around it. No new effects, no lighting cloud, no ground or shadow, no text, no added objects. Preserve clean antialiasing immediately at the actual material edge, and transparent padding around the entire sword and feet. Return only the isolated transparent corrected sprite.
