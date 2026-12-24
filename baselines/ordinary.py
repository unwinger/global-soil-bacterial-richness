"""Ordinary kriging on a sphere with Euclidean chordal covariance, local constant unknown mean."""
from dataclasses import dataclass
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree


RADIUS_KM = 6371.0088


def canonical(coords):
    c = np.array(coords, dtype=float, copy=True)
    c[:, 1] = (c[:, 1] + 180) % 360 - 180
    c[np.abs(c[:, 0]) == 90, 1] = 0
    return c

def cartesian(coords):
    lat, lon = np.deg2rad(coords).T
    return np.column_stack((np.cos(lat)*np.cos(lon), np.cos(lat)*np.sin(lon), np.sin(lat))) * RADIUS_KM

@dataclass
class Variogram:
    nugget: float
    partial_sill: float
    scale_km: float
    site_count: int
    pair_count: int
    bins: list

def fit_variogram(positions, values, tree):
    n = len(values)
    ranks = [r + 1 for r in (1, 2, 4, 8, 16, 32) if r < n]
    if not ranks:
        raise ValueError("At least two distinct training sites required")
    neighbors = tree.query(positions, k=ranks)[1]
    near_i = np.repeat(np.arange(n), len(ranks))
    # Fixed pseudorandom long pairs, plus rank-stratified short pairs. Each unordered pair counts once.
    random = np.random.default_rng(20261210)
    i = np.concatenate((near_i, np.repeat(np.arange(n), 4)))
    j = np.concatenate((neighbors.ravel(), random.integers(n, size=4*n)))
    ids = np.unique(np.minimum(i,j)*n + np.maximum(i,j))
    i, j = np.divmod(ids, n)
    good = i != j
    i, j = i[good], j[good]
    h = np.linalg.norm(positions[i] - positions[j], axis=1)
    semi = 0.5 * (values[i] - values[j])**2
    bounds = np.geomspace(.001, 2*RADIUS_KM, 25)
    b = np.searchsorted(bounds, h)
    count = np.bincount(b)
    ok = count > 0
    hb = np.bincount(b, weights=h)[ok]/count[ok]
    gb = np.bincount(b, weights=semi)[ok]/count[ok]
    # Number-of-pairs WLS; coordinates with no near neighbors still inform long-distance bins.
    wt = np.sqrt(count[ok] / count.max())
    variance = max(np.var(values), np.finfo(float).eps)
    def residual(p):
        return wt*(p[0] + p[1]*(-np.expm1(-hb / np.exp(p[2]))) - gb/variance)
    fits = [least_squares(residual, [.3,.7,np.log(initial)], bounds=([0,0,np.log(.001)],[np.inf,np.inf,np.log(2*RADIUS_KM)]), max_nfev=100)
            for initial in (10, 500)]
    best = min(fits,key=lambda t:t.cost)
    if not best.success or not np.isfinite(best.x).all():
        raise ValueError("Variogram estimation failed")
    nugget, partial = best.x[:2]*variance
    bins = [dict(pairs=int(m),chord_km=float(x),semivariance=float(v)) for m,x,v in zip(count[ok],hb,gb)]
    return Variogram(float(nugget),float(partial),float(np.exp(best.x[2])),n,len(h),bins)

def local_coefficients(points,y,model):
    # A beta has two RHS: 1 and observed site means. This is equivalent to sum(lambda)=1.
    delta = points[:,:,None,:] - points[:,None,:,:]
    d = np.sqrt(np.einsum('...i,...i->...',delta,delta))
    total = max(model.nugget + model.partial_sill, np.finfo(float).tiny)
    frac = model.partial_sill/total
    A = frac*np.exp(-d/model.scale_km)
    idx = np.arange(points.shape[1])
    A[:,idx,idx] = 1.
    rhs = np.stack((np.ones_like(y),y),axis=-1)
    try:
        sol = np.linalg.solve(A,rhs)
    except np.linalg.LinAlgError:
        # Distinct but machine-coincident positions under a zero-nugget fit.
        sol = np.stack([np.linalg.lstsq(a,b,rcond=None)[0] for a,b in zip(A,rhs)])
    mu = sol[:,:,1].sum(axis=1)/sol[:,:,0].sum(axis=1)
    return mu, frac*(sol[:,:,1]-mu[:,None]*sol[:,:,0])

class LocalOK:
    def __init__(self,coords,y,weight):
        sites,g = np.unique(canonical(coords),axis=0,return_inverse=True)
        self.y = np.bincount(g,weights=weight*y)/np.bincount(g,weights=weight)
        self.positions = cartesian(sites)
        self.tree = cKDTree(self.positions)
        self.model = fit_variogram(self.positions,self.y,self.tree)

    def predict_grid(self,coords,ks):
        q, inverse = np.unique(canonical(coords),axis=0,return_inverse=True)
        xyz = cartesian(q)
        dist, ind = self.tree.query(xyz,k=list(range(1,max(ks)+1)))
        if max(ks)>len(self.y):
            raise ValueError("Neighborhood too large for training support")
        out = np.empty((len(ks),len(q)))
        exact = dist[:,0] == 0
        out[:,exact] = self.y[ind[exact,0]]
        for row,k in enumerate(ks):
            # Nearby queries often have identical neighborhoods. Solve each set only once per call.
            ids, ix = np.unique(np.sort(ind[~exact,:k],axis=1),axis=0,return_inverse=True)
            mu = np.empty(len(ids))
            coef = np.empty((len(ids),k))
            for start in range(0,len(ids),128):
                sl = slice(start,start+128)
                mu[sl],coef[sl] = local_coefficients(self.positions[ids[sl]],self.y[ids[sl]],self.model)
            p = self.positions[ids[ix]]
            d = np.linalg.norm(p - xyz[~exact,None,:],axis=2)
            out[row,~exact] = mu[ix] + (np.exp(-d/self.model.scale_km)*coef[ix]).sum(axis=1)
        if not np.isfinite(out).all():
            raise ValueError("Nonfinite local ordinary kriging predictions")
        return out[:,inverse]
