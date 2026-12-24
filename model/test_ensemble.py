"""Check the model specification and replay the final blend without exposing locations."""
import unittest
import numpy as np
import pandas as pd
import ensemble as m


class EnsembleTests(unittest.TestCase):
    def test_features(self):
        names = m.ARMS
        self.assertEqual([len(set(names[k])) for k in m.MODELS], [72, 81, 67])
        self.assertEqual(len(set().union(*names.values())), 83)
        self.assertNotIn("x__p_pet_ratio", names["gam"])
        self.assertIn("x__map", names["gam"])
        self.assertEqual(names["gam"][13:63], names["tab"][16:66])

    def test_deployment(self):
        # A square root of the normalized error Gram matrix preserves all
        # normalized squared errors of convex combinations, including the two-stage fit.
        rows = m.read(m.HERE / "loss_moments.csv").set_index("cv")
        blocks = []
        for cv in m.SCHEMES:
            z = rows.loc[cv]
            gram = [[z.grf2, z.grf_tab, z.grf_gam],
                    [z.grf_tab, z.tab2, z.tab_gam],
                    [z.grf_gam, z.tab_gam, z.gam2]]
            errors = np.linalg.cholesky(gram).T
            # Algebraic test vectors with centered sum of squares 1.
            y = np.array([-1., 0., 1.]) / np.sqrt(2)
            block = pd.DataFrame(errors + y[:, None], columns=m.MODELS)
            blocks.append(block.assign(id0=range(3), cv=cv, observed=y))
        table = pd.concat(blocks, ignore_index=True)
        weights = m.fit_weights(table)
        ref = m.read(m.HERE / "deployment.csv")[m.MODELS].to_numpy().ravel()
        np.testing.assert_allclose(weights, ref, rtol=0, atol=1e-12)
        with self.assertRaises(ValueError):
            m.fit_weights(table.iloc[1:])

    def test_boundary_and_tie(self):
        y = np.arange(4.0)
        self.assertEqual(m.minimax_share(y, [y, y], [y, y]), 0)
        self.assertEqual(m.minimax_share(y, [y+2, y+1], [y, y]), 1)
        self.assertAlmostEqual(m.minimax_share(y, [y, y+1], [y+1, y]), 0.5)


if __name__ == "__main__":
    unittest.main()

