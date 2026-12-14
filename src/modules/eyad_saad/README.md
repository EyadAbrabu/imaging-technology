# Imaging Technology — Eyad Wael Mohamed Saad

Personal capstone module for SRH ImageViewer v2. Display name: **Imaging Technology**.

## Transformations

- Gamma correction: normalize to [0,1], raise each channel to gamma, then scale back. Gamma below 1 brightens.
- Contrast stretching: map shared RGB intensity percentiles to the full output range, clipping extremes.
- Gaussian smoothing: separable normalized Gaussian filtering with symmetric borders.
- Median denoising: channel-wise 3×3, 5×5 or 7×7 median filtering in strips.
- Unsharp masking: add a scaled difference between the input and its Gaussian blur.

All processing calculations use NumPy only. Image loading uses imageio and controls use the host's PySide6. Inputs can be grayscale, RGB or RGBA, with uint8, uint16 or normalized floating-point values. Shape, dtype and alpha are preserved; the original is not modified.

## Installation and demo

Keep this folder at `src/modules/eyad_saad`. Start the application from `src`, select **Imaging Technology**, and load an image. Each Apply starts from the loaded original, following the host's behavior.

For an artificially dark image generated as x², try gamma 0.5. For salt-and-pepper noise, try a 3×3 median window. Do not apply a median filter to an otherwise clean image and claim noise recovery. Larger filters remove fine detail; sharpening can amplify noise or produce halos; contrast stretching clips extremes; channel-wise gamma can shift colors.

## Verification

Numerical checks cover independent median and Gaussian references, identities, constant images and 75 shape/dtype/alpha cases. The real host manager discovered this module and all five control actions passed, including preserving the stored original and recreating controls. Full viewer construction, image layers and module switching were also checked with Windows graphics before the folder was personalized; discovery and all five controls were checked again after personalization.

No changes outside this personal module folder are required.
