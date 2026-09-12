# Commands

Paths below are relative to the skill directory. Use absolute script paths when working elsewhere. Keep inputs, editable outputs and previews in the user's chosen project directory.

## Scene and reference-scene modes

```bash
python scripts/render_scene.py --scene scene.json --output figure.pptx
python scripts/analyze_reference.py --input-image reference.png --analysis analysis.json --scene-draft draft.json --debug-overlay overlay.png
python scripts/render_reference_scene.py --scene refined-scene.json --output figure.pptx
```

Both renderers accept every primitive in [scene-format.md](scene-format.md). The reference renderer retains its legacy default slide size and styling. Set slide dimensions, fonts and colors explicitly when matching an image.

## Bamboo presets

```bash
python scripts/render_bamboo_template.py --config templates/bamboo_cross_section.json --output cross-section.pptx
python scripts/render_bamboo_board.py --config templates/bamboo_board_5x2x05.json --output board.pptx
```

Copy and edit the configuration for a particular figure instead of modifying a shared preset. See [bamboo-template.md](bamboo-template.md).

## Local reconstruction

```bash
python scripts/run_from_image.py --input-image figure.png --output figure.pptx
python scripts/run_from_image.py --input-image figure.png --text-manifest labels.json --output figure.pptx
python scripts/run_from_image.py --input-image figure.png --output-root outputs --colors 12 --preprocess bilateral --palette-merge-distance 6
python scripts/run_from_svg.py --input-svg master.svg --output-pptx figure.pptx
```

Use exactly one output argument per command. Image mode uses `--output`; SVG mode uses `--output-pptx`. `--output-root` allocates a named job directory and retains intermediate SVG/cache files. Thin-line recovery is on by default; use `--no-line-recovery` only if narrow filled bars are being mistaken for lines.

A minimal text manifest:

```json
{"schema_version":"1.0","text_elements":[{"id":"label-1","content":"CS solution","x":0.2,"y":0.3,"bbox":[0.18,0.23,0.25,0.09],"coordinate_space":"normalized","font_size":16,"font_family":"Arial","fill":"#222222"}]}
```

Here x/y and bbox are normalized to the input canvas; y is the text baseline. `bbox` is `[x, y, width, height]` for raster cleanup. `font_size` is in SVG user units unless `font_size_space` is `normalized`. Preserve known wording; inspect removal masks and restored text positions. Report geometry diagnostics as intermediate checks, not proof of final visual similarity.

## Diagnostics

```bash
python scripts/doctor.py
python scripts/selftest.py
python scripts/reference_scene_selftest.py
python scripts/bamboo_board_selftest.py
```

Run only checks relevant to the operation. For final slide previews, use [visual-review.md](visual-review.md).
