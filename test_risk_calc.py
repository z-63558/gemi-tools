import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[0]))
from risk_calc import position_size

def test_basic():
    r = position_size(1000, 0.01, 100, 95)
    assert r["max_loss"] == 10
    assert r["quantity"] == 2
    assert r["notional"] == 200

def test_small_account():
    r = position_size(3.72, 0.005, 1454, 1400)
    assert r["max_loss"] == 0.0186
    assert r["quantity"] > 0

def test_invalid():
    for args in [(0, 0.01, 100, 95), (1000, 0, 100, 95), (1000, 0.01, 100, 100)]:
        try:
            position_size(*args)
        except ValueError:
            pass
        else:
            raise AssertionError(f"should reject {args}")

if __name__ == "__main__":
    test_basic(); test_small_account(); test_invalid()
    print("all tests passed")
