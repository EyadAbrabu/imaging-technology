# Imaging Technology

NumPy image enhancement demonstrated with Shalaby's photo.

By Eyad Wael Mohamed Saad · [EyadAbrabu](https://github.com/EyadAbrabu)

## Demonstration

![Original, artificially noisy input and median-filter result](demo/denoising_comparison.jpg)

## Features

- Gamma correction for nonlinear intensity adjustment.
- Percentile contrast stretching.
- Separable Gaussian smoothing.
- Median filtering for salt-and-pepper noise.
- Unsharp masking to emphasize existing image detail.

All transformation calculations use NumPy. Pillow/imageio load or save images; Matplotlib displays results; PySide6 provides the course application controls.

## Google Colab

1. Download this repository using Code > Download ZIP, keeping it zipped.
2. Open `Imaging_Technology.ipynb` in Google Colab.
3. Run all cells. When prompted, upload the downloaded repository ZIP.
4. Scroll to the final controls to select an input, operation and parameters.

The notebook generates labeled darkened, low-contrast and noisy copies of the supplied photo. These are controlled experiments, not claims about the original camera image.

## Presentation

See [presentation notes and likely questions](PRESENTATION.md) for the ten-minute oral presentation.

## Local demonstration

```bash
python -m pip install -r requirements.txt
python generate_demo.py
```

Generated results and mean squared error measurements are saved to `demo/`. Lower MSE means closer to the known original in this experiment; it is not a complete measure of visual quality. Gamma 0.5 reverses the particular exponent-2 test darkening approximately; it is not a universal setting for dark photographs.

## Course application module

Copy `src/modules/eyad_saad` into the shared SRH ImageViewer application's `src/modules/` directory, then select **Imaging Technology**. The course host and installation instructions come from [Joel's course repository](https://github.com/guijoe/srh-image-viewer-v2). The host source is not redistributed here. It additionally needs its course dependencies, including imageio and PySide6.

The entry point is `eyad_saad_module.py`; the NumPy implementations are in `algorithms.py`. Only this personal module folder is intended for the course pull request. This profile repository is separate from the required course submission.

## Limitations

Gamma may shift RGB colors; contrast stretching clips extremes; smoothing and median filtering remove fine detail; strong unsharp masking can amplify noise and produce halos. Supported arrays are grayscale, RGB or RGBA; uint8, uint16 or normalized floats. Alpha and the input array are preserved.

## Validation

Numerical tests checked independent median and Gaussian references, identities, constants and 75 shape/dtype/alpha cases. The real host manager discovered the module and all five controls were exercised. The notebook code and interactive handlers were checked locally with the Colab upload interaction adapted.

## Acknowledgments

Developed for the Imaging Technologies capstone taught by Joel Dokmegang. The viewer integration follows the course interface and project structure. Shalaby's photo was supplied for the demonstration. Development and presentation preparation were assisted by OpenAI Codex.
