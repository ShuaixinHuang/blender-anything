"""Solver tests on made-up scenes with known answers. Run: python -m unittest discover tests -v

Each scene is marked the way a person marks one: about 1.5 px of hand error, a few plain mistakes, rough
starting guesses for a handful of points, and camera guesses that are off by half a metre and 15 degrees.
"""
import math, os, sys, unittest
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'skills', 'blender-anything', 'scripts'))
from solve_scene import Solver, cam_R, project, solve

SIZE, F = [720, 1280], 830.0


def look(pos, at, roll=0.0): d = np.array(at, float) - pos; return np.array([*pos, math.atan2(d[1], d[0]), math.atan2(d[2], math.hypot(d[0], d[1])), roll])


def film(points, cams, rng, noise=1.5, wrong=.02):
    obs = {n: {} for n in points}
    for k, c in cams.items():
        R = cam_R(c[3:])
        for n, X in points.items():
            if (R @ (np.array(X) - c[:3]))[2] < .3: continue
            p = project(F, .01, SIZE, c[:3], R, X)[0] + rng.normal(0, noise, 2)
            if 0 < p[0] < SIZE[0] and 0 < p[1] < SIZE[1]: obs[n][str(k)] = (p + (rng.normal(0, 60, 2) if rng.random() < wrong else 0)).tolist()
    return obs


def guesses(cams, rng, every): return {str(k): [*(c[:3] + rng.normal(0, .5, 3) * [1, 1, .3]), math.degrees(c[3]) + rng.normal(0, 15), math.degrees(c[4]) + rng.normal(0, 6)] for i, (k, c) in enumerate(cams.items()) if i % every == 0}


def errors(sol, truth):
    """Distance from the truth after a turn and a slide in plan. Where the world sits is arbitrary; its size is not."""
    n = list(sol['points']); A, B = np.array([sol['points'][k] for k in n]), np.array([truth[k] for k in n]); keep = np.ones(len(n), bool)
    for _ in range(5):
        a, b = A[keep, :2].mean(0), B[keep, :2].mean(0); U, _, Vt = np.linalg.svd((A[keep, :2] - a).T @ (B[keep, :2] - b)); R = U @ np.diag([1, np.linalg.det(U @ Vt)]) @ Vt; P = np.c_[(A[:, :2] - a) @ R + b, A[:, 2]]; e = np.linalg.norm(P - B, axis=1); keep = e <= np.quantile(e, .8)
    return dict(zip(n, e))


class SlopedGrid(unittest.TestCase):
    def test_shallow_ramp(self):
        """Eight half-metre tiles along a two-degree ramp rise by almost 14 cm."""
        a = math.radians(2)
        end = [4 * math.cos(a), 0, 1 + 4 * math.sin(a)]
        ramp = {'type': 'plane', 'points': [[0, 0, 1], end, [0, 2, 1]]}
        grid = {'surface': 'ramp', 'pitch': .5, 'obs': []}
        s = Solver({'image_size': SIZE, 'points': {}, 'surfaces': {'ramp': ramp}, 'grids': [grid]})
        N, D = s.S.planes(s.sx)
        joints = s.grid_xyz(N, D, s.gx, np.zeros(2, int), np.array([[8, 0], [8, 4]]))
        np.testing.assert_allclose(joints, [end, [end[0], 2, end[2]]], atol=1e-10, rtol=0)


class Room(unittest.TestCase):
    """Four walls, one of them slanted, panned from near the middle, scaled by floor tiles."""

    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(4); C = np.array([[0, 0], [-5.6, 0], [-5.6, -2.9], [0, -4.8]]); H = 3.3; W = ['north', 'west', 'south', 'east']; cls.truth, P = {}, {}
        for i, n in enumerate(W):
            a, b = C[i], C[(i + 1) % 4]; cls.truth[f'{n} corner top'] = np.array([*a, H]); P[f'{n} corner top'] = {'on': f'{W[i - 1]}+{n}+ceiling'}; cls.truth[f'{n} corner low'] = np.array([*a, 0.0]); P[f'{n} corner low'] = {'on': f'{W[i - 1]}+{n}+floor'}
            for j in range(26): t, z = rng.uniform(.1, .9), rng.uniform(.3, 2.9); cls.truth[f'{n} mark {j}'] = np.array([*(a + t * (b - a)), z]); P[f'{n} mark {j}'] = {'on': n}
        for j in range(40): cls.truth[f'thing {j}'] = np.array([rng.uniform(-5, -.6), rng.uniform(-3.0, -.4), rng.uniform(.3, 2.2)]); P[f'thing {j}'] = {}
        cams = {1 + 4 * k: look([-2.9 + 1.3 * math.cos(k * .37), -1.7 + .7 * math.sin(k * .61), 1.5 + .15 * math.sin(k)], [-2.9 + 4 * math.cos(.26 * k), -1.7 + 4 * math.sin(.26 * k), 1.5 + .5 * math.sin(k * .9)], rng.normal(0, .04)) for k in range(26)}
        for n, o in film(cls.truth, cams, rng).items(): P[n]['obs'] = o
        for n in list(P)[::3]: P[n]['init'] = (cls.truth[n] + rng.normal(0, .35, 3)).tolist()
        tiles = []
        for k, c in cams.items():
            R = cam_R(c[3:])
            for i in range(-9, 1):
                for j in range(-7, 1):
                    X = np.array([-.21 + .6 * i, -.13 + .6 * j, 0]); p = project(F, .01, SIZE, c[:3], R, X)[0]
                    if (R @ (X - c[:3]))[2] > .4 and 0 < p[0] < 720 and 0 < p[1] < 1280 and rng.random() < .25: tiles.append({'frame': k, 'i': i, 'j': j, 'px': (p + rng.normal(0, 1.5, 2)).tolist()})
        cls.sol = solve({'image_size': SIZE, 'focal_guess': 920, 'room': {'corners': [[0, 0], [-5, 0], [-5, -3.3], [0, -4.4]], 'names': W, 'height': 2.9}, 'points': {n: p for n, p in P.items() if p['obs']}, 'cameras': guesses(cams, rng, 4), 'grids': [{'surface': 'floor', 'pitch': .6, 'origin': [-.3, -.05], 'obs': tiles}]}, lambda *_: None); cls.cams = cams

    def test_every_camera_is_solved(self): self.assertEqual(len(self.sol['cameras']), len(self.cams))

    def test_points_are_within_two_centimetres(self): self.assertLess(np.median(list(errors(self.sol, self.truth).values())), .02)

    def test_room_size(self):
        C = np.array(self.sol['room']['corners']); L = [np.linalg.norm(C[(i + 1) % 4] - C[i]) for i in range(4)]; np.testing.assert_allclose(L, [5.6, 2.9, math.hypot(5.6, 1.9), 4.8], atol=.04); self.assertAlmostEqual(self.sol['room']['height'], 3.3, delta=.03)

    def test_stated_errors_are_honest(self):
        """Most points should lie within three of their own standard errors."""
        z = [e / max(.004, np.linalg.norm(self.sol['stderr'][n])) for n, e in errors(self.sol, self.truth).items()]; self.assertGreater(np.mean(np.array(z) < 3), .85)


