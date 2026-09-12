#!/usr/bin/env python3
"""Render a saved PPTX to PDF/PNGs and report bounds for visual review.

Requires LibreOffice Impress and Poppler. A successful conversion is not a
visual-quality verdict: inspect the resulting PNGs before delivering a figure.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from pptx import Presentation


def inspect_pptx(path):
    prs = Presentation(path)
    slides = []
    for i, slide in enumerate(prs.slides):
        outside = []
        # Group extents enclose their children. Checking the top-level extent
        # also catches cropped groups after they have been resized in PowerPoint.
        for shape in slide.shapes:
            cx, cy = shape.left + shape.width / 2, shape.top + shape.height / 2
            angle = math.radians(shape.rotation)
            rx = (abs(shape.width * math.cos(angle)) + abs(shape.height * math.sin(angle))) / 2
            ry = (abs(shape.width * math.sin(angle)) + abs(shape.height * math.cos(angle))) / 2
            tolerance = 9144  # 0.01 inch; line strokes and shadows are reviewed visually.
            if (cx - rx < -tolerance or cy - ry < -tolerance or
                    cx + rx > prs.slide_width + tolerance or cy + ry > prs.slide_height + tolerance):
                outside.append(shape.name)
        def walk(shapes):
            for shape in shapes:
                yield shape
                if hasattr(shape, 'shapes'):
                    yield from walk(shape.shapes)
        all_shapes = list(walk(slide.shapes))
        slides.append({'slide': i + 1, 'shape_count': len(all_shapes),
                       'editable_text': [s.text for s in all_shapes if getattr(s, 'has_text_frame', False) and s.text],
                       'outside_slide': outside})
    return {'pptx': str(Path(path).resolve()), 'slides': slides,
            'manual_review_required': ['text overflow and font substitution', 'occlusion and layer order',
                                       'scientific meaning and source similarity', 'intended transparency']}


def executable(requested, name, alternatives=()):
    found = shutil.which(requested or name)
    if found:
        return found
    if requested:
        raise RuntimeError(f'Executable not found: {requested}')
    for path in alternatives:
        if path.is_file():
            return str(path)
    raise RuntimeError(f'{name} not found. Install LibreOffice Impress and Poppler, or supply its executable path.')


def preview(pptx, output_dir, dpi=144, soffice=None, pdftoppm=None):
    pptx, output_dir = Path(pptx).resolve(), Path(output_dir).resolve()
    report = inspect_pptx(pptx)
    if not report['slides']:
        raise ValueError('PPTX has no slides')
    office = executable(soffice, 'soffice', (
        Path('/Applications/LibreOffice.app/Contents/MacOS/soffice'),
        Path(os.environ.get('ProgramFiles', 'C:/Program Files')) / 'LibreOffice/program/soffice.exe'))
    rasterizer = executable(pdftoppm, 'pdftoppm')
    output_dir.mkdir(parents=True, exist_ok=True)
    # Isolated profile avoids colliding with an open office application.
    with tempfile.TemporaryDirectory(prefix='sci-ppt-preview-') as td:
        work = Path(td)
        result = subprocess.run([office, f'-env:UserInstallation={(work / "profile").as_uri()}',
                                 '--headless', '--convert-to', 'pdf', '--outdir', str(work), str(pptx)],
                                capture_output=True, text=True, timeout=45)
        pdf = work / (pptx.stem + '.pdf')
        if result.returncode or not pdf.is_file():
            raise RuntimeError('PPTX rendering failed: ' + result.stdout + result.stderr)
        subprocess.run([rasterizer, '-png', '-r', str(dpi), str(pdf), str(work / 'slide')],
                       check=True, capture_output=True, timeout=45)
        pngs = sorted(work.glob('slide-*.png'), key=lambda p: int(p.stem.rsplit('-', 1)[1]))
        if len(pngs) != len(report['slides']):
            raise RuntimeError('Rendered page count does not match PPTX slide count')
        # Only replace this tool's known outputs after a complete conversion.
        for old in output_dir.glob('slide-*.png'):
            if old.stem.rsplit('-', 1)[-1].isdigit():
                old.unlink()
        shutil.copy2(pdf, output_dir / 'preview.pdf')
        report['pngs'] = []
        for i, png in enumerate(pngs, 1):
            destination = output_dir / f'slide-{i}.png'
            shutil.copy2(png, destination)
            report['pngs'].append(str(destination))
    report['pdf'] = str(output_dir / 'preview.pdf')
    (output_dir / 'review.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--pptx', required=True, type=Path)
    ap.add_argument('--output-dir', required=True, type=Path)
    ap.add_argument('--dpi', type=int, default=144)
    ap.add_argument('--soffice')
    ap.add_argument('--pdftoppm')
    ap.add_argument('--fail-on-bounds', action='store_true')
    a = ap.parse_args()
    if not 36 <= a.dpi <= 600:
        ap.error('--dpi must be between 36 and 600')
    report = preview(a.pptx, a.output_dir, a.dpi, a.soffice, a.pdftoppm)
    print(json.dumps(report, ensure_ascii=False))
    if a.fail_on_bounds and any(s['outside_slide'] for s in report['slides']):
        raise SystemExit('Objects extend outside the slide; inspect review.json and PNG previews.')


if __name__ == '__main__':
    main()
