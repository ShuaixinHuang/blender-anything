"""The sample scenes in examples/ must keep solving to their known answers."""
import json, os, sys, unittest
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'skills', 'blender-anything', 'scripts')]
from solve_scene import solve
from test_solver import errors


class Examples(unittest.TestCase):
    def check(self, name, limit):
        read = lambda f: json.load(open(os.path.join(HERE, '..', 'examples', name, f), encoding='utf-8')); truth = read('truth.json'); s = solve(read('scene.json'), lambda *_: None); e = list(errors(s, truth['points']).values())
        self.assertEqual(len(s['cameras']), len(truth['cameras'])); self.assertLess(np.median(e), limit); self.assertLess(abs(s['f'] / truth['focal'] - 1), .02); return s, truth

    def test_night_room(self): s, t = self.check('night-room', .02); self.assertAlmostEqual(s['room']['height'], t['room']['height'], delta=.03)

    def test_courtyard(self): self.check('courtyard', .04)


if __name__ == '__main__': unittest.main()
