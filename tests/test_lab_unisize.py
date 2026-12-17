import random
import lab_unisize as U

def test_draw_keeps_sector_mix_and_size():
    sectors = {f"A{i}": "a" for i in range(60)} | {f"B{i}": "b" for i in range(30)} | {f"C{i}": "c" for i in range(10)}
    got = U.draw(sectors, list(sectors), 20, random.Random(1))
    assert len(got) == len(set(got)) == 20
    assert [sum(s[0] == g for s in got) for g in "ABC"] == [12, 6, 2]

def test_draw_fills_rounding_leftovers():
    sectors = {f"S{i}": str(i % 3) for i in range(10)}
    assert len(U.draw(sectors, list(sectors), 7, random.Random(2))) == 7