class Street(unittest.TestCase):
    """Outdoors: ground, two facades, a sloped roof and loose objects; scale from one known door height."""

    def test_open_scene(self):
        rng = np.random.default_rng(11); roof = np.array([[0, 6, 4], [8, 6, 4], [8, 9, 6.0]]); T, P = {}, {}; add = lambda n, X, on: (T.__setitem__(n, np.array(X, float)), P.__setitem__(n, {'on': on}))
        for j in range(16): add(f'shop {j}', [rng.uniform(0, 8), 6, rng.uniform(.2, 3.9)], 'shop')
        for j in range(10): add(f'side {j}', [8 + .9 * (t := rng.uniform(0, 5)), 6 - t, rng.uniform(.2, 5)], 'side')
        for j in range(10): a, b = rng.uniform(0, 1, 2); add(f'roof {j}', roof[0] + a * (roof[1] - roof[0]) + b * (roof[2] - roof[1]), 'roof')
        for j in range(12): add(f'paving {j}', [rng.uniform(0, 8), rng.uniform(1, 5.5), 0], 'ground')
        for j in range(12): add(f'loose {j}', [rng.uniform(.5, 7.5), rng.uniform(2.5, 5.5), rng.uniform(.2, 2)], [])
        add('door top', [3, 6, 2.1], 'shop'); add('door foot', [3, 6, 0], 'shop+ground')
        cams = {1 + 3 * k: look([-1 + .55 * k, -2 + .6 * math.sin(k * .5), 1.6 + .05 * math.sin(k)], [3.5 + .12 * k, 6, 2.4 + .5 * math.sin(k * .8)], rng.normal(0, .03)) for k in range(18)}
        for n, o in film(T, cams, rng).items(): P[n]['obs'] = o
        for n in list(P)[::4]: P[n]['init'] = (T[n] + rng.normal(0, .6, 3)).tolist()
        s = solve({'image_size': SIZE, 'scale_hint': 3, 'surfaces': {'shop': {'type': 'vertical', 'from': [0, 6], 'to': [8, 6]}, 'side': {'type': 'vertical', 'from': [8, 6], 'to': [12, 1]}, 'roof': {'type': 'plane', 'points': [[0, 6, 3.5], [8, 6, 3.5], [8, 9, 5]]}}, 'points': P, 'cameras': guesses(cams, rng, 3), 'relations': [{'type': 'distance', 'points': ['door top', 'door foot'], 'value': 2.1, 'sigma': .005}]}, lambda *_: None)
        self.assertEqual(len(s['cameras']), len(cams)); self.assertLess(np.median(list(errors(s, T).values())), .05)
        n = np.array(s['surfaces']['roof']['normal']); t = np.cross(roof[1] - roof[0], roof[2] - roof[0]); self.assertGreater(abs(n @ t) / np.linalg.norm(t), math.cos(math.radians(1.5)))


class NoSurfaces(unittest.TestCase):
    """A lone object filmed while walking round it: nothing but free points and one known length."""

    def test_orbit(self):
        rng = np.random.default_rng(2); T = {f'p{j}': rng.uniform([-.6, -.4, .1], [.6, .4, 1.2]) for j in range(40)}; cams = {1 + 2 * k: look([2.2 * math.cos(k * .3), 2.2 * math.sin(k * .3), 1.2 + .3 * math.sin(k * .7)], [0, 0, .6]) for k in range(20)}; P = {n: {'obs': o} for n, o in film(T, cams, rng).items()}
        for n in list(P)[::4]: P[n]['init'] = (T[n] + rng.normal(0, .08, 3)).tolist()
        s = solve({'image_size': SIZE, 'points': P, 'cameras': guesses(cams, rng, 4), 'relations': [{'type': 'distance', 'points': ['p0', 'p1'], 'value': float(np.linalg.norm(T['p0'] - T['p1'])), 'sigma': .002}]}, lambda *_: None)
        # no surface pins the world down, so compare shapes: distances between points
        n = sorted(s['points']); A, B = np.array([s['points'][k] for k in n]), np.array([T[k] for k in n]); d = lambda X: np.linalg.norm(X[:, None] - X[None], axis=-1); self.assertEqual(len(s['cameras']), len(cams)); self.assertLess(np.median(np.abs(d(A) - d(B))), .015)


if __name__ == '__main__': unittest.main()
