"""Negative transformation extracted from the original main.py."""
import numpy as np
from .validation import validate_image


def negative(img: np.ndarray) -> np.ndarray:
    """Her piksel değerini 255'ten çıkararak negatif filtre uygular."""
    validate_image(img)
    return 255 - img


# Preserve the original public function name.
negatif_yap = negative
