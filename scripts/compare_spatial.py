"""Compare mask geometry and matched-stencil residual estimation to actual SPM."""

import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import subprocess
import tempfile

import nibabel as nib
import numpy as np
from scipy.ndimage import gaussian_filter

import pyrft
from pyrft import resels_from_mask, estimate_smoothness_residuals, height_threshold

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/spatial"


def save(name, data):
    image = nib.Nifti1Image(data, np.diag([2.0, 3.0, 4.0, 1.0]))
    image.header.set_xyzt_units("mm")
    nib.save(image, DATA / name)


def generate():
    DATA.mkdir(exist_ok=True)
    shape = (15, 16, 17)
    xyz = np.indices(shape)
    center = (np.array(shape) - 1) / 2
    radius = np.sum(
        (
            (xyz - center[:, None, None, None])
            / np.array([6.0, 6.0, 7.0])[:, None, None, None]
        )
        ** 2,
        axis=0,
    )
    masks = {
        "box": np.ones(shape, bool),
        "ellipsoid": radius <= 1,
        "hollow": (radius <= 1) & (radius >= 0.25),
    }
    disconnected = np.zeros(shape, bool)
    disconnected[1:6, 1:7, 1:7] = True
    disconnected[9:14, 9:15, 10:16] = True
    masks["disconnected"] = disconnected
    rng = np.random.default_rng(20261127)
    masks["perforated"] = masks["box"] & (rng.uniform(size=shape) > 0.03)
    geometry = []
    for name, mask in masks.items():
        save(name + ".nii.gz", mask.astype(np.uint8))
        for widths in [[3.0, 4.0, 5.0], [7.0, 7.0, 7.0]]:
            geometry.append(
                dict(id=name + "-" + str(widths), mask=name + ".nii.gz", fwhm=widths)
            )
    raw = np.stack(
        [gaussian_filter(rng.normal(size=shape), [1.5, 1.8, 2.1]) for _ in range(12)],
        axis=-1,
    )
    raw -= raw.mean(axis=-1, keepdims=True)
    normalized = raw / np.sqrt(np.sum(raw**2, axis=-1, keepdims=True) / 10)
    save("raw.nii.gz", raw)
    save("standardized.nii.gz", normalized)
    residuals = []
    # Independent explicit 2x2x2 stencil construction, not pyrft's helper.
    for name in ["box", "ellipsoid", "hollow", "disconnected", "perforated"]:
        mask = masks[name]
        valid = np.ones(tuple(n - 1 for n in shape), bool)
        for x in [0, 1]:
            for y in [0, 1]:
                for z in [0, 1]:
                    valid &= mask[
                        x : x + shape[0] - 1, y : y + shape[1] - 1, z : z + shape[2] - 1
                    ]
        anchors = np.zeros(shape, np.uint8)
        anchors[:-1, :-1, :-1] = valid
        save(name + "-anchors.nii.gz", anchors)
        for count in [6, 12]:
            residuals.append(
                dict(
                    id=name + "-" + str(count),
                    mask=name + ".nii.gz",
                    anchors=name + "-anchors.nii.gz",
                    raw="raw.nii.gz",
                    standardized="standardized.nii.gz",
                    supplied_volumes=count,
                    n_observations=12,
                    residual_df=10,
                )
            )
    (DATA / "cases.json").write_text(
        json.dumps(dict(geometry=geometry, residuals=residuals), indent=2) + "\n"
    )


def fingerprints():
    return {
        f.name: hashlib.sha256(f.read_bytes()).hexdigest()
        for f in sorted(DATA.iterdir())
        if f.name.endswith(".nii.gz") or f.name == "cases.json"
    }


