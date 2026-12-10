# Reaver defense strip v1 — local trial only

The single generated strip is eligible for bounded actual-game review at one shared scale
`0.96`, logical size `512×512`, padded native size `768×768`, and root `[256,436]`.
It is not accepted source art and does not change a default selection or release pin.

The built-in Image Gen call used the shipped Ready reference canvas and an isolated project
greatsword. Old V/G/H sources were inspected for pose direction but were not passed as body
references. The exact prompt, hashes and original generated file are preserved. Diagnostic
Ready is never selected. V/G/H retain the vertical, diagonal upper-right and horizontal
right-pointing blade directions respectively; H has its hilt and pommel on the left.

## Measured trial boundary

Native full-component endpoints are in `reaver-defense-strip-review.json` and the component
ruler image. They are compared to frozen `critical-pass/ready-reference-v2.json`, using full
visible helmet shell, full boot at its ankle seam and the complete lower-leg armor assembly.
No posed height or weapon bounds choose anatomical scale.

At the shared native-to-stage density `0.64`, diagnostic Ready's helmet is `44.16×37.76`
logical units versus the frozen `44×40`; V is `44.8×35.84`, G `46.08×37.76`.
Ready/V boots are `49.92×23.68` versus `46×24`. G's boot width is about 14% larger and
H's helmet height about 17% smaller; these remain explicit visual-review flags. H's head
pitch/partial arm occlusion and oblique lower-leg widths prevent a false claim of exact
anatomical agreement. Source endpoint uncertainty is 3–4 pixels, with the frozen reference's
independent 2-pixel uncertainty retained.

V/G/H projected blade lengths are approximately `170.3/171.0/193.9` logical units. The H
projection is longer than V/G and requires perspective/identity review. No per-frame weapon
or body scaling compensates for it. G's source-defined wide lean moves its crown about 40
stage units left of V under the shared root; actual recoil intent must be reviewed.

The common source ground is Y654. Visible support depths remain near Y653–657, within about
two stage units at this density, without independently pinning every sole. Bending joints
lower the head. The root X is a virtual world registration, not a literal sole point.

## Lossless frame ownership correction

The raw sheet is `2048×768`, with nominal 512-wide slots. G's cape crosses the nominal V/G
boundary, so a plain 512-wide split would clip G and put a foreign sliver into V.

The approved extraction uses fixed source ownership cuts `[0,512,1008,1536,2048]`, common
`576×768` observation windows centered on the original slot centers, and 96 transparent pixels
on each side to make `768×768`. Only foreign ownership is represented as transparent padding;
every owned RGBA pixel is copied unchanged. These fixed layout cuts do not depend on anatomy
or per-frame alpha bounds. The common root remains unchanged.

`reaver-defense-strip-pixel-invariants.json` proves reconstruction of the entire raw strip
from the diagnostic Ready PNG and three decoded runtime WebPs: every one of 1,572,864 source
RGBA pixels has exactly one owner, with no loss or duplication. This includes RGB under
alpha0. Full exports and uniform premultiplied-alpha 256-square twins are byte-verified.

## Transparency correction

The initial image-tool display showed a brown/red field because it exposed hidden RGB under
alpha0. Actual samples outside the character have zero alpha; the neutral alpha composite
is clean. This was a display false positive, not a source halo. No cleanup generation or
alpha erasure was performed. The complete original pixels remain preserved.

## Actual-game gate

Use the three unique exported paths through true calibration and file-only Studio frames.
Retain all six existing fully-defended phases `D/V/G/H/C/D`, including their actual authored
weights/durations; this four-cell source sheet does not redefine gameplay cadence. Review
fully defended and Guard Counter playback at desktop/phone sizes, including the known head,
boot, weapon and lateral-lean flags. No structural or pixel check substitutes for that gate.
