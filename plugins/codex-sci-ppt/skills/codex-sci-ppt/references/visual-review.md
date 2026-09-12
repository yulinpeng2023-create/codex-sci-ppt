# Final slide review

Render the actual saved PPTX, including after local revisions:

```bash
python scripts/preview_pptx.py --pptx figure.pptx --output-dir figure-preview
```

The helper uses LibreOffice Impress and Poppler's `pdftoppm`. It creates `preview.pdf`, `slide-1.png` (and any subsequent slides), and `review.json`. Executables are found on PATH; `--soffice` and `--pdftoppm` accept explicit paths. For automated fixtures that must fit the canvas, use `--fail-on-bounds`.

If dependencies are missing, render with an available PowerPoint/LibreOffice installation or report the unverified visual status. Do not label file-open checks as a visual pass.

Inspect each relevant PNG at both full-slide size and readable text size:

- Compare layout, relative geometry, palette and important components against the supplied reference.
- Check that labels fit, characters render correctly, line breaks are intentional and font substitution has not changed layout.
- Inspect foreground/background order, occlusion and alpha blending. A coating should preserve visible underlying anatomy when requested.
- Check shape boundaries, connected faces and intended crop. The JSON bounds report flags top-level object/group extents; it does not detect text overflow, line strokes, internal overlaps or scientific errors.
- Verify the specific requested edit while checking that surrounding content is retained.

Fix observed defects and rerender the affected figure. Overlap can be intentional in a coating or cell diagram, so do not automatically separate every overlapping shape.

The PNG/PDF previews are visual evidence; the PPTX remains the editable deliverable. `review.json` lists checks requiring human/model inspection and never automatically claims publication readiness.
