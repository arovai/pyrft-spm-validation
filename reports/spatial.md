# Spatial numerical comparisons

pyrft 0.2.0; 55 comparisons; 0 failures.

SPM and pyrft use the same explicitly supplied derivative stencils. This does not establish equivalence to SPM's default full-mask boundary handling.

Map-only approximate smoothness is NOT compared to SPM's residual estimator. Scientific calibration remains deferred.

| Case | Quantity | Maximum absolute error | Pass |
|---|---|---:|---|
| box-[3.0, 4.0, 5.0] | resels | 0 | True |
| box-[7.0, 7.0, 7.0] | resels | 0 | True |
| ellipsoid-[3.0, 4.0, 5.0] | resels | 0 | True |
| ellipsoid-[7.0, 7.0, 7.0] | resels | 0 | True |
| hollow-[3.0, 4.0, 5.0] | resels | 0 | True |
| hollow-[7.0, 7.0, 7.0] | resels | 0 | True |
| disconnected-[3.0, 4.0, 5.0] | resels | 0 | True |
| disconnected-[7.0, 7.0, 7.0] | resels | 0 | True |
| perforated-[3.0, 4.0, 5.0] | resels | 0 | True |
| perforated-[7.0, 7.0, 7.0] | resels | 0 | True |
| box-6 | fwhm_vox | 7.99361e-15 | True |
| box-6 | resels | 3.55271e-15 | True |
| box-6 | threshold_z | 1.28786e-14 | True |
| box-6 | threshold_t | 3.55271e-15 | True |
| box-12 | fwhm_vox | 1.42109e-14 | True |
| box-12 | resels | 1.42109e-14 | True |
| box-12 | threshold_z | 1.42109e-14 | True |
| box-12 | threshold_t | 3.39284e-13 | True |
| box-12 | raw_residual_fwhm | 1.42109e-14 | True |
| ellipsoid-6 | fwhm_vox | 2.66454e-15 | True |
| ellipsoid-6 | resels | 3.55271e-15 | True |
| ellipsoid-6 | threshold_z | 2.39808e-14 | True |
| ellipsoid-6 | threshold_t | 1.64313e-14 | True |
| ellipsoid-12 | fwhm_vox | 4.44089e-15 | True |
| ellipsoid-12 | resels | 3.55271e-15 | True |
| ellipsoid-12 | threshold_z | 1.24345e-14 | True |
| ellipsoid-12 | threshold_t | 1.15463e-14 | True |
| ellipsoid-12 | raw_residual_fwhm | 4.44089e-15 | True |
| hollow-6 | fwhm_vox | 0 | True |
| hollow-6 | resels | 0 | True |
| hollow-6 | threshold_z | 1.66089e-13 | True |
| hollow-6 | threshold_t | 1.77636e-14 | True |
| hollow-12 | fwhm_vox | 1.77636e-15 | True |
| hollow-12 | resels | 8.88178e-16 | True |
| hollow-12 | threshold_z | 1.37668e-14 | True |
| hollow-12 | threshold_t | 2.9754e-14 | True |
| hollow-12 | raw_residual_fwhm | 1.77636e-15 | True |
| disconnected-6 | fwhm_vox | 3.55271e-15 | True |
| disconnected-6 | resels | 2.66454e-15 | True |
| disconnected-6 | threshold_z | 1.11022e-14 | True |
| disconnected-6 | threshold_t | 1.5099e-14 | True |
| disconnected-12 | fwhm_vox | 3.55271e-15 | True |
| disconnected-12 | resels | 8.88178e-16 | True |
| disconnected-12 | threshold_z | 1.11022e-14 | True |
| disconnected-12 | threshold_t | 1.33227e-14 | True |
| disconnected-12 | raw_residual_fwhm | 3.55271e-15 | True |
| perforated-6 | fwhm_vox | 5.32907e-15 | True |
| perforated-6 | resels | 4.26326e-14 | True |
| perforated-6 | threshold_z | 1.50635e-12 | True |
| perforated-6 | threshold_t | 6.12843e-14 | True |
| perforated-12 | fwhm_vox | 1.06581e-14 | True |
| perforated-12 | resels | 1.77636e-14 | True |
| perforated-12 | threshold_z | 7.99361e-15 | True |
| perforated-12 | threshold_t | 2.46292e-12 | True |
| perforated-12 | raw_residual_fwhm | 1.06581e-14 | True |
