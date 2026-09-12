# Bamboo presets

Use the user's specified dimensions, reference morphology and viewpoint first. The supplied presets are starting points for unspecified properties, not mandatory anatomy or specimen sizes.

## Perspective board

```bash
python scripts/render_bamboo_board.py --config templates/bamboo_board_5x2x05.json --output bamboo-board.pptx
```

Copy the configuration to the figure's project before editing. `physical_cm` contains `length`, `width` and `thickness`, defaulting to 5, 2 and 0.5 cm. These values drive the three projected axes. `scale` changes the drawing size together with vascular-bundle size, spacing and grain. `x` and `y` place the front end's top-left corner in inches.

The default oblique projection shows the transverse end face-on and the longitudinal direction receding. The end's width-to-thickness ratio therefore equals the specified physical ratio. For a different viewpoint, follow the supplied reference and use scene geometry instead of forcing this preset.

`vascular_bundle_count` is an integer including zero. `group_bundles: true` creates a separate native group for each bundle; default false keeps all motif parts independent. Faces and bundles have meaningful Selection Pane names. If a requested count cannot be placed without overlap, the renderer reports the problem instead of silently reducing it.

Keep the visible faces connected, put vascular bundles on transverse surfaces and orient longitudinal grain along the board. Bundle spacing is schematic and nonuniform. Do not infer quantitative density or size from the preset. Confirm the output's dimensions and layout with a rendered slide preview.

## Transverse-section field

This reusable template is derived from a user-supplied PowerPoint bamboo transverse-section schematic. It preserves the visual idea of a warm golden parenchyma matrix populated with repeated stylized vascular bundles, while making the bundle symbols native editable PowerPoint shapes.

## When to use it

Use the template when a figure needs a schematic bamboo transverse section, bamboo wall matrix, vascular-bundle field, coating-on-bamboo cross section, penetration/release diagram, or a zoomed bamboo anatomy panel.

Do not use it as quantitative anatomy. The bundle count, spacing, size, and density are schematic unless the user supplies measured anatomical data.

## Render

```bash
python scripts/render_bamboo_template.py \
  --config templates/bamboo_cross_section.json \
  --output bamboo-cross-section.pptx
```

The default output contains one raster matrix-texture background and editable vascular-bundle symbols made from native PowerPoint shapes. The random seed is fixed, so repeated rendering is deterministic.

## Main parameters

- `region`: x/y/w/h of the bamboo cross-section field in inches.
- `matrix_color`: base color of the parenchyma matrix.
- `vascular_bundle_count`: number of schematic bundles.
- `bundle_size_min` / `bundle_size_max`: bundle size range in inches.
- `min_distance`: minimum bundle-center spacing.
- `outer_density_bias`: optional mild density increase toward the outer side of the wall.
- `bundle_dark` / `bundle_gold`: stylized bundle colors.
- `seed`: deterministic layout seed.

## Editing guidance

After rendering, reuse the bamboo field as a background/structural layer and add experimental overlays such as coatings, arrows, diffusion paths, nanoparticles, fungal hyphae, bacteria, labels, callouts, or zoom boxes. Keep any experimental measurements, scale bars, concentrations, or anatomical statistics tied to user-supplied values rather than the schematic template.
