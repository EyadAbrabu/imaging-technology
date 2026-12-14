# Imaging Technology: 10-minute oral presentation

Eyad Wael Mohamed Saad

## 1. Introduction — 45 seconds

“This project implements five image-processing transformations using NumPy and integrates them into the shared ImageViewer. I used Shalaby's photo because the fur, whiskers and dark background make both improvements and loss of detail visible.”

Show the original. Distinguish the supplied photo from the artificially degraded demonstration inputs. Do not suggest the camera originally produced the noisy version.

## 2. What the module does — 45 seconds

List gamma correction, contrast stretching, Gaussian smoothing, median filtering and unsharp masking. Explain that you will discuss gamma and median filtering in detail. Image loading uses a library; transformation calculations use NumPy only.

## 3. Gamma correction — 90 seconds

“For an 8-bit image, I first divide the pixel values by 255. Then I compute y = x^gamma and scale back to 255. With this definition, a gamma below one brightens intermediate values; gamma above one darkens them. A normalized intensity of 0.25 becomes 0.5 when gamma is 0.5. Values zero and one remain unchanged.”

The implementation processes RGB channels independently. It is an intensity adjustment in the stored image encoding, not a physically calibrated exposure correction. It can shift colors. For uint16 the scale is 65535, not 255. Calculations use floating point before rounding and conversion back to the input type.

## 4. Gamma demonstration — 60 seconds

Load `01_dark_input.png`; apply gamma 0.5. Show the original reference separately. State: “I deliberately created this dark input by squaring normalized values. Gamma 0.5 is the inverse exponent, so this is a controlled restoration example. Rounding prevents perfect recovery.”

Use the MSE values recorded in `demo/metrics.json`. Lower error means closer to this known reference. This does not establish that gamma 0.5 is the best setting for arbitrary dark photographs.

## 5. Median filtering — 90 seconds

“Salt-and-pepper noise introduces isolated dark and bright pixels. For each pixel, I take a 3 by 3 neighborhood and find its median. For [10, 11, 12, 12, 13, 14, 14, 15, 255], the median is 13. The extreme value 255 barely affects it, whereas it raises the mean to about 39.6.”

The same operation is applied separately to color channels. Borders use symmetric padding. The implementation uses sliding NumPy windows in strips to limit temporary memory use. A 5 by 5 or 7 by 7 window suppresses more noise but removes more small details. Median filtering is nonlinear; it is not convolution.

## 6. Denoising evidence — 60 seconds

Load `05_salt_pepper_input.png`; apply median size 3. The input has a reproducible noise mask (seed 42), setting approximately 2.5% of pixel locations to black and 2.5% to white. Compare against Gaussian smoothing at sigma 1 and against the original. Report measured MSE rather than claiming general superiority. Fur texture can be lost even when overall MSE improves.

## 7. Other operations — 75 seconds

Contrast: “Find two input intensity percentiles and map them linearly to zero and one. Values outside the selected range are clipped. A constant image is returned unchanged to avoid division by zero.” A single mapping is shared by all RGB channels.

Gaussian: “A weighted neighborhood average gives more weight to closer pixels. I build a normalized Gaussian kernel with radius ceil(3*sigma), then filter horizontally and vertically.” This is separable and avoids a full 2D kernel calculation.

Unsharp: “Compute a blurred image B, then output I + amount*(I-B), clipping to the valid range.” Show whiskers without claiming invented detail. Excess sharpening creates halos or amplifies noise.

## 8. Integration, limitations and conclusion — 75 seconds

Show the module inside the application. Adjustable parameters, shared original, NumPy calculations, preserved shape/dtype/alpha. Each click starts from the original. All changes are confined to the new module directory.

“No transformation improves every image. The choice depends on the defect: gamma for dark intensity values, contrast stretching for a compressed range, median for impulse noise, Gaussian smoothing for local averaging, and unsharp masking for emphasizing existing detail.”

Reserve approximately 60 seconds for questions or a slow demo. The speaking sections total nine minutes.

## Likely questions

**Why normalize before gamma?** It gives a defined [0,1] input range, making the exponent behave consistently across image bit depths. Avoid normalizing by the maximum actually observed in each photo because that changes the mapping between images.

**Why float before arithmetic?** Unsigned integer arithmetic can overflow or wrap. Float calculations preserve intermediate values before clipping and rounding.

**Why not just multiply brightness?** Multiplication scales every value proportionally and may clip highlights. Gamma is nonlinear and changes relative tonal spacing.

**Can gamma recover a black region?** No. Zero raised to a positive exponent stays zero, and erased detail is not reconstructed.

**Why median rather than mean?** Median is robust to isolated extreme values. It is not always best for Gaussian noise or detailed textures.

**What does sigma change?** It controls the width of Gaussian weights. Larger sigma averages across a wider neighborhood and causes more blur.

**Does sharpening restore focus?** No. Unsharp masking emphasizes existing intensity transitions and can create artifacts.

**How is improvement measured?** MSE against the original in controlled experiments; side-by-side detail inspection for visual effects. MSE does not measure every aspect of human perception.

**Did you implement the algorithms yourself?** Describe the actual development process and assistance used accurately, in accordance with course rules. Be ready to walk through `algorithms.py`; do not claim work or understanding you cannot demonstrate.
