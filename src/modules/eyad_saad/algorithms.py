"""All image processing uses NumPy only. Float inputs must be in [0, 1]."""
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view


def _decode(image):
    a = np.asarray(image)
    if a.size == 0 or a.ndim not in (2, 3):
        raise ValueError('Use a nonempty grayscale, RGB or RGBA image.')
    if a.ndim == 3 and a.shape[-1] not in (3, 4):
        raise ValueError('Only RGB and RGBA channel layouts are supported.')
    if a.dtype not in (np.dtype('uint8'), np.dtype('uint16')) and a.dtype.kind != 'f':
        raise ValueError('Use uint8, uint16, or a normalized floating-point image.')
    scale = float(np.iinfo(a.dtype).max) if a.dtype.kind == 'u' else 1.0
    f = a.astype(np.float64) / scale
    if not np.all(np.isfinite(f)) or np.any((f < 0) | (f > 1)):
        raise ValueError('Float image values must be finite and between 0 and 1.')
    alpha = a[..., 3:].copy() if a.ndim == 3 and a.shape[-1] == 4 else None
    return (f[..., :3] if alpha is not None else f), a.dtype, scale, alpha


def _encode(f, dtype, scale, alpha):
    out = np.clip(f, 0, 1) * scale
    if dtype.kind == 'u':
        # Round half upward; epsilon absorbs binary error around exact half steps.
        out = np.floor(out + 0.5 + 1e-10)
    out = out.astype(dtype)
    return np.concatenate((out, alpha), axis=-1) if alpha is not None else out


def _positive(value, name):
    value = float(value)
    if not np.isfinite(value) or value <= 0:
        raise ValueError(name + ' must be finite and positive.')
    return value


def _blur(f, sigma):
    """Separable Gaussian filtering; symmetric padding, no color mixing."""
    sigma = _positive(sigma, 'Sigma')
    if sigma > 10:
        raise ValueError('Sigma must be at most 10.')
    radius = max(1, int(np.ceil(3 * sigma)))
    x = np.arange(-radius, radius + 1, dtype=float)
    kernel = np.exp(-(x*x) / (2 * sigma*sigma))
    kernel /= kernel.sum()
    out = f.copy()
    for axis in (0, 1):
        padding = [(0, 0)] * f.ndim
        padding[axis] = (radius, radius)
        padded = np.pad(out, padding, mode='symmetric')
        result = np.zeros_like(out)
        for i, weight in enumerate(kernel):
            region = [slice(None)] * f.ndim
            region[axis] = slice(i, i + out.shape[axis])
            result += weight * padded[tuple(region)]
        out = result
    return out


def process(image, operation, **params):
    """Preserve input shape, dtype and alpha; never modify the input array."""
    f, dtype, scale, alpha = _decode(image)
    if operation == 'Gamma correction':
        gamma = _positive(params.get('gamma', 0.7), 'Gamma')
        out = f ** gamma
    elif operation == 'Contrast stretching':
        low = float(params.get('low', 1))
        high = float(params.get('high', 99))
        if not (0 <= low < high <= 100):
            raise ValueError('Percentiles must satisfy 0 <= low < high <= 100.')
        # A single shared mapping across RGB channels, not separate channel stretches.
        a, b = np.percentile(f, [low, high])
        out = (f-a)/(b-a) if b > a else f.copy()
    elif operation == 'Gaussian smoothing':
        out = _blur(f, params.get('sigma', 1))
    elif operation == 'Median denoising':
        size = params.get('size', 3)
        if isinstance(size, bool) or int(size) != size or size not in (3, 5, 7):
            raise ValueError('Median window size must be 3, 5 or 7.')
        size = int(size)
        radius = size // 2
        padding = [(radius, radius), (radius, radius)] + ([(0, 0)] if f.ndim == 3 else [])
        padded = np.pad(f, padding, mode='symmetric')
        out = np.empty_like(f)
        # Process strips so a large RGB image does not require a huge median buffer.
        for start in range(0, f.shape[0], 32):
            stop = min(start + 32, f.shape[0])
            windows = sliding_window_view(padded[start:stop+2*radius], (size, size), axis=(0, 1))
            out[start:stop] = np.median(windows, axis=(-2, -1))
    elif operation == 'Unsharp masking':
        amount = float(params.get('amount', 1))
        if not np.isfinite(amount) or not 0 <= amount <= 3:
            raise ValueError('Sharpening amount must be between 0 and 3.')
        blurred = _blur(f, params.get('sigma', 1))
        out = f + amount * (f - blurred)
    else:
        raise ValueError('Unknown operation: ' + str(operation))
    return _encode(out, dtype, scale, alpha)
