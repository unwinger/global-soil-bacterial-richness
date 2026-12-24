"""Fit and evaluate the global topsoil bacterial richness ensemble from prepared tables."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ARMS = json.loads((HERE / "features.json").read_text(encoding="utf-8-sig"))
MODELS = ["grf", "tab", "gam"]
SCHEMES = ["spatial5", "knndm5"]
COORDS = ["latitude", "longitude"]
CHECKPOINT_SHA256 = "ece4d67eadfea42eb0e610df5189bea60cb7f31073d81e9c7a019b76eacf0be3"


def read(path):
    return pd.read_csv(path, encoding="utf-8-sig", float_precision="round_trip")


def matrix(table, names):
    a = table[names].to_numpy(dtype=float)
    if not len(a) or not np.isfinite(a).all():
        raise ValueError(f"Empty or nonfinite input in {names}")
    return np.ascontiguousarray(a)


def coordinates(frame):
    c = matrix(frame, COORDS)
    if (np.abs(c) > [90, 180]).any():
        raise ValueError("Expected latitude and longitude in degrees")
    return c


def local_forest(train, query):
    """Fit one local model per nearest training location needed by this query."""
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.neighbors import BallTree

    loc, group = np.unique(np.deg2rad(coordinates(train)), axis=0, return_inverse=True)
    if len(loc) < 256:
        raise ValueError("GRF needs at least 256 distinct training locations")
    tree = BallTree(loc, metric="haversine")
    centers = tree.query(np.deg2rad(coordinates(query)), k=1, return_distance=False).ravel()
    x, z = [matrix(f, ARMS["grf"]) for f in (train, query)]
    y = matrix(train, ["observed"]).ravel()
    out = np.empty(len(query))
    for j in np.unique(centers):
        site = loc[j:j+1]
        radius = tree.query(site, k=256)[0][0, -1]
        ix, d = tree.query_radius(site, r=radius, return_distance=True)
        weights = np.zeros(len(loc))
        weights[ix[0]] = np.maximum(0, 1 - (d[0] / radius) ** 2) ** 2
        w = weights[group]
        use = w > 0
        model = RandomForestRegressor(
            n_estimators=500, max_features="sqrt", min_samples_leaf=5,
            max_depth=None, random_state=0, n_jobs=1,
        )
        model.fit(x[use], y[use], sample_weight=w[use])
        out[centers == j] = model.predict(z[centers == j])
    return out


def tabpfn(train, query, checkpoint, deployment):
    """Use a separately obtained local checkpoint. Never fetch model files here."""
    if checkpoint is None:
        raise ValueError("Provide --checkpoint for TabPFN")
    h = hashlib.sha256()
    with Path(checkpoint).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    if h.hexdigest() != CHECKPOINT_SHA256:
        raise ValueError("Unexpected TabPFN checkpoint")
    os.environ.update(HF_HUB_OFFLINE="1", TABPFN_DISABLE_TELEMETRY="1",
                      HF_HUB_DISABLE_TELEMETRY="1")
    from tabpfn import TabPFNRegressor
    extra = dict(fit_mode="fit_with_cache", kv_cache_precision="auto") if deployment else {}
    model = TabPFNRegressor(model_path=Path(checkpoint), device="cuda", random_state=0,
                            ignore_pretraining_limits=False, **extra)
    model.fit(matrix(train, ARMS["tab"]), matrix(train, ["observed"]).ravel())
    x = matrix(query, ARMS["tab"])
    if deployment:
        return np.concatenate([model.predict(x[i:i+1024]) for i in range(0, len(x), 1024)])
    return model.predict(x)


def additive(train, query, rscript="Rscript"):
    # The R routine expects the 67 GAM columns, then lat/lon and an optional training target.
    with TemporaryDirectory() as work:
        for name, df, target in [("train", train, ["observed"]), ("query", query, [])]:
            x = matrix(df, ARMS["gam"] + COORDS + target)
            np.savetxt(Path(work) / (name + ".csv"), x, delimiter=",", fmt="%.17g")
        subprocess.run([rscript, "--vanilla", str(HERE / "gam.R")], cwd=work, check=True)
        return np.loadtxt(Path(work) / "pred.csv", ndmin=1)


def minimax_share(y, first, second):
    """Choose the share of second that minimizes maximum R2 regret across designs."""
    sst = (y - y.mean()) @ (y - y.mean())
    if not sst > 0:
        raise ValueError("R2 needs nonconstant observations")
    q = []
    for a, b in zip(first, second):
        err, change = a - y, b - a
        q.append([err @ err, 2 * (err @ change), change @ change])
    q = np.asarray(q) / sst
    if q.shape != (2, 3) or not np.isfinite(q).all():
        raise ValueError("Expected two finite loss curves")

    def loss(t):
        return q[:, 0] + q[:, 1]*t + q[:, 2]*(t*t)

    minima = np.array([np.clip(-b/(2*c), 0, 1) if c > 0 else 0 for _, b, c in q])
    reference = loss(minima)
    diff = q[0] - q[1]
    diff[0] -= reference[0] - reference[1]
    candidates = [0.0, 1.0, *minima]
    for root in np.roots(diff[::-1]):
        if np.isreal(root) and 0 <= root.real <= 1:
            candidates.append(float(root.real))
    return min(candidates, key=lambda a: (max(loss(a)-reference), sum(loss(a)), a))


def fit_weights(oof):
    if set(oof.cv) != set(SCHEMES) or oof.id0.isna().any() or oof.duplicated(["cv", "id0"]).any():
        raise ValueError("Supply both designs with distinct study-cell IDs in each")
    a, b = [oof[oof.cv == cv].sort_values("id0") for cv in SCHEMES]
    if not np.array_equal(a.id0, b.id0) or not np.array_equal(a.observed, b.observed):
        raise ValueError("Mismatched IDs or outcomes across designs")
    y = matrix(a, ["observed"]).ravel()
    grf, tab, gam = zip(*(matrix(frame, MODELS).T for frame in [a, b]))
    alpha = minimax_share(y, tab, grf)
    duo = [alpha*g + (1-alpha)*t for g, t in zip(grf, tab)]
    beta = minimax_share(y, duo, gam)
    return np.array([(1-beta)*alpha, (1-beta)*(1-alpha), beta])


def combine(table, weights):
    if len(weights) != 1:
        raise ValueError("Use exactly one weight row for this prediction set")
    w = matrix(weights, MODELS)[0]
    if min(w) < 0 or abs(w.sum() - 1) > 1e-12:
        raise ValueError("Expected nonnegative weights summing to one")
    return matrix(table, MODELS) @ w


def predict(args):
    train, query = read(args.train), read(args.query)
    coordinates(train)
    coordinates(query)
    if train.id0.isna().any() or not train.id0.is_unique:
        raise ValueError("Expected one training row per study cell")
    if args.validation and ("id0" not in query or query.id0.isna().any() or
                            not query.id0.is_unique or query.id0.isin(train.id0).any()):
        raise ValueError("Validation requires distinct held-out IDs disjoint from training")
    out = query[["id0"]].copy() if "id0" in query else pd.DataFrame(index=query.index)
    if args.arm in ("all", "grf"):
        out["grf"] = local_forest(train, query)
    if args.arm in ("all", "gam"):
        out["gam"] = additive(train, query, args.rscript)
    if args.arm in ("all", "tab"):
        out["tab"] = tabpfn(train, query, args.checkpoint, not args.validation)
    matrix(out, MODELS if args.arm == "all" else [args.arm])
    if args.arm == "all" and (not args.validation or args.weights):
        out["trio"] = combine(out, read(args.weights or HERE / "deployment.csv"))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    w = sub.add_parser("weights", help="Estimate weights from matched held-out predictions")
    w.add_argument("oof")
    w.add_argument("output")
    p = sub.add_parser("predict", help="Refit on prepared training data and predict in query order")
    p.add_argument("train")
    p.add_argument("query")
    p.add_argument("output")
    p.add_argument("--arm", choices=MODELS+["all"], default="all")
    p.add_argument("--validation", action="store_true", help="Omit deployment weights and KV cache")
    p.add_argument("--checkpoint")
    p.add_argument("--rscript", default="Rscript")
    p.add_argument("--weights", help="CSV with one row and columns grf,tab,gam")
    args = parser.parse_args()
    if args.action == "weights":
        out = pd.DataFrame([fit_weights(read(args.oof))], columns=MODELS)
    else:
        out = predict(args)
    out.to_csv(args.output, index=False, float_format="%.17g", mode="x")


if __name__ == "__main__":
    main()

