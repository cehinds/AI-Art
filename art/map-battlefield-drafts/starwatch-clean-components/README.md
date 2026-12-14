# Starwatch components

Open [the component viewer](viewer.html) to see the isolated PNGs first. Choose **Build the scene**, then **Add next layer** to assemble sky, sea, island, ground, house, rocks and flowers. Each component also has a visibility toggle and opacity slider. Select a component to drag it on the canvas.

[Individual components](components.png) · [Layer assembly](layer-build.png) · [Assembled preview](assembled-preview.png) · [Reference comparison](reference-comparison.png)

The ten standalone PNG assets in `assets/` retain their full painted silhouettes. The eleven registered layer placements in `layers/` share a 2184 × 1229 canvas. The left flower asset also dresses the cottage foundation. Props carry their own contact shadows. The sky and sea extend behind the island, and the continuous meadow extends beneath the house, rocks and flowers.

The assembled preview follows the framing of the approved reference painting. The components were regenerated to reconstruct hidden surfaces and complete clipped objects. Small details vary from the reference. The original painting is included as `approved-reference.png`.

The [manifest](manifest.json) records layer order, placement, dimensions, anchor points and generation sources. All assets use PNG alpha. The viewer embeds its image sources so its canvas export works when opened locally. Keep the folder together for the PNG download links.
