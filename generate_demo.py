"""Generate transparent, reproducible demonstration images and measurements."""
from pathlib import Path
import json
import sys
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'src'))
from modules.eyad_saad.algorithms import process


def mse(a, b):
    return float(np.mean((a.astype(float) - b.astype(float)) ** 2))


def main():
    folder = ROOT / 'demo'
    image = np.array(Image.open(folder / 'shalaby_original.jpg').convert('RGB'))
    # Every degradation is artificial and explicitly labeled in the presentation.
    dark = np.rint(255 * (image.astype(float) / 255) ** 2).astype(np.uint8)
    flat = np.rint(60 + image.astype(float) * 0.5).astype(np.uint8)
    noisy = image.copy()
    rng = np.random.default_rng(42)
    mask = rng.random(image.shape[:2])
    noisy[mask < 0.025] = 0
    noisy[mask > 0.975] = 255
    restored = process(noisy, 'Median denoising', size=3)
    gamma = process(dark, 'Gamma correction', gamma=0.5)
    contrast = process(flat, 'Contrast stretching', low=0, high=100)
    images = {
        '01_dark_input.png': dark,
        '02_gamma_result.png': gamma,
        '03_low_contrast_input.png': flat,
        '04_contrast_result.png': contrast,
        '05_salt_pepper_input.png': noisy,
        '06_median_result.png': restored,
        '07_gaussian_result.png': process(noisy, 'Gaussian smoothing', sigma=1),
        '08_unsharp_result.png': process(image, 'Unsharp masking', sigma=1, amount=0.8),
    }
    for name, data in images.items():
        Image.fromarray(data).save(folder / name)
    # Quantitative claims are limited to controlled experiments with a known reference.
    metrics = {
        'seed': 42,
        'shape': list(image.shape),
        'mse_definition': 'Mean squared error over all RGB values, 0-255 scale; lower is closer to the original.',
        'noise_input_mse': mse(image, noisy),
        'median_result_mse': mse(image, restored),
        'gaussian_result_mse': mse(image, images['07_gaussian_result.png']),
        'dark_input_mse': mse(image, dark),
        'gamma_result_mse': mse(image, gamma),
        'gamma_caveat': 'The dark input was generated with exponent 2. Gamma 0.5 approximately reverses this known degradation; integer rounding loses some information. This is not a claim about arbitrary dark photos.',
    }
    (folder / 'metrics.json').write_text(json.dumps(metrics, indent=2), encoding='utf-8')
    print(json.dumps(metrics, indent=2))


if __name__ == '__main__':
    main()
