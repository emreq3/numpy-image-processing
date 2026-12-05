"""Yalnızca NumPy ile eşit ağırlıklı kutu filtresi; edge padding."""
import numpy as np


def _prepare(img, k):
    if not isinstance(k, (int, np.integer)) or isinstance(k, (bool, np.bool_)) or k < 1 or k % 2 == 0:
        raise ValueError('k pozitif tek tam sayı olmalıdır.')
    if not isinstance(img, np.ndarray) or img.dtype != np.uint8:
        raise TypeError('Girdi uint8 NumPy dizisi olmalıdır.')
    if img.ndim not in (2, 3) or (img.ndim == 3 and img.shape[2] != 3) or any(s == 0 for s in img.shape):
        raise ValueError('Girdi H×W (gri) veya H×W×3 (RGB) olmalıdır.')
    p = int(k) // 2
    padding = ((p, p), (p, p)) + (((0, 0),) if img.ndim == 3 else ())
    return np.pad(img, padding, mode='edge')


def box_blur_reference(img, k=3):
    """Öğretici sürüm: her pikselde pencere toplamı (kanallar bağımsız)."""
    P = _prepare(img, k)
    k = int(k)
    H, W = img.shape[:2]
    out = np.empty_like(img)
    for x in range(H):
        for y in range(W):
            out[x, y] = P[x:x+k, y:y+k].sum(axis=(0, 1), dtype=np.int64) // (k*k)
    return out


def box_blur(img, k=3):
    """Slicing: k² adet tam görüntü dilimini toplar."""
    P = _prepare(img, k)
    k = int(k)
    H, W = img.shape[:2]
    total = np.zeros(img.shape, dtype=np.int64)
    for i in range(k):
        for j in range(k):
            total += P[i:i+H, j:j+W]
    return (total // (k*k)).astype(np.uint8)


def _window_sum(a, k, axis):
    """Prefix toplamlarının farkıyla kayan pencere toplamı."""
    prefix = np.cumsum(a, axis=axis, dtype=np.int64)
    shape = list(prefix.shape)
    shape[axis] = 1
    prefix = np.concatenate((np.zeros(shape, dtype=np.int64), prefix), axis=axis)
    lo = [slice(None)] * a.ndim
    hi = lo.copy()
    lo[axis] = slice(None, -k)
    hi[axis] = slice(k, None)
    return prefix[tuple(hi)] - prefix[tuple(lo)]


def box_blur_fast(img, k=3):
    """Ayrılabilir pencere toplamı: büyük kernel için aynı Box Blur."""
    P = _prepare(img, k)
    k = int(k)
    total = _window_sum(_window_sum(P, k, axis=1), k, axis=0)
    return (total // (k*k)).astype(np.uint8)
