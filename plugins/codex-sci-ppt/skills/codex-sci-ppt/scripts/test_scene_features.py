#!/usr/bin/env python3
"""Behavioral regressions for mixed scenes and editable object properties."""
import copy
import tempfile
import unittest
from pathlib import Path

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from render_scene import render
from render_reference_scene import render as render_reference


class SceneFeatures(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.out = Path(self.tmp.name) / 'figure.pptx'
        self.scene = {'objects': [
            {'type': 'petri_dish', 'id': 'dish', 'x': 1, 'y': 1, 'w': 3, 'h': 1},
            {'type': 'particle_cluster', 'id': 'particles', 'x': 1.5, 'y': 1.1, 'w': 1, 'h': .4, 'count': 3},
            {'type': 'polygon', 'id': 'coating', 'points': [[1, 1], [3, 1], [3, 2]],
             'fill': '#6699CC', 'line': None, 'opacity': .3},
            {'type': 'text', 'id': 'label', 'x': 1, 'y': 3, 'w': 4, 'h': .5, 'text': '竹材 — CS–Cin'}]}

    def test_both_renderers_mix_primitives_and_preserve_text(self):
        for renderer in (render, render_reference):
            with self.subTest(renderer=renderer.__module__):
                renderer(self.scene, self.out)
                shapes = list(Presentation(self.out).slides[0].shapes)
                self.assertEqual(sum(s.name.startswith('particles/') for s in shapes), 3)
                coating = next(s for s in shapes if s.name == 'coating')
                self.assertEqual(coating._element.xpath('.//a:alpha/@val'), ['30000'])
                self.assertEqual(next(s.text for s in shapes if s.name == 'label'), '竹材 — CS–Cin')
                self.assertTrue(all(s.shape_type != MSO_SHAPE_TYPE.PICTURE for s in shapes))

    def test_named_group_and_nested_opacity_survive_reopen(self):
        scene = {'objects': [{'type': 'group', 'id': 'sample', 'name': 'Coated sample',
                              'opacity': .5, 'objects': self.scene['objects']}]}
        render(scene, self.out)
        group = Presentation(self.out).slides[0].shapes[0]
        self.assertEqual(group.shape_type, MSO_SHAPE_TYPE.GROUP)
        self.assertEqual(group.name, 'Coated sample')
        coating = next(s for s in group.shapes if s.name == 'coating')
        self.assertEqual(coating._element.xpath('.//a:alpha/@val'), ['15000'])
        self.assertTrue(any(s.name == 'label' for s in group.shapes))

    def test_one_object_edit_preserves_other_objects(self):
        render(self.scene, self.out)
        original = {s.name: s._element.xml for s in Presentation(self.out).slides[0].shapes}
        changed = copy.deepcopy(self.scene)
        changed['objects'][2]['fill'] = '#11AA55'
        render(changed, self.out)
        updated = {s.name: s._element.xml for s in Presentation(self.out).slides[0].shapes}
        self.assertNotEqual(original.pop('coating'), updated.pop('coating'))
        self.assertEqual(original, updated)

    def test_invalid_input_fails_before_replacing_output(self):
        render(self.scene, self.out)
        original = self.out.read_bytes()
        for field, value in [('opactiy', .4), ('opacity', 1.3), ('w', -1), ('rotation', float('nan'))]:
            with self.subTest(field=field):
                scene = {'objects': [{'type': 'rect', 'x': 1, 'y': 1, 'w': 1, 'h': 1, field: value}]}
                with self.assertRaises(ValueError):
                    render(scene, self.out)
                self.assertEqual(original, self.out.read_bytes())

    def test_duplicate_ids_are_rejected_across_groups(self):
        scene = {'objects': [{'type': 'group', 'id': 'dish', 'objects': self.scene['objects']}]}
        with self.assertRaisesRegex(ValueError, 'duplicate id'):
            render(scene, self.out)


if __name__ == '__main__':
    unittest.main()
