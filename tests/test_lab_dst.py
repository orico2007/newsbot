import datetime
import lab_dst as D

def test_dst_days():
    assert D.dst_days(2024) == (datetime.date(2024, 3, 10), datetime.date(2024, 11, 3))

def test_since_change():
    assert D.since_change("2024-03-11", "spring") == 1
    assert D.since_change("2024-03-11", "fall") == (datetime.date(2024, 3, 11) - datetime.date(2023, 11, 5)).days

def test_pf():
    assert D.pf([1, -1]) == 1.0
