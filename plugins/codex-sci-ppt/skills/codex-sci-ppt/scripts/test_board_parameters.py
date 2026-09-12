#!/usr/bin/env python3
import math
import random
import tempfile
import unittest
from pathlib import Path

from pptx import Presentation
from render_bamboo_board import board_geometry, render, sample_bundles


class BoardParameters(unittest.TestCase):
    def test_physical_dimensions_drive_shape_ratios(self):
        default = board_geometry({})
        custom = board_geometry({'physical_cm': {'length': 3, 'width': 2, 'thickness': 1}})
        end = custom['front']
        self.assertAlmostEqual(math.dist(end[0], end[1]) / math.dist(end[0], end[3]), 2)
        self.assertAlmostEqual(math.dist(custom['top'][0], custom['top'][3]) /
                               math.dist(default['top'][0], default['top'][3]), 3 / 5)

    def test_uniform_scaling_preserves_count_and_relative_positions(self):
        reference = sample_bundles(random.Random(99), board_geometry({'x': 0, 'y': 0})['front'], 9)
        with tempfile.TemporaryDirectory() as td:
            for scale in (.25, .5, 1, 2):
                cfg = {'x': 0, 'y': 0, 'scale': scale}
                bundles = sample_bundles(random.Random(99), board_geometry(cfg)['front'], 9)
                for expected, actual in zip(reference, bundles):
                    for p, q in zip(expected[0], actual[0]):
                        self.assertAlmostEqual(p * scale, q)
                    self.assertAlmostEqual(expected[1] * scale, actual[1])
                out = Path(td) / f'board-{scale}.pptx'
                _, count = render(cfg, out)
                self.assertEqual(count, 9)
                self.assertEqual(len(Presentation(out).slides), 1)

    def test_small_requested_count_is_valid(self):
        with tempfile.TemporaryDirectory() as td:
            for count in (0, 1, 5):
                _, actual = render({'vascular_bundle_count': count}, Path(td) / f'{count}.pptx')
                self.assertEqual(actual, count)

    def test_invalid_dimensions_and_counts_fail(self):
        for cfg in ({'scale': 0}, {'physical_cm': {'thickness': -1}}, {'physical_cm': {'length': float('nan')}}):
            with self.assertRaises(ValueError):
                board_geometry(cfg)
        with self.assertRaises(ValueError):
            sample_bundles(random.Random(1), board_geometry({})['front'], -1)


if __name__ == '__main__':
    unittest.main()
