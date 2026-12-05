"""Shared input contract for uint8 grayscale and RGB images."""
import numpy as np


def validate_image(image):
    if not isinstance(image, np.ndarray) or image.dtype != np.uint8:
        raise TypeError("Input must be a uint8 NumPy array.")
    if image.ndim not in (2, 3) or (image.ndim == 3 and image.shape[2] != 3) or any(s == 0 for s in image.shape):
        raise ValueError("Input must be nonempty H×W or H×W×3.")
