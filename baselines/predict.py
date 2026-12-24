"""Fit RF17, inverse distance weighting and local ordinary kriging on study-cells."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from sklearn.ensemble import RandomForestRegressor

if __package__:
    from .ordinary import LocalOK, canonical
else:
    from ordinary import LocalOK, canonical

ROOT = Path(__file__).resolve().parents[1]
COLUMNS = json.loads((ROOT / "model/features.json").read_text(encoding="utf-8-sig"))["tab"][:66]
METHODS = ["RF17", "IDW", "LocalOK"]


def read(path):
    return pd.read_csv(path, encoding="utf-8-sig", float_precision="round_trip")


def numeric(frame, names):
    values = np.ascontiguousarray(frame[names], dtype=np.float64)
    if not len(values) or not np.isfinite(values).all():
        raise ValueError(f"Expected finite observations in {names}")
    return values


def coords(frame):
    c = numeric(frame, ["latitude", "longitude"])
    if (np.abs(c) > [90, 180]).any():
        raise ValueError("Coordinates must be WGS 84 latitude and longitude in degrees")
    return c


def xyz(degrees):
    lat, lon = np.deg2rad(degrees).T
    return np.column_stack((np.cos(lat)*np.cos(lon), np.cos(lat)*np.sin(lon), np.sin(lat)))


def idw(train, y, query, k, power):
    """Average coincident study-cells first. Use great-circle distance for the weights."""
    sites, group = np.unique(canonical(train), axis=0, return_inverse=True)
    values = np.bincount(group, weights=y) / np.bincount(group)
    if len(sites) < k:
        raise ValueError(f"IDW needs at least {k} distinct training locations")
    dist, index = cKDTree(xyz(sites)).query(xyz(canonical(query)), k=np.arange(1, k+1))
    angle = 2*np.arcsin(np.minimum(dist*0.5, 1.))
    out = values[index[:, 0]].copy()
    nonzero = angle[:, 0] != 0
    weights = (angle[nonzero, :1] / angle[nonzero])**power
    out[nonzero] = (weights * values[index[nonzero]]).sum(axis=1) / weights.sum(axis=1)
    return out


def settings(split):
    if split is None:
        return 64, 2, 64
    design, i = split
    choices = read(ROOT / "validation/interpolation.csv")
    row = choices[(choices.cv == design) & (choices.split == int(i))]
    if len(row) != 1:
        raise ValueError("Expected one matching entry in validation/interpolation.csv")
    return tuple(int(row[c].iloc[0]) for c in ["IDW_k", "IDW_power", "LocalOK_k"])


def predict(train, query, arm="all", validation=None):
    if arm not in METHODS + ["all"]:
        raise ValueError("Unknown baseline")
    if "id0" not in train or train.id0.isna().any() or not train.id0.is_unique:
        raise ValueError("Expected one distinct id0 per training study-cell")
    if validation and ("id0" not in query or query.id0.isna().any() or
                       not query.id0.is_unique or query.id0.isin(train.id0).any()):
        raise ValueError("Held-out IDs must be unique and disjoint from training IDs")
    x, q = coords(train), coords(query)
    y = numeric(train, ["observed"]).ravel()
    out = query[["id0"]].copy() if "id0" in query else pd.DataFrame(index=query.index)
    k, power, neighbors = settings(validation)
    if arm in ("all", "RF17"):
        model = RandomForestRegressor(n_estimators=500, min_samples_leaf=5, max_depth=None,
                                      max_features="sqrt", random_state=0, n_jobs=1,
                                      bootstrap=True, oob_score=True)
        model.fit(numeric(train, COLUMNS), y)
        out["RF17"] = model.predict(numeric(query, COLUMNS))
    if arm in ("all", "IDW"):
        out["IDW"] = idw(x, y, q, k, power)
    if arm in ("all", "LocalOK"):
        kriging = LocalOK(x, y, np.ones(len(y)))
        out["LocalOK"] = np.concatenate([
            kriging.predict_grid(q[i:i+16384], (neighbors,))[0] for i in range(0, len(q), 16384)
        ])
    numeric(out, METHODS if arm == "all" else [arm])
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("train")
    parser.add_argument("query")
    parser.add_argument("output")
    parser.add_argument("--arm", choices=METHODS + ["all"], default="all")
    parser.add_argument("--validation", nargs=2, metavar=("DESIGN", "SPLIT"),
                        help="Use the archived choices for this exact held-out split")
    args = parser.parse_args()
    result = predict(read(args.train), read(args.query), args.arm, args.validation)
    result.to_csv(args.output, index=False, mode="x", float_format="%.17g")

