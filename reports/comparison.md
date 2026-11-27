# SPM25 / Python benchmark

Cases: 378; comparisons: 3780; failures: 0.

pyrft: 0.1.0; Python: 3.11.2; MATLAB: 23.2.0.2428915 (R2023b) Update 4; NumPy 2.4.6; SciPy 1.17.1.

| Quantity | Maximum absolute error | Failures |
|---|---:|---:|
| ec_raw | 4.43439e-16 | 0 |
| ec_used | 4.43439e-16 | 0 |
| contributions | 4.03588e-12 | 0 |
| expected_ec | 7.27596e-12 | 0 |
| p_rft | 9.32587e-15 | 0 |
| p_bonferroni | 1.14353e-14 | 0 |
| p_fwe | 9.32587e-15 | 0 |
| threshold_rft | 2.32831e-10 | 0 |
| threshold_bonferroni | 8.88178e-16 | 0 |
| threshold | 1.52234e-12 | 0 |

pyrft source SHA-256: `{'__init__.py': '8ad63234dfe82a55beb05901283068a4b0ba202b21b7d6d99fb271d71ba513b5', 'height.py': '957912a3a6029a9e786ec5816b91846d76dd3dc37719794ba1915baf7bb04b73'}`.

pyrft Git state: `None`.

pyrft installation origin: `{'url': 'https://github.com/arovai/pyrft.git', 'vcs_info': {'commit_id': '7a2d76a0107833795bf0eae71d5dd612885f8316', 'requested_revision': '7a2d76a0107833795bf0eae71d5dd612885f8316', 'vcs': 'git'}}`.

SPM: % Version 25.01.02 (SPM25) 23-Jan-2025.

Selected threshold methods: {'rft': 273, 'bonferroni': 105}.

Probability tolerance: atol=2e-12, rtol=2e-10. Threshold tolerance: atol=2e-7, rtol=2e-8.

This checks numerical compatibility on explicit inputs, not statistical FWE calibration or image-derived resels.
