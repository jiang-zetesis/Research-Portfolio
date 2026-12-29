# Reproducing a single-slit diffraction measurement

## Question
Does the Fraunhofer model describe the smartphone measurement in Fig. 3(b) of
Díaz-Melián et al. ([arXiv:1811.09546](https://arxiv.org/abs/1811.09546)),
and what slit width does a fit give compared with the stated 140 µm?

## Method
- Model: I(θ) = I₀ (sin β / β)², β = πa sin θ / λ, with λ = 532 nm, L = 7 m
- Reproduction: theory curve, compared with points digitized from Fig. 3(b)
- My extension: fit a, inspect residuals, and test how averaging over a finite
  sensor width changes the result (1-D approximation; the widths are assumptions)

## Run
    pip install -r requirements.txt
    python diffraction.py
    python diffraction.py data/fig3b.csv

## Results
![theory](figures/theory.png)

![fit](figures/fit.png)

**Result.** Ignoring the sensor width, the fitted slit width is 141.9 ± 3.4 µm,
consistent with the 140 µm stated in the paper.

The largest residuals (up to about 290 lux) are near the central peak. The
pattern is steep there, so small position errors could contribute, but these
data cannot identify the cause.

Assumed sensor widths of 0–6 mm give slit widths of 141.9–144.1 µm with nearly
identical RMSE, so the data cannot determine the sensor width.

## Limitations
- 25 points were extracted from a screenshot of Fig. 3(b) by script (marker pixel positions) and checked with an overlay
- The reported uncertainty covers the fit only, not digitizing or distance errors
- Only a/(λL) is constrained by the data, so an error in L shifts the fitted a

## Acknowledgment
The initial code and README draft were written with AI assistance.
