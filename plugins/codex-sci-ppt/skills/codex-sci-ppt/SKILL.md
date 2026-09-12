---
name: codex-sci-ppt
description: Create and revise scientific schematics as editable PowerPoint shapes and text, or redraw suitable reference diagrams into PPTX. Use for experimental workflows, material structures, coating diagrams and mechanism illustrations that need editable objects. Preserve supplied scientific content; use a data-chart workflow for quantitative plots.
---

# Codex Sci-PPT

Create locally editable scientific figures. Resolve script and reference paths relative to this skill directory, independently of the user's current working directory.

## Choose the workflow

- **New figure or an existing scene JSON:** Read [scene-format.md](references/scene-format.md), then use `scripts/render_scene.py`.
- **Clean flat reference image:** Use `scripts/analyze_reference.py` to seed layout; inspect the source and analysis overlay, refine the scene, and use `scripts/render_reference_scene.py`. Both scene renderers support the same primitives.
- **Raster reconstruction when semantic redraw is impractical:** Use `scripts/run_from_image.py`. Read the reconstruction section of [commands.md](references/commands.md) for text cleanup and tuning. Treat reconstruction as approximate, especially for gradients, photographs and microscopy.

Use [commands.md](references/commands.md) for the selected command's inputs and outputs. Read [bamboo-template.md](references/bamboo-template.md) only when a bamboo board or transverse-section field is needed.

## Preserve the requested figure

1. Take the user's current dimensions, reference artwork, viewpoint, labels and requested changes as authoritative. Template defaults apply only to unspecified properties.
2. Match the source aspect ratio, relative geometry and layer order before changing style. Treat analyzer primitive labels as hints; do not guess unreadable text.
3. Keep meaningful components editable. Assign stable `id` values and readable `name` values; use optional groups for components that should move together. Group children remain editable and can be ungrouped.
4. For a local revision, change only the requested scene objects and retain the other IDs, coordinates, styles, wording and array order. Reuse the saved scene JSON; avoid rebuilding the composition from memory. If an existing PPTX was manually edited, inspect that file before rerendering an older scene.
5. Use `opacity` for transparency, with 0 transparent and 1 opaque. Unsupported fields raise an error; correct the scene instead of silently dropping requested effects.

## Scientific constraints

- Preserve supplied numerical values, species names, chemical labels and units. Do not invent measurements, concentrations, scale bars, molecular structures or experimental outcomes.
- Choose primitives that match the science. Generic visual motifs are schematic and do not establish anatomical or mechanistic evidence.
- Keep known labels as native text. In reconstruction mode, use a text manifest with bounding boxes to remove raster lettering before restoring live text.
- The bamboo board's default is 5 × 2 × 0.5 cm, configurable through `physical_cm`; it is not a universal specimen requirement. The transverse template's matrix texture is raster, while its vascular bundles are editable native shapes.
- Keep the reconstruction path local: vector master → live text → geometry cache → exact duplicate filtering → native PPTX. No third-party vectorization credentials are required. The cache does not support native SVG gradients.

## Verify and deliver

Reopen the saved PPTX, confirm the expected editable objects and labels, then follow [visual-review.md](references/visual-review.md) to export and inspect the final slide PNGs. Check text fit, fonts, occlusion, transparency, geometry and any supplied reference. Correct defects and inspect the affected output again.

A successful script exit or shape count is not visual acceptance. If no slide renderer is available, report that visual verification remains incomplete.

Deliver the editable PPTX and preserve the scene JSON or template configuration for later revisions. Include preview images when useful; add separate components or a label-free version when requested.
