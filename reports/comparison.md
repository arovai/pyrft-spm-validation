# SPM25 / Python benchmark

Cases: 378; comparisons: 3780; failures: 0.

pyrft: 0.2.0; Python: 3.11.2; MATLAB: 23.2.0.2428915 (R2023b) Update 4; NumPy 2.4.6; SciPy 1.17.1.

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

pyrft source SHA-256: `{'__init__.py': '72ad51999b3262d1bd90b8dd6756ed0694db76c5eac25b4bad9b7d5878ba3c80', 'cli.py': 'fc7ba18e322433674f86259aea56d4f76a000bd72461e561b6f42edf4d3e02f5', 'height.py': '53eb15835026c9625e1e5df896e76cfad5035c86aef796f4f03b90051b7a409f', 'maps.py': '928f378fc66d663c8badaf8204106597ddeb75ae67d6f3b75480691b2b5d1587', 'spatial.py': 'ab7de4a9043df2d905ece64414a8d38a54d3f870322e8cc4b7524d7ff7c09652'}`.

pyrft Git state: `None`.

pyrft installation origin: `{'url': 'https://github.com/arovai/pyrft.git', 'vcs_info': {'commit_id': 'b63532940f78999850132dcdc1bec9317b98058d', 'requested_revision': 'b63532940f78999850132dcdc1bec9317b98058d', 'vcs': 'git'}}`.

SPM: % Version 25.01.02 (SPM25) 23-Jan-2025.

Selected threshold methods: {'rft': 273, 'bonferroni': 105}.

Probability tolerance: atol=2e-12, rtol=2e-10. Threshold tolerance: atol=2e-7, rtol=2e-8.

This checks numerical compatibility on explicit inputs, not statistical FWE calibration or image-derived resels.
