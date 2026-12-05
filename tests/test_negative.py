import unittest
import numpy as np
from image_processing import negative, negatif_yap


class TestNegative(unittest.TestCase):
    def test_black_white_intermediate(self):
        image = np.array([[0, 255, 100, 200]], dtype=np.uint8)
        np.testing.assert_array_equal(negative(image), [[255, 0, 155, 55]])

    def test_channels_independent(self):
        image = np.array([[[0, 100, 255], [20, 200, 50]]], dtype=np.uint8)
        np.testing.assert_array_equal(negative(image), [[[255, 155, 0], [235, 55, 205]]])

    def test_double_negative(self):
        rng = np.random.default_rng(42)
        for shape in ((1, 1), (7, 9), (7, 9, 3)):
            image = rng.integers(0, 256, shape, dtype=np.uint8)
            np.testing.assert_array_equal(negative(negative(image)), image)

    def test_shape_dtype_immutability(self):
        image = np.arange(60, dtype=np.uint8).reshape(4, 5, 3)
        before = image.copy()
        out = negative(image)
        self.assertEqual(out.shape, image.shape)
        self.assertEqual(out.dtype, np.uint8)
        self.assertFalse(np.shares_memory(out, image))
        np.testing.assert_array_equal(image, before)

    def test_original_alias(self):
        self.assertIs(negatif_yap, negative)

    def test_invalid_input(self):
        with self.assertRaises(TypeError): negative(np.zeros((2, 2), dtype=float))
        for shape in ((3,), (0, 2), (2, 2, 4)):
            with self.assertRaises(ValueError): negative(np.zeros(shape, dtype=np.uint8))
