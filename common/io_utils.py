"""Image loading and lossless result saving, adapted from original io_utils.py."""
from pathlib import Path
import numpy as np
from PIL import Image


def load_image(path: str | Path) -> np.ndarray:
    """Read an image as an H×W×3 RGB uint8 array."""
    with Image.open(path) as image:
        return np.array(image.convert("RGB"))


def save_image(array: np.ndarray, path: str | Path) -> None:
    """Save an array, creating its destination directory if needed."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(array).save(path)


gorsel_yukle = load_image
gorsel_kaydet = save_image
