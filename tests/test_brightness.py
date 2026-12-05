import unittest
import numpy as np
from image_processing import adjust_brightness


class TestBrightness(unittest.TestCase):
    def setUp(self):
        self.image = np.array([[[0, 20, 240], [255, 100, 50]]], dtype=np.uint8)

    def test_clipping_and_overflow(self):
        np.testing.assert_array_equal(adjust_brightness(self.image, 50), [[[50, 70, 255], [255, 150, 100]]])
        self.assertEqual(int((np.array([240], dtype=np.uint8) + np.uint8(50))[0]), 34)
        self.assertEqual(int(adjust_brightness(np.array([[240]], dtype=np.uint8), 50)[0, 0]), 255)

    def test_underflow(self):
        np.testing.assert_array_equal(adjust_brightness(self.image, -50), [[[0, 0, 190], [205, 50, 0]]])

    def test_identity(self):
        np.testing.assert_array_equal(adjust_brightness(self.image, 0), self.image)

    def test_shape_dtype_immutability(self):
        before = self.image.copy()
        for beta in (-255, -50, 0, 50, 255):
            out = adjust_brightness(self.image, beta)
            self.assertEqual(out.shape, self.image.shape)
            self.assertEqual(out.dtype, np.uint8)
            self.assertFalse(np.shares_memory(out, self.image))
        np.testing.assert_array_equal(self.image, before)

    def test_extreme_values(self):
        for beta in (256, 32767, 32768, 10**100, np.iinfo(np.int64).max, np.uint64(2**64-1)):
            np.testing.assert_array_equal(adjust_brightness(self.image, beta), np.full_like(self.image, 255))
        for beta in (-256, -32768, -10**100, np.iinfo(np.int64).min):
            np.testing.assert_array_equal(adjust_brightness(self.image, beta), np.zeros_like(self.image))

    def test_grayscale(self):
        np.testing.assert_array_equal(adjust_brightness(np.array([[20, 240]], dtype=np.uint8), 50), [[70, 255]])

    def test_invalid_adjustment(self):
        for value in (True, np.bool_(False), 2.5, '50', None):
            with self.subTest(value=value), self.assertRaises(TypeError):
                adjust_brightness(self.image, value)

    def test_invalid_input(self):
        for image in ([1], np.zeros((2, 2), dtype=float)):
            with self.assertRaises(TypeError): adjust_brightness(image, 50)
        for shape in ((0, 3), (3,), (2, 2, 4), (1, 2, 3, 4)):
            with self.assertRaises(ValueError): adjust_brightness(np.zeros(shape, dtype=np.uint8), 50)
