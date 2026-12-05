import numpy as np
import lab_knn as M

def test_shape_uses_only_past_and_is_vol_scaled():
    c = [100 * 1.01 ** (i % 3) for i in range(100)]
    x = M.shape(c, 70)
    assert len(x) == M.SHAPE and np.allclose(x, M.shape(c[:71] + [1.0] * 29, 70))
    r = np.diff(np.log(c[10:71]))
    assert np.allclose(x, r[-10:] / r.std())
    assert M.shape(c, 59) is None

def test_library_excludes_targets_not_yet_known():
    ends = np.array(["2021-04-30", "2021-05-03", "9999"])
    assert list(M.library_mask(ends, "2021-05")) == [True, False, False]
