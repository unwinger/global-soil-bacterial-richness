"""Equal-column environmental applicability for the released feature union."""
import numpy as np
from scipy.spatial.distance import pdist, cdist
from scipy.spatial import cKDTree


def calibrate(x, folds):
    """Use training inputs only. Each query excludes its whole held-out fold."""
    assert x.shape == (3634, 83) and np.isfinite(x).all()
    mu, sd = x.mean(axis=0), x.std(axis=0, ddof=1)
    scale = np.divide(1., sd, out=np.zeros_like(sd), where=np.ptp(x,axis=0)>0)
    z = (x - mu) * scale
    denominator = pdist(z).mean()
    di = np.empty((len(x), len(folds)))
    cut = []
    for j, labels in enumerate(folds):
        assert set(labels) == set(range(1,6))
        for f in range(1,6):
            held = labels == f
            d = cdist(z[held], z[~held]).min(axis=1)
            np.testing.assert_allclose(d, cKDTree(z[~held]).query(z[held])[0],
                                       rtol=0, atol=1e-12)
            di[held,j] = d / denominator
        q1,q3 = np.quantile(di[:,j], [.25,.75])
        cut.append(min(di[:,j].max(), q3 + 1.5*(q3-q1)))
    return mu, sd, scale, z, denominator, di, np.array(cut)


class Applicability:
    """Compare exact nearest-neighbour distances against both thresholds.

    Columns 16..65 encode land cover. For each distinct encoding, an extra
    dimension holds the distance to each training row on those 50 columns.
    A row beyond both cutoffs on land cover alone cannot be a match.
    """
    def __init__(self,mu,scale,z,limits):
        self.mu,self.scale,self.z,self.limits = mu,scale,z,limits
        self.cont = np.r_[0:16,66:83]
        self.cache = {}

    def reference(self, raw):
        k = raw.tobytes()
        if k not in self.cache:
            code = (raw-self.mu[16:66])*self.scale[16:66]
            delta = np.linalg.norm(self.z[:,16:66]-code,axis=1)
            keep = delta <= max(self.limits)+1e-10
            ref = np.column_stack((self.z[keep][:,self.cont],delta[keep]))
            self.cache[k] = cKDTree(ref) if len(ref) else None
        return self.cache[k]

    def classify(self, x, cells):
        n = len(x)
        assert x.shape==(n,83) and np.isfinite(x).all()
        ans = np.zeros((2,n),bool)
        if not n:
            return ans, 0
        # The production grid uses one of 37 primary classes.
        codes = np.argmax(x[:,16:53],axis=1)
        keys = codes*2500+(cells//500//10)*50+(cells%500//10)
        order = np.argsort(keys,kind='stable')
        starts = np.r_[0,np.flatnonzero(np.diff(codes[order]))+1,n]
        check = [np.linspace(0,n-1,min(37,n),dtype=int)]
        for i,j in zip(starts[:-1],starts[1:]):
            ix = order[i:j]
            tail = x[ix[0],16:66]
            assert (x[ix,16:66]==tail).all()
            tree = self.reference(tail)
            if tree is None:
                continue
            c = self.cont
            b = (x[np.ix_(ix,c)]-self.mu[c])*self.scale[c]
            a = np.column_stack((b,np.zeros(len(ix))))
            # A common neighbour gives an upper bound. The reverse triangle
            # inequality gives a lower bound. Resolve ambiguous cases exactly.
            first = np.r_[0,np.flatnonzero(np.diff(keys[ix]))+1]
            rep = np.repeat(np.arange(len(first)),np.diff(np.r_[first,len(ix)]))
            d,near = tree.query(a[first])
            upper = np.linalg.norm(a-tree.data[near[rep]],axis=1)
            lower = d[rep]-np.linalg.norm(a-a[first[rep]],axis=1)
            ambiguous = np.zeros(len(ix),bool)
            for lim in self.limits:
                ambiguous |= (lower<=lim+1e-10)&(upper>=lim-1e-10)
            if ambiguous.any():
                upper[ambiguous]=tree.query(a[ambiguous])[0]
            for u,lim in enumerate(self.limits):
                ans[u,ix]=upper<=lim
                edge=np.abs(upper-lim)<=1e-10
                if edge.any():
                    check.append(ix[edge])
        audit = np.unique(np.concatenate(check))
        full = cdist((x[audit]-self.mu)*self.scale,self.z).min(axis=1)
        exact = full[None,:] <= self.limits[:,None]
        different = np.any(ans[:,audit]!=exact,axis=0)
        if different.any():
            assert np.min(np.abs(full[different,None]-self.limits),axis=1).max()<1e-10
            ans[:,audit]=exact
        return ans,len(audit)
