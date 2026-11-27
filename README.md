# pyrft–SPM numerical comparisons

This repository compares the independently installed [pyrft](https://github.com/arovai/pyrft)
package with pinned SPM reference calculations. MATLAB scripts, shared inputs,
reference outputs, source fingerprints, and comparison reports live here—not in
pyrft. Scientific validation and FWE calibration simulations are deferred.

## Scope

Single-field upper-tail Z/T **height** inference at supplied resels. The current
378-case grid compares ten quantities per case: raw/clamped EC densities,
geometrical contributions, expected EC, RFT/Bonferroni/selected probabilities,
and RFT/Bonferroni/selected thresholds. The SPM selection behavior is requested
explicitly with `method="spm"`.

SPM reference: 25.01.02, 23 January 2025; MATLAB R2023b Update 4. Source hashes
and the reference's input hash are archived in data/. The grid includes dimensions
0–3, trailing zero resels, negative Euler characteristic, residual df
5/10/30/120/1000, heights 3/5/8, and alpha .05/.01/.001. Some resel vectors are
numerical stress cases, not reconstructed anatomical domains.

## Install and compare without MATLAB

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/benchmark.py
```

requirements.txt pins pyrft to an immutable Git commit. To test local development,
replace that installation explicitly with `python -m pip install -e ../pyrft`.
The script imports the installed package; it never adds a sibling source tree to
its import path. Reports record its version, source hashes, installation origin,
and Git state when available. Output is written to data/python_results.json and
reports/comparison.{json,md}. Exit status is nonzero on any failed comparison.

## Regenerate with actual SPM

```bash
python scripts/benchmark.py --run-spm \
  --matlab /path/to/MATLAB/bin/matlab --spm /path/to/spm25.01
```

A valid MATLAB installation/license is needed only for this operation. The
exporter calls actual SPM functions with the same JSON inputs, not a hand-written
MATLAB copy of the equations. Temporary MATLAB preferences avoid changing user
settings. Inspect the recorded SPM version and source hashes after regeneration.
Defaults target the original development machine; use explicit paths elsewhere.

`python scripts/generate_cases.py` regenerates the deterministic input grid.
Changed inputs invalidate old references and require a fresh live SPM export.
The comparison rejects mismatched input fingerprints, case counts, and case IDs.

## Tolerances and interpretation

Probabilities/intermediates: atol=2e-12, rtol=2e-10. Thresholds: atol=2e-7,
rtol=2e-8. A comparison passes when error <= atol + rtol * abs(reference).
Near zero, passing absolute tolerance does not establish relative accuracy.
These are numerical comparisons, not scientific calibration or image-processing
validation. No F fields, clusters, conjunctions, or estimated resels are covered.

Reports identify the exact pyrft code through hashes even when its 0.1.0 version
string is unchanged during development. Regenerate reports for each release;
do not extrapolate results to untested versions or operations.

## Automation

A GitHub Actions template is provided in ci/github-actions.yml for Python 3.10–3.13.
It is not active yet because the initial push credential lacks workflow permission;
see ci/README.md for activation.

## Numerical findings

- Raw density agreement is close to machine precision on this grid.
- RFT thresholds are inverted with Brent in pyrft and Newton in SPM.
- SPM's T Bonferroni quantile uses beta bisection at interval width 1e-8;
  replacing it with SciPy's more accurate T quantile changes some thresholds.
- Scalar R=1 and padded [1,0,0,0] trigger different selection behavior in SPM.

See [the current report](reports/comparison.md) for measured errors and provenance.
Original SPM source: https://github.com/spm/spm/tree/25.01.02.
GPL-2.0-only; see LICENSE. No MATLAB/SPM binaries are distributed.

## Spatial neuroimaging comparisons (pyrft 0.2)

```bash
python scripts/compare_spatial.py
# Explicit regeneration of matched inputs and actual SPM references:
python scripts/compare_spatial.py --generate --run-spm --spm /path/to/spm --matlab /path/to/matlab
```

`data/spatial/` contains deterministic NIfTI inputs, mask geometry cases, explicit
interior derivative masks and versioned reference outputs. Fifty-five comparisons
cover complete-cell mask geometry, global residual smoothness (full stacks and
standardized subsets), raw-residual normalization, and resulting Z/T thresholds.
Input fingerprints prevent reuse of mismatched references.

SPM receives the **same interior derivative anchors** as pyrft. Its default
full-mask derivative-boundary behavior is not claimed to be equivalent. The
full search mask is used for resels after estimating smoothness on the anchors.
The map-only approximation is not compared to the residual estimator. These are
software/arithmetic comparisons, not scientific calibration studies.

Reports are in reports/spatial.{json,md}; spatial comparison needs the pyrft
`nifti` extra. requirements.txt pins it alongside the package revision.
