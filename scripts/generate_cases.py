"""Generate the deterministic shared input grid (invalidates old references)."""

import json
from pathlib import Path

cases = []
for stat, df in [("Z", 0), ("T", 5), ("T", 10), ("T", 30), ("T", 120), ("T", 1000)]:
    for label, resels, voxels in [
        ("volume", [1, 20, 100, 500], 100000),
        ("rough", [1, 200, 20000, 1000000], 1000),
        ("plane", [1, 15, 100, 0], 10000),
        ("line", [1, 100, 0, 0], 1000),
        ("holes", [-2, 20, 100, 500], 100000),
        ("point", [1], 1),
        ("padded-point", [1, 0, 0, 0], 1),
    ]:
        for alpha in [0.05, 0.01, 0.001]:
            for u in [3.0, 5.0, 8.0]:
                cases.append(
                    dict(
                        id=f"{stat}-{df}-{label}-{alpha}-{u}",
                        stat=stat,
                        df=df,
                        resels=resels,
                        voxels=voxels,
                        alpha=alpha,
                        u=u,
                    )
                )
path = Path(__file__).resolve().parents[1] / "data/cases.json"
path.write_text(json.dumps(cases, indent=2) + "\n")
print(f"{len(cases)} cases written")
