"""Known wall spacing on a survey grid, far from the origin."""
import contextlib, io, os, struct, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'skills', 'blender-anything', 'scripts'))
import scan


class SurveyCoordinates(unittest.TestCase):
    def test_prepare_preserves_wall_spacing_before_recentering(self):
        # Two 2 m squares facing each other. At this northing a float32 step is 25 cm.
        vertices = [(500000 + x, 4000000 + y, z) for y in (0, 2.70)
                    for x, z in ((0, 0), (0, 2), (2, 2), (2, 0))]
        faces = [(0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6)]
        for fmt in ('obj', 'ascii', 'binary_little_endian', 'binary_big_endian'):
            with self.subTest(fmt=fmt), tempfile.TemporaryDirectory() as folder:
                path = os.path.join(folder, 'walls.obj' if fmt == 'obj' else 'walls.ply')
                if fmt == 'obj':
                    with open(path, 'w') as f:
                        for x, y, z in vertices: print('v', x, y, z, file=f)
                        for a, b, c in faces: print('f', a + 1, b + 1, c + 1, file=f)
                else:
                    with open(path, 'wb') as f:
                        f.write((f'ply\nformat {fmt} 1.0\nelement vertex 8\nproperty double x\n'
                                 'property double y\nproperty double z\nelement face 4\n'
                                 'property list uchar int vertex_indices\nend_header\n').encode())
                        if fmt == 'ascii':
                            for v in vertices: f.write(('%s %s %s\n' % v).encode())
                            for q in faces: f.write(('3 %s %s %s\n' % q).encode())
                        else:
                            endian = '<' if fmt == 'binary_little_endian' else '>'
                            for v in vertices: f.write(struct.pack(endian + '3d', *v))
                            for q in faces: f.write(struct.pack(endian + 'B3i', 3, *q))
                with contextlib.redirect_stdout(io.StringIO()):
                    scan.main(['prepare', path, folder, '--up', 'z', '--voxel', '.06'])
                distances = scan.load(os.path.join(folder, 'scan.json'))['distances']
                self.assertEqual(len(distances), 1)
                self.assertAlmostEqual(distances[0]['value'], 2.70, delta=.001)


if __name__ == '__main__': unittest.main()
