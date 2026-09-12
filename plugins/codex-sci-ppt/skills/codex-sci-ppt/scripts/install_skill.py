#!/usr/bin/env python3
"""Install a standalone copy into Codex's local skill discovery directory."""
from __future__ import annotations

import argparse
import json
import shutil
import tempfile
from pathlib import Path

SKILL_NAME = 'codex-sci-ppt'
REQUIRED = ('SKILL.md', 'scripts/render_scene.py', 'scripts/render_reference_scene.py',
            'scripts/scene_support.py', 'scripts/render_bamboo_board.py')


def examples_directory(skill):
    packaged = skill / 'examples'
    if packaged.is_dir():
        return packaged
    for parent in skill.parents:
        candidate = parent / 'examples'
        if (candidate / 'simple_scene.json').is_file():
            return candidate
    raise FileNotFoundError('Example scenes were not found; run from the complete repository or an installed copy.')


def verify(target):
    missing = [p for p in REQUIRED if not (target / p).is_file()]
    if missing:
        raise RuntimeError('Incomplete skill installation: ' + ', '.join(missing))
    if 'name: codex-sci-ppt' not in (target / 'SKILL.md').read_text(encoding='utf-8'):
        raise RuntimeError('Target contains a different skill')
    return {'installed_path': str(target), 'required_files_present': True}


def install(source, target, update=False):
    target = Path(target).expanduser().absolute()
    if target.is_symlink():
        raise ValueError('Refusing to replace a symlink; choose a separate target')
    source, target = Path(source).resolve(), target.resolve()
    verify(source)
    if source == target or source in target.parents or target in source.parents:
        raise ValueError('Installation source and target must be separate directories')
    if target.exists() and not update:
        raise FileExistsError(f'{target} already exists. Use --check to inspect it or --update to replace it.')
    if target.exists():
        verify(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.sci-ppt-install-', dir=target.parent) as td:
        stage, backup = Path(td) / 'skill', Path(td) / 'previous'
        shutil.copytree(source, stage, ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '.DS_Store'))
        examples = examples_directory(source)
        shutil.copytree(examples, stage / 'examples', dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns('*.pptx', '*.png', '*.pdf', '__pycache__'))
        verify(stage)
        if target.exists():
            target.rename(backup)
        try:
            stage.rename(target)
        except Exception:
            if backup.exists():
                backup.rename(target)
            raise
    return verify(target)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--target', type=Path, default=Path.home() / '.agents/skills' / SKILL_NAME)
    ap.add_argument('--update', action='store_true', help='Replace this skill at the selected target')
    ap.add_argument('--check', action='store_true', help='Check files without modifying anything')
    a = ap.parse_args()
    target = a.target.expanduser().absolute()
    report = verify(target) if a.check else install(Path(__file__).resolve().parents[1], target, a.update)
    print(json.dumps(report, ensure_ascii=False))


if __name__ == '__main__':
    main()
