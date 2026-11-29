import pytest
np = pytest.importorskip("numpy")   # lab-only dependency; the live bot and CI do not install numpy
from lab_margin import combine, MARGINS

def test_combine_stricter_looser_base():
    a = np.array([True, True, False, False]); b = np.array([True, False, True, False])
    assert combine(a, b, 0.1).tolist() == [True, False, False, False]
    assert combine(a, b, -0.1).tolist() == [True, True, True, False]
    assert combine(a, b, 0.0).tolist() == a.tolist()

def test_base_is_included():
    assert 0.0 in MARGINS
