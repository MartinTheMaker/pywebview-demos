import unittest
from math import hypot

from threejs.main import API as Spiral
from werkbank.main import API as Werkbank


class DemoTests(unittest.TestCase):
    def test_calculator(self):
        api = Werkbank()
        for op, expected in [("add", 9), ("subtract", 3), ("multiply", 18), ("divide", 2)]:
            with self.subTest(operation=op):
                self.assertEqual(api.calculate("6", "3", op), expected)

    def test_invalid_calculations(self):
        for args in [(1, 0, "divide"), ("nan", 2), (1, 2, "unknown")]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                Werkbank().calculate(*args)

    def test_five_rays(self):
        points = Spiral().spiral(50, 144)
        self.assertEqual(len(points), 50)
        self.assertEqual(points[0], [0, 0, 0.24])
        for x, y, _ in points[5::5]:
            self.assertAlmostEqual(y, 0)
            self.assertGreater(x, 0)
            self.assertLess(hypot(x, y), 1)

    def test_invalid_spiral(self):
        for args in [(49, 130), (1501, 130), (100, 119), (100, 151)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                Spiral().spiral(*args)
