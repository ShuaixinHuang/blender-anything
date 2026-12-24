"""Recover a camera from known ground tiles without any named point observations."""
import math, os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'skills', 'blender-anything', 'scripts'))
from solve_scene import solve


class GridOnly(unittest.TestCase):
    def test_tile_joints_alone_recover_camera_height(self):
        # A 2 m high camera looks north and down 45 degrees. Tile pitch is 50 cm.
        obs = []
        for i in range(-2, 3):
            for j in range(3, 7):
                x, y = i * .5, j * .5
                px = [640 + 800 * math.sqrt(2) * x / (y + 2), 360 + 800 * (2 - y) / (y + 2)]
                obs.append({'frame': 1, 'i': i, 'j': j, 'px': px})
        cfg = {'image_size': [1280, 720], 'focal_guess': 800, 'points': {},
               'cameras': {'1': [0, 0, 1.8, 90, -42]},
               'grids': [{'pitch': .5, 'origin': [0, 0], 'obs': obs}]}
        result = solve(cfg, lambda *_: None)
        cam = result['cameras']['1']
        self.assertAlmostEqual(cam['pos'][2], 2, delta=.01)
        self.assertEqual(cam['n_marks'], len(obs))
        self.assertLess(cam['median_px'], .1)
        self.assertLess(result['p90_px'], .1)
        self.assertEqual(result['points'], {})


if __name__ == '__main__': unittest.main()
