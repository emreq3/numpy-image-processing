import unittest
import numpy as np
from image_processing.box_blur import box_blur, box_blur_reference, box_blur_fast

METHODS = (box_blur_reference, box_blur, box_blur_fast)

class TestBoxBlur(unittest.TestCase):
    def test_hand_calculation(self):
        a = np.array([[10,20,30],[40,90,60],[70,80,50]],dtype=np.uint8)
        expected = np.array([[27,34,41],[47,50,52],[67,65,63]],dtype=np.uint8)
        for fn in METHODS:
            np.testing.assert_array_equal(fn(a,3),expected)

    def test_identity(self):
        a = np.arange(60,dtype=np.uint8).reshape(4,5,3)
        for fn in METHODS:
            np.testing.assert_array_equal(fn(a,1),a)

    def test_constant_image(self):
        a = np.full((4,5,3),255,dtype=np.uint8)
        for fn in METHODS:
            np.testing.assert_array_equal(fn(a,7),a)

    def test_methods_agree(self):
        rng = np.random.default_rng(42)
        for shape in ((1,1),(1,5),(6,1),(5,6),(5,6,3)):
            a = rng.integers(0,256,shape,dtype=np.uint8)
            before = a.copy()
            for k in (1,3,7,15):
                ref = box_blur_reference(a,k)
                for fn in METHODS:
                    result = fn(a,k)
                    np.testing.assert_array_equal(result,ref)
                    self.assertEqual(result.shape,a.shape)
                    self.assertEqual(result.dtype,np.uint8)
                np.testing.assert_array_equal(a,before)

    def test_rgb_channels_independent(self):
        a = np.random.default_rng(11).integers(0,256,(5,6,3),dtype=np.uint8)
        for fn in METHODS:
            np.testing.assert_array_equal(fn(a,3),np.stack([fn(a[:,:,c],3) for c in range(3)],axis=2))

    def test_invalid_kernel(self):
        a = np.zeros((2,2),dtype=np.uint8)
        for fn in METHODS:
            for k in (0,-3,2,3.0,True):
                with self.assertRaises(ValueError): fn(a,k)

    def test_invalid_image(self):
        for fn in METHODS:
            with self.assertRaises(TypeError): fn(np.zeros((3,3)),3)
            with self.assertRaises(ValueError): fn(np.zeros((3,3,4),dtype=np.uint8),3)
            with self.assertRaises(ValueError): fn(np.zeros((0,3),dtype=np.uint8),3)



class TestBoxBlurAdditional(unittest.TestCase):
    def test_large_kernels_and_numpy_integer(self):
        a = np.random.default_rng(17).integers(0, 256, (3, 4, 3), dtype=np.uint8)
        for k in (np.int8(15), np.int64(31), np.uint8(61)):
            ref = box_blur_reference(a, int(k))
            for fn in METHODS:
                np.testing.assert_array_equal(fn(a, k), ref)

    def test_edge_replication_changes_boundary(self):
        a = np.array([[0, 90], [180, 255]], dtype=np.uint8)
        # Explicit edge neighborhoods; each is divided once, with floor.
        expected = np.array([[88, 116], [146, 173]], dtype=np.uint8)
        for fn in METHODS:
            np.testing.assert_array_equal(fn(a, 3), expected)

    def test_single_pixel_large_kernel(self):
        for a in (np.array([[137]], dtype=np.uint8), np.array([[[0, 137, 255]]], dtype=np.uint8)):
            for fn in METHODS:
                np.testing.assert_array_equal(fn(a, 61), a)

    def test_no_intermediate_rounding(self):
        a = np.array([[0, 0, 2], [0, 0, 2], [2, 2, 2]], dtype=np.uint8)
        for fn in METHODS:
            self.assertEqual(int(fn(a, 3)[1, 1]), 10 // 9)

    def test_range_immutability_and_noncontiguous_input(self):
        a = np.random.default_rng(20).integers(0, 256, (5, 8, 3), dtype=np.uint8)[:, ::2]
        before = a.copy()
        for fn in METHODS:
            out = fn(a, 7)
            self.assertEqual(out.shape, a.shape)
            self.assertEqual(out.dtype, np.uint8)
            self.assertGreaterEqual(int(out.min()), int(a.min()))
            self.assertLessEqual(int(out.max()), int(a.max()))
            self.assertFalse(np.shares_memory(out, a))
            np.testing.assert_array_equal(a, before)

    def test_more_invalid_inputs(self):
        for fn in METHODS:
            for k in (np.bool_(True), -1, -2, 4, None):
                with self.assertRaises(ValueError): fn(np.zeros((2, 2), dtype=np.uint8), k)
            with self.assertRaises(TypeError): fn([[1]], 3)
            for shape in ((1,), (2, 2, 1), (1, 2, 3, 4), (2, 0)):
                with self.assertRaises(ValueError): fn(np.zeros(shape, dtype=np.uint8), 3)


if __name__ == "__main__":
    unittest.main()
