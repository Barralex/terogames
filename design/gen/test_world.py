"""Tests of the fish schools in world.py: python -m unittest discover design/gen"""
import unittest

import numpy as np

import world as W


class FishTest(unittest.TestCase):
    def test_same_draws_as_the_merged_school(self):
        """fish_swim() must leave rng where fish_school() did, or every later random draw of the board shifts."""
        a, b = np.random.default_rng(29), np.random.default_rng(29)
        W.fish_school(20, a, spread=(300, 86), size=20)
        W.fish_swim(20, b, spread=(300, 86), size=20)
        self.assertEqual(a.random(), b.random())

    def test_one_group_per_fish_with_its_tail(self):
        out = W.fish_swim(13, np.random.default_rng(1))
        self.assertEqual(out.count('class="fyt"'), 13)
        self.assertEqual(out.count(f'd="{W.FISH_BODY}"'), 13)
        for k in range(W.FISH_KINDS):
            self.assertIn(f'class="fy fy{k}"', out)
            self.assertIn(f'.fy{k}' if k else '.fy{', W.FISH_CSS)

    def test_still_pose_is_the_drawing(self):
        """No transform on the animated groups themselves: the canvas and reduced motion see the fish straight."""
        out = W.fish_swim(5, np.random.default_rng(2))
        self.assertNotIn('class="fy fy0" transform', out)
        self.assertNotIn('class="fyt" transform', out)

    def test_bad_counts_draw_nothing(self):
        for n in (0, -3, None, 'x', 2.9):
            want = 2 if n == 2.9 else 0
            self.assertEqual(W.fish_swim(n, np.random.default_rng(3)).count('class="fyt"'), want)
            self.assertEqual(len(W.school(n, np.random.default_rng(3))), want)

    def test_merged_school_unchanged(self):
        d = W.fish_school(1, np.random.default_rng(5), size=10)
        self.assertTrue(d.startswith('M') and d.endswith('Z'))
        self.assertEqual(d.count('M'), 2)


if __name__ == '__main__':
    unittest.main()
