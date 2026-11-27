"""Run live SPM oracle, or compare its archived JSON, with identical cases."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
import numpy as np
import scipy
import importlib.metadata
import platform
import pyrft

from pyrft import height_probability, height_threshold

ROOT = Path(__file__).resolve().parents[1]


def quote(value):
    return "'" + str(value).replace("'", "''") + "'"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-spm", action="store_true")
    parser.add_argument("--matlab", default="/opt/matlab/R2023b/bin/matlab")
    parser.add_argument("--spm", default="/opt/matlab/R2023b/toolbox/spm25.01")
    args = parser.parse_args()
    reference = ROOT / "data/spm_reference.json"
    if args.run_spm:
        with tempfile.TemporaryDirectory(prefix="spm-rft-prefs-") as prefs:
            env = dict(os.environ, MATLAB_PREFDIR=prefs)
            expr = (
                f"addpath({quote(ROOT / 'scripts')}); export_spm("
                f"{quote(ROOT / 'data/cases.json')},{quote(reference)},{quote(args.spm)})"
            )
            subprocess.run([args.matlab, "-batch", expr], env=env, check=True)
        out = json.loads(reference.read_text())
        out["cases_sha256"] = hashlib.sha256(
            (ROOT / "data/cases.json").read_bytes()
        ).hexdigest()
        out["generated_utc"] = datetime.now(timezone.utc).isoformat()
        reference.write_text(json.dumps(out, indent=2) + "\n")
        sources = {}
        for name in [
            "Contents.m",
            "spm_ECdensity.m",
            "spm_P_RF.m",
            "spm_P.m",
            "spm_P_Bonf.m",
            "spm_uc_RF.m",
            "spm_uc.m",
            "spm_uc_Bonf.m",
            "spm_u.m",
            "spm_z2p.m",
            "spm_Ncdf.m",
            "spm_Tcdf.m",
            "spm_Pcdf.m",
            "spm_invNcdf.m",
            "spm_invTcdf.m",
            "spm_invBcdf.m",
        ]:
            sources[name] = hashlib.sha256(
                (Path(args.spm) / name).read_bytes()
            ).hexdigest()
        (ROOT / "data/spm_source_hashes.json").write_text(
            json.dumps(sources, indent=2) + "\n"
        )
    oracle = json.loads(reference.read_text())
    casebytes = (ROOT / "data/cases.json").read_bytes()
    if oracle.get("cases_sha256") != hashlib.sha256(casebytes).hexdigest():
        raise ValueError(
            "Reference/input fingerprint mismatch: regenerate with --run-spm"
        )
    cases = json.loads(casebytes)
    refs = oracle["results"]
    if len(cases) != len(refs):
        raise ValueError("Reference case count mismatch")
    fields = [
        "ec_raw",
        "ec_used",
        "contributions",
        "expected_ec",
        "p_rft",
        "p_bonferroni",
        "p_fwe",
        "threshold_rft",
        "threshold_bonferroni",
        "threshold",
    ]
    summary = {f: dict(max_absolute_error=0.0, failures=0) for f in fields}
    failures = []
    outputs = []
    methods = {"rft": 0, "bonferroni": 0}
    for c, ref in zip(cases, refs):
        if c["id"] != ref["id"]:
            raise ValueError("Reference case order mismatch")
        kw = dict(stat=c["stat"], df=c["df"], voxels=c["voxels"], method="spm")
        prob = height_probability(c["u"], c["resels"], **kw)
        thresh = height_threshold(c["alpha"], c["resels"], **kw)
        methods[thresh["method"]] += 1
        out = dict(
            id=c["id"],
            **prob,
            **{k: v for k, v in thresh.items() if k != "method"},
            threshold_method=thresh["method"],
        )
        outputs.append(out)
        for f in fields:
            a = np.atleast_1d(out[f])
            b = np.atleast_1d(ref[f])
            atol, rtol = (2e-7, 2e-8) if f.startswith("threshold") else (2e-12, 2e-10)
            error = float(np.max(np.abs(a - b))) if a.shape == b.shape else float("inf")
            summary[f]["max_absolute_error"] = max(
                summary[f]["max_absolute_error"], error
            )
            if (
                a.shape != b.shape
                or not np.all(np.isfinite(a))
                or not np.all(np.isfinite(b))
                or not np.allclose(a, b, atol=atol, rtol=rtol)
            ):
                summary[f]["failures"] += 1
                failures.append(
                    dict(id=c["id"], field=f, python=a.tolist(), spm=b.tolist())
                )
    dist = importlib.metadata.distribution("pyrft")
    direct_url = dist.read_text("direct_url.json")
    source = Path(pyrft.__file__).resolve().parent
    package_hashes = {
        f.name: hashlib.sha256(f.read_bytes()).hexdigest()
        for f in sorted(source.glob("*.py"))
    }
    package_git = None
    try:
        repo = source.parents[1]
        if (repo / ".git").exists():
            commit = subprocess.check_output(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
            ).strip()
            dirty = bool(
                subprocess.check_output(
                    ["git", "-C", str(repo), "status", "--porcelain"], text=True
                ).strip()
            )
            package_git = dict(commit=commit, dirty=dirty)
    except subprocess.CalledProcessError:
        pass
    report = dict(
        pyrft_version=dist.version,
        pyrft_source_sha256=package_hashes,
        pyrft_git=package_git,
        pyrft_install_origin=json.loads(direct_url) if direct_url else None,
        python=platform.python_version(),
        cases_sha256=hashlib.sha256(casebytes).hexdigest(),
        reference_sha256=hashlib.sha256(reference.read_bytes()).hexdigest(),
        spm_source_sha256=json.loads(
            (ROOT / "data/spm_source_hashes.json").read_text()
        ),
        spm_version=oracle["spm_contents"].splitlines()[1],
        cases=len(cases),
        comparisons=len(cases) * len(fields),
        numpy=np.__version__,
        scipy=scipy.__version__,
        matlab=oracle["matlab_version"],
        tolerance_probabilities=dict(atol=2e-12, rtol=2e-10),
        tolerance_thresholds=dict(atol=2e-7, rtol=2e-8),
        threshold_methods=methods,
        summary=summary,
        failures=failures,
    )
    (ROOT / "data/python_results.json").write_text(json.dumps(outputs, indent=2) + "\n")
    (ROOT / "reports/comparison.json").write_text(json.dumps(report, indent=2) + "\n")
    lines = [
        "# SPM25 / Python benchmark",
        "",
        f"Cases: {len(cases)}; comparisons: {report['comparisons']}; failures: {len(failures)}.",
        "",
        f"pyrft: {dist.version}; Python: {platform.python_version()}; MATLAB: {report['matlab']}; NumPy {np.__version__}; SciPy {scipy.__version__}.",
        "",
        "| Quantity | Maximum absolute error | Failures |",
        "|---|---:|---:|",
    ]
    lines += [
        f"| {f} | {s['max_absolute_error']:.6g} | {s['failures']} |"
        for f, s in summary.items()
    ]
    lines += [
        "",
        f"pyrft source SHA-256: `{package_hashes}`.",
        "",
        f"pyrft Git state: `{package_git}`.",
        "",
        f"pyrft installation origin: `{json.loads(direct_url) if direct_url else None}`.",
        "",
        f"SPM: {report['spm_version']}.",
        "",
        f"Selected threshold methods: {methods}.",
        "",
        "Probability tolerance: atol=2e-12, rtol=2e-10. Threshold tolerance: atol=2e-7, rtol=2e-8.",
        "",
        "This checks numerical compatibility on explicit inputs, not statistical FWE calibration or image-derived resels.",
    ]
    (ROOT / "reports/comparison.md").write_text("\n".join(lines) + "\n")
    print(f"{len(cases)} cases; {len(failures)} failed comparisons")
    if failures:
        print(json.dumps(failures[:5], indent=2))
    return bool(failures)


if __name__ == "__main__":
    sys.exit(main())