def quote(value):
    return "'" + str(value).replace("'", "''") + "'"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--generate", action="store_true")
    parser.add_argument("--run-spm", action="store_true")
    parser.add_argument("--matlab", default="/opt/matlab/R2023b/bin/matlab")
    parser.add_argument("--spm", default="/opt/matlab/R2023b/toolbox/spm25.01")
    args = parser.parse_args()
    if args.generate:
        generate()
    reference = DATA / "spm_reference.json"
    if args.run_spm:
        with tempfile.TemporaryDirectory(prefix="pyrft-spatial-") as work:
            expr = (
                f"addpath({quote(ROOT / 'scripts')}); export_spatial("
                f"{quote(DATA)},{quote(reference)},{quote(args.spm)})"
            )
            subprocess.run(
                [args.matlab, "-batch", expr],
                cwd=work,
                env=dict(os.environ, MATLAB_PREFDIR=work),
                check=True,
            )
        ref = json.loads(reference.read_text())
        ref["inputs_sha256"] = fingerprints()
        files = [
            "spm_est_smoothness.m",
            "spm_resels_vol.m",
            "src/spm_resels_vol.c",
            "spm_sample_vol.m",
            "src/spm_vol_utils.c",
        ]
        ref["spm_sources_sha256"] = {
            name: hashlib.sha256((Path(args.spm) / name).read_bytes()).hexdigest()
            for name in files
        }
        reference.write_text(json.dumps(ref, indent=2) + "\n")
    ref = json.loads(reference.read_text())
    if ref["inputs_sha256"] != fingerprints():
        raise ValueError(
            "Spatial reference/input fingerprint mismatch; regenerate with --run-spm"
        )
    cases = json.loads((DATA / "cases.json").read_text())
    checks = []

    def check(identifier, field, actual, expected):
        a = np.atleast_1d(actual)
        b = np.atleast_1d(expected)
        atol, rtol = (2e-7, 2e-8) if field.startswith("threshold") else (2e-10, 2e-10)
        good = (
            a.shape == b.shape
            and bool(np.all(np.isfinite(a)))
            and bool(np.all(np.isfinite(b)))
            and bool(np.allclose(a, b, atol=atol, rtol=rtol))
        )
        checks.append(
            dict(
                id=identifier,
                field=field,
                passed=good,
                max_absolute_error=float(np.max(np.abs(a - b))),
                python=a.tolist(),
                spm=b.tolist(),
            )
        )

    if len(cases["geometry"]) != len(ref["geometry"]) or len(cases["residuals"]) != len(
        ref["residuals"]
    ):
        raise ValueError("Case count mismatch")
    for case, expected in zip(cases["geometry"], ref["geometry"]):
        assert case["id"] == expected["id"]
        m = nib.load(DATA / case["mask"]).get_fdata() != 0
        check(
            case["id"], "resels", resels_from_mask(m, case["fwhm"]), expected["resels"]
        )
    for case, expected in zip(cases["residuals"], ref["residuals"]):
        assert case["id"] == expected["id"]
        m = nib.load(DATA / case["mask"]).get_fdata() != 0
        data = nib.load(DATA / case["standardized"]).get_fdata()[
            ..., : case["supplied_volumes"]
        ]
        smooth = estimate_smoothness_residuals(
            data,
            m,
            residual_df=case["residual_df"],
            n_observations=case["n_observations"],
            standardized=True,
        )
        check(case["id"], "fwhm_vox", smooth["fwhm_vox"], expected["fwhm_vox"])
        r = resels_from_mask(m, smooth["fwhm_vox"])
        check(case["id"], "resels", r, expected["resels"])
        for stat, df in [("Z", None), ("T", 30)]:
            check(
                case["id"],
                "threshold_" + stat.lower(),
                height_threshold(0.05, r, stat, df)["threshold_rft"],
                expected["threshold_" + stat.lower()],
            )
        if case["supplied_volumes"] == case["n_observations"]:
            raw = nib.load(DATA / case["raw"]).get_fdata()
            smooth = estimate_smoothness_residuals(
                raw, m, residual_df=case["residual_df"]
            )
            check(
                case["id"],
                "raw_residual_fwhm",
                smooth["fwhm_vox"],
                expected["fwhm_vox"],
            )
    dist = importlib.metadata.distribution("pyrft")
    source = Path(pyrft.__file__).parent
    report = dict(
        pyrft_version=dist.version,
        package_sources_sha256={
            f.name: hashlib.sha256(f.read_bytes()).hexdigest()
            for f in source.glob("*.py")
        },
        package_install_origin=json.loads(dist.read_text("direct_url.json") or "null"),
        spm_version=ref["spm_contents"].splitlines()[1],
        reference_sha256=hashlib.sha256(reference.read_bytes()).hexdigest(),
        numpy=np.__version__,
        nibabel=nib.__version__,
        comparisons=len(checks),
        failures=sum(not c["passed"] for c in checks),
        checks=checks,
    )
    (ROOT / "reports/spatial.json").write_text(json.dumps(report, indent=2) + "\n")
    lines = [
        "# Spatial numerical comparisons",
        "",
        f"pyrft {dist.version}; {len(checks)} comparisons; {report['failures']} failures.",
        "",
        "SPM and pyrft use the same explicitly supplied derivative stencils. This does not establish equivalence to SPM's default full-mask boundary handling.",
        "",
        "Map-only approximate smoothness is NOT compared to SPM's residual estimator. Scientific calibration remains deferred.",
        "",
        "| Case | Quantity | Maximum absolute error | Pass |",
        "|---|---|---:|---|",
    ]
    lines.extend(
        f"| {c['id']} | {c['field']} | {c['max_absolute_error']:.6g} | {c['passed']} |"
        for c in checks
    )
    (ROOT / "reports/spatial.md").write_text("\n".join(lines) + "\n")
    print(f"{len(checks)} spatial comparisons; {report['failures']} failures")
    if report["failures"]:
        print(json.dumps([c for c in checks if not c["passed"]], indent=2))
    return bool(report["failures"])


if __name__ == "__main__":
    raise SystemExit(main())
