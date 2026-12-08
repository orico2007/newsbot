import pytest
from lab_shadow import shadows

def test_shadows_hammer_and_flat():
    A = {"o": [10.0], "h": [10.5], "l": [9.0], "c": [10.2]}
    lo, up = shadows(A, 0)
    assert lo == pytest.approx(1.0 / 1.5) and up == pytest.approx(0.3 / 1.5)
    assert shadows({"o": [5.0], "h": [5.0], "l": [5.0], "c": [5.0]}, 0) is None
